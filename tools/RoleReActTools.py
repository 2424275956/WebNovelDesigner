import json
import queue
import time
import uuid
from contextlib import contextmanager
from itertools import combinations

from langchain_core.tools import tool
from langgraph.prebuilt import ToolRuntime
from overgraph.overgraph import NodeView

from config.GlobalGraphContext import AppContext
from config.GlobalMap import APP_CHAPTER_SORT_QUEUE, APP_CHAPTER_CONFIRM_USER_MAP
from enums.ModelInfoEnum import ModelIsEnableEnum
from pojo.bo.relation.RelationPromptResult import CharacterResult, RelationResult
from sqlite.ChapterDB import update_chapter_relation
from utils.PeerRoleGroupUtil import get_group_result

# 消费队列
task_queue = queue.Queue()

# 轮询间隔与超时时间，可按需调整
LOCK_POLL_INTERVAL = 0.1
LOCK_TIMEOUT = 30.0

@contextmanager
def chapter_sort_lock(chapter_id, name, timeout=LOCK_TIMEOUT):
    """
    基于 APP_CHAPTER_SORT_QUEUE 的按 chapter_id 粒度的互斥锁。
    用法：
        with chapter_sort_lock(chapter_id, name):
            ...业务逻辑...
    """
    # owner 用 name + 唯一 id 组成，避免同名调用者之间的误释放
    owner = json.dumps(f"{name}:{uuid.uuid4().hex}", ensure_ascii=False)
    acquired = False
    deadline = time.monotonic() + timeout
    try:
        while True:
            if APP_CHAPTER_SORT_QUEUE.compare_and_swap(chapter_id, None, owner):
                acquired = True
                break
            if time.monotonic() >= deadline:
                break
            time.sleep(LOCK_POLL_INTERVAL)
        yield
    finally:
        # 只有真正持锁的线程才释放，避免误释放他人的锁
        if acquired:
            APP_CHAPTER_SORT_QUEUE.compare_and_swap(chapter_id, owner, None)

def parse_role_item(item: NodeView) -> str:
    """将数据对象转换为Json数据"""

    res_dict = {'名称': item.props.get("name"), '代称': json.loads(item.props.get("pronoun")),
                '性别': item.props.get("sex"),
                '种族': item.props.get("race"), '身高': item.props.get("height"), '身材': item.props.get("figure"),
                '肤色': item.props.get("skin_tone"), '主角女性亲友': item.props.get("female_relatives"),
                '面对敌人性格': json.loads(item.props.get("enemy_personality")),
                '面对陌生人性格': json.loads(item.props.get("stranger_personality")),
                '面对亲友性格': json.loads(item.props.get("relatives_personality")),
                '胸部形状': item.props.get("chest_shape"), '乳头特征': item.props.get("nipple_shape"),
                '乳头乳晕颜色': item.props.get("nipple_tone"), '阴部外观': item.props.get("genitals_shape"),
                '阴部毛发': item.props.get("genitals_hair"), '阴部颜色': item.props.get("genitals_tone"),
                '阴茎特征': item.props.get("penis_shape"), '所在区域': item.props.get("this_region"),
                '个人特征': item.props.get("personal_characteristics"),
                '最近动作': item.props.get("recent_actions")}
    return json.dumps(res_dict, ensure_ascii=False)

def parse_role_dict_item(item) -> str:
    """将数据对象转换为Json数据"""

    res_dict = {'名称': item.get("name"), '代称': json.loads(item.get("pronoun")),
                '性别': item.get("sex"),
                '种族': item.get("race"), '身高': item.get("height"), '身材': item.get("figure"),
                '肤色': item.get("skin_tone"), '主角女性亲友': item.get("female_relatives"),
                '面对敌人性格': json.loads(item.get("enemy_personality")),
                '面对陌生人性格': json.loads(item.get("stranger_personality")),
                '面对亲友性格': json.loads(item.get("relatives_personality")),
                '胸部形状': item.get("chest_shape"), '乳头特征': item.get("nipple_shape"),
                '乳头乳晕颜色': item.get("nipple_tone"), '阴部外观': item.get("genitals_shape"),
                '阴部毛发': item.get("genitals_hair"), '阴部颜色': item.get("genitals_tone"),
                '阴茎特征': item.get("penis_shape"), '所在区域': item.get("this_region"),
                '个人特征': item.get("personal_characteristics"),
                '最近动作': item.get("recent_actions")}
    return json.dumps(res_dict, ensure_ascii=False)

def query_text_vector(model, text):
    embeddings = model.encode([text], normalize_embeddings=True)
    return embeddings

@tool
def remove_peer_role_edges(name: str, runtime: ToolRuntime[AppContext]) -> str:
    """移除同行角色档案信息"""
    print(f"remove_peer_role_edges：{name}")

    with chapter_sort_lock(runtime.context.chapter_id, json.dumps(name, ensure_ascii=False)):
        runtime.context.overgraph.execute_gql("""
            MATCH (a)-[r:PEER_ROLE]->(b)
            WHERE a.name = $role_name or b.name = $role_name
            DELETE r
        """, params={"role_name": name})

        print(f"remove_peer_role_edges end")
        return "操作成功"

@tool
def upsert_peer_role_edges(names: list[str], runtime: ToolRuntime[AppContext]) -> str:
    """新增或更新团队信息"""
    print(f"upsert_peer_role_edges：{names}")

    with chapter_sort_lock(runtime.context.chapter_id, json.dumps(names, ensure_ascii=False)):
        # 获取已有关联信息
        result = runtime.context.overgraph.execute_gql("""
            MATCH (a)-[r:PEER_ROLE]->(b)
            WHERE a.name IN $role_names or b.name IN $role_names
            RETURN id(a) AS a_id, id(b) AS b_id
        """, params={"role_names": names})
        rows = result.get('rows', [])
        node_ids = set()
        for row in rows:
            node_ids.add(row['a_id'])
            node_ids.add(row['b_id'])
        # 判断是否存在团队
        if len(node_ids) > 0:
            # 1. 先取边 ID
            edge_res = runtime.context.overgraph.execute_gql("""
                MATCH (a)-[r:PEER_ROLE]->(b)
                WHERE id(a) IN $role_ids or id(b) IN $role_ids
                RETURN id(r) AS r_id
            """, params={"role_ids": list(node_ids)})
            edge_ids = [row['r_id'] for row in edge_res.get('rows', [])]

            # 2. 分批删除
            chunk_deleter = 5000
            for i in range(0, len(edge_ids), chunk_deleter):
                chunk = edge_ids[i:i + chunk_deleter]
                runtime.context.overgraph.execute_gql("""
                    MATCH ()-[r:PEER_ROLE]->()
                    WHERE id(r) IN $r_ids
                    DELETE r
                """, params={"r_ids": chunk})
        # 查询角色
        role_result = runtime.context.overgraph.execute_gql("""
            MATCH (r:role_model)
            WHERE r.name IN $role_names
            RETURN id(r) AS role_id
        """, params={"role_names": names})
        role_rows = role_result.get('rows', [])
        for row in role_rows:
            node_ids.add(row['role_id'])

        # 判断团队大于1人
        if len(node_ids) > 1:
            pairs = list(combinations(list(node_ids), 2))
            for left, right in pairs:
                runtime.context.overgraph.upsert_edge(left, right, "PEER_ROLE")

    return "操作成功"


@tool
def query_role_by_name(names: list[list[str]], runtime: ToolRuntime[AppContext]) -> str:
    """根据角色名称或分词片段查询角色的档案信息"""
    print(f"query_role_by_name：{names}")

    with chapter_sort_lock(runtime.context.chapter_id, json.dumps(names, ensure_ascii=False)):
        res_all_list = []
        # 循环处理
        for name in names:
            # 精确匹配
            is_exits, res_list = query_role_by_eq_name(name, runtime)
            if is_exits:
                for res in res_list:
                    res_all_list.append(res)
                continue

            # 向量查询
            vector_exits, res = query_role_by_vector_name(name, runtime)
            if not vector_exits:
                """未查到信息"""
                continue
            if res:
                res_all_list.append(res)

        # 判断数据是否为空
        if len(res_all_list) < 1:
            return "None"

        res_dict: dict[str, list|dict] = {"角色数组": res_all_list}

        # 同行查询
        if ModelIsEnableEnum.IS_ENABLE.value == runtime.context.peer_is_enable:
            peer_list, peer_dict = query_peer_role(runtime)
            for item in peer_list:
                res_all_list.append(item)
            res_dict["队伍角色"] = peer_dict

        # 同区域查询
        if ModelIsEnableEnum.IS_ENABLE.value == runtime.context.area_is_enable:
            same_region_list, res_name_list = query_same_region_role(runtime)
            for item in same_region_list:
                res_all_list.append(item)
            res_dict["区域角色"] = res_name_list

        print(f"query_role_by_name End")
        return json.dumps(res_dict, ensure_ascii=False)

def query_same_region_role(runtime: ToolRuntime[AppContext]):
    """查询同区域的人员档案"""

    # 获取最新章节角色档案信息
    confirm_user_list = APP_CHAPTER_CONFIRM_USER_MAP.get(runtime.context.chapter_id, [])
    if len(confirm_user_list) > 0:
        result = runtime.context.overgraph.execute_gql("""
            MATCH (r:role_model)
            WHERE id(r) IN $role_ids
            RETURN r.name
        """, params={"role_ids": confirm_user_list})
        rows = result.get('rows', [])
        if not rows:
            return [], []
        else:
            query_vector = query_text_vector(runtime.context.embedding, f"与 {json.dumps(rows, ensure_ascii=False)} 在同一区域的其他角色档案")
            # 向量查询
            hits = runtime.context.overgraph.vector_search("dense", k=1, dense_query=query_vector.flatten().tolist(), label_filter={"labels": ["role_model"], "mode": "all"})

            # 通过ID获取完整数据
            if hits:
                """存在相似数据"""
                res_list = []
                res_name_list = []
                for hit in hits:
                    if hit.node_id in confirm_user_list:
                        continue
                    # 获取node
                    node = runtime.context.overgraph.get_node(hit.node_id)
                    res_list.append(parse_role_item(node))
                    res_name_list.append(node.props.get("name"))
                    confirm_user_list.append(node.id)
                return res_list, res_name_list
        return [], []
    else:
        return [], []


def query_peer_role(runtime: ToolRuntime[AppContext]):
    """查询同行人员档案"""

    # 获取最新章节角色档案信息
    confirm_user_list = APP_CHAPTER_CONFIRM_USER_MAP.get(runtime.context.chapter_id, [])
    if len(confirm_user_list) > 0:
        # 查询同行信息
        result = runtime.context.overgraph.execute_gql("""
            MATCH (a)-[r:PEER_ROLE]->(b)
            WHERE id(a) IN $role_ids or id(b) IN $role_ids
            RETURN id(a) AS a_id, a, id(b) AS b_id, b
        """, params={"role_ids": confirm_user_list})
        rows = result.get('rows', [])
        if not rows:
            return [], {}
        else:
            res_str = []
            user_name_map = {}

            edges = []
            nodes = []
            for row in rows:
                node_a_id = row['a_id']
                if node_a_id and node_a_id not in confirm_user_list:
                    user_name_map[node_a_id] = row.get('a', {}).get('props', {}).get('name', 'None')
                    res_str.append(parse_role_dict_item(row.get('a', {}).get('props', {})))
                    confirm_user_list.append(node_a_id)

                node_b_id = row['b_id']
                if node_b_id and node_b_id not in confirm_user_list:
                    user_name_map[node_b_id] = row.get('b', {}).get('props', {}).get('name', 'None')
                    res_str.append(parse_role_dict_item(row.get('b', {}).get('props', {})))
                    confirm_user_list.append(node_b_id)
                edges.append((node_a_id, node_b_id))
                nodes.append(node_a_id)
                nodes.append(node_b_id)

            groups = get_group_result(edges, nodes)
            res_dict = {}
            for i, group in enumerate(groups):
                name_list = []
                for user_id in group:
                    name_list.append(user_name_map.get(user_id, 'None'))
                res_dict[f"同行队伍{i + 1}"] = name_list
            return res_str, res_dict
    return [], {}

def query_role_by_eq_name(name: list[str], runtime: ToolRuntime[AppContext]):
    """精准查询匹配"""
    db = runtime.context.overgraph
    prop_filter = {
        "property": "name",
        "in": name
    }
    # 获取真实姓名
    name_list = query_role_real_name(db, ["role_pronoun", "role_model"], "any", prop_filter, 10, "real_name")

    # 是否查到数据
    if len(name_list) < 1:
        return False, None

    # 查询真实数据
    page2 = db.query_nodes({
        "label_filter": {"labels": ["role_model"], "mode": "all"},
        "filter": {
            "property": "name",
            "in": name_list
        },
        "limit": 10
    })

    # 获取最新章节角色信息
    confirm_user_list = APP_CHAPTER_CONFIRM_USER_MAP.get(runtime.context.chapter_id, [])

    # 循环处理
    res_list = []
    for item in page2.items:
        if item.id in confirm_user_list:
            continue
        res_list.append(parse_role_item(item))
        confirm_user_list.append(item.id)

    # 存储最新角色信息
    APP_CHAPTER_CONFIRM_USER_MAP[runtime.context.chapter_id] = confirm_user_list
    return True, res_list


def query_role_by_vector_name(name: list[str], runtime: ToolRuntime[AppContext]):
    """根据角色名称与分词片段进行向量查询"""
    
    db = runtime.context.overgraph
    # 查询语句
    query_vector =  query_text_vector(runtime.context.embedding, f"称呼为 {json.dumps(name, ensure_ascii=False)} 的角色档案")

    # 向量查询
    hits = db.vector_search("dense", k=1, dense_query=query_vector.flatten().tolist(), label_filter={"labels": ["role_model"], "mode": "all"})

    # 通过ID获取完整数据
    if hits:
        """存在相似数据"""
        # 获取NodeID
        node_id = hits[0].node_id

        # 获取信息
        node = db.get_node(node_id)

        # 获取最新章节角色信息
        confirm_user_list = APP_CHAPTER_CONFIRM_USER_MAP.get(runtime.context.chapter_id, [])

        res = None
        if node.id not in confirm_user_list:
            res = parse_role_item(node)
            confirm_user_list.append(node.id)
            # 存储最新角色信息
            APP_CHAPTER_CONFIRM_USER_MAP[runtime.context.chapter_id] = confirm_user_list

        # 数据处理
        return True, res
    else:
        """没有相似数据"""
        return False, None

@tool
def query_role_by_link_name(query_name: str, link_name: list[str], runtime: ToolRuntime[AppContext]) -> str:
    """根据角色A对角色B的称呼来获取角色B的角色档案数据"""
    print(f"query_role_by_link_name：{query_name}, {link_name}")
    with chapter_sort_lock(runtime.context.chapter_id, query_name):
        db = runtime.context.overgraph
        # 获取角色A的真实名称
        prop_filter = {
            "property": "name",
            "in": link_name
        }
        # 获取真实姓名
        name_list = query_role_real_name(db, ["role_pronoun", "role_model"], "any", prop_filter, 10, "real_name")

        # 是否查到数据
        if len(name_list) < 1:
            print(f"query_role_by_link_name End")
            return "None"

        # 根据真实数据进行名称匹配
        result = db.execute_gql("""
            MATCH (a)-[r:RELATION]->(b)
            WHERE r.name IN $name_list AND (r.daily_pronoun CONTAINS $query_name or r.privately_pronoun CONTAINS $query_name)
            RETURN b
            LIMIT 100
        """, params={"name_list": name_list, "query_name": query_name})
        # 2. 检查返回列
        rows = result.get('rows', [])
        if not rows:
            print(f"query_role_by_link_name End")
            return "None"
        else:
            res_str = []
            for row in rows:
                res_str.append(parse_role_dict_item(row.get('b', {}).get('props', {})))

            print(f"query_role_by_link_name End")
            return json.dumps(res_str, ensure_ascii=False)


def query_role_real_name(db, labels: list[str], mode: str, prop_filter: dict, limit: int, real_prop: str) -> list[str]:
    """查询真实的角色名称"""

    # IN查询
    page = db.query_nodes({
        "label_filter": {"labels": labels, "mode": mode},
        "filter": prop_filter,
        "limit": limit
    })

    # 是否为空
    if len(page) < 1:
        return []

    # 去重
    name_list = []

    # 是否查询到数据
    for item in page.items:
        name = item.props.get(real_prop)
        if name in name_list:
            continue
        name_list.append(name)

    return name_list

@tool
def upsert_role_archives(name: str, old_name: str, json_result: str, runtime: ToolRuntime[AppContext]) -> str:
    """更新或创建角色档案"""
    print(f"upsert_role_archives：{name}, {old_name}, {json_result}")

    with chapter_sort_lock(runtime.context.chapter_id, name):
        try:
            # 数据转换
            json_result = json_result.replace("```json", "").replace("```", "")
            result = CharacterResult.model_validate_json(json_result)

            # DB组装
            db = runtime.context.overgraph
            # 获取json向量数据
            json_vector = query_text_vector(runtime.context.embedding, json_result)

            props = {'name': name, 'real_name': name, 'pronoun': json.dumps(result.代称, ensure_ascii=False), 'sex': result.性别,
                    'race': result.种族, 'height': result.身高, 'figure': result.身材,
                    'skin_tone': result.肤色, 'female_relatives': result.主角女性亲友,
                    'enemy_personality': json.dumps(result.面对敌人性格, ensure_ascii=False),
                    'stranger_personality': json.dumps(result.面对陌生人性格, ensure_ascii=False),
                    'relatives_personality': json.dumps(result.面对亲友性格, ensure_ascii=False), 'chest_shape': result.胸部形状,
                    'nipple_shape': result.乳头特征, 'nipple_tone': result.乳头乳晕颜色,
                    'genitals_shape': result.阴部外观, 'genitals_hair': result.阴部毛发, 'genitals_tone': result.阴部颜色,
                    'penis_shape': result.阴茎特征, 'this_region': result.所在区域,
                    'personal_characteristics': result.个人特征, 'recent_actions': result.最近动作}

            # 更新角色档案信息
            db.upsert_node("role_model", name, props=props, dense_vector=json_vector.flatten().tolist())

            # 更新角色代称信息
            pronoun_list = result.代称
            if pronoun_list:
                for pronoun in pronoun_list:
                    db.upsert_node("role_pronoun", pronoun, props={"name": pronoun, "real_name": name})

            # 如果档案名称改变了
            if old_name and len(old_name) > 0 and old_name != name:
                # 获取ID
                new_id, old_id = get_node_id_by_keys(db, name, old_name)
                if new_id and old_id:
                    # 更新边信息
                    db.execute_gql("""
                        MATCH (a)-[r:RELATION]->(b)
                        WHERE id(a) = $old_id
                        SET id(a) = $new_id, r.name = $new_name
                    """, params={'new_id': new_id, 'new_name': name, 'old_id': old_id})
                    db.execute_gql("""
                        MATCH (a)-[r:RELATION]->(b)
                        WHERE id(b) = $old_id
                        SET id(b) = $new_id
                    """, params={'new_id': new_id, 'old_id': old_id})

                    # 删除原来的节点
                    db.execute_gql("""
                        MATCH (r:role_pronoun)
                        WHERE r.real_name = $old_name
                        DETACH DELETE r
                    """, params={'old_name': old_name})
                    db.execute_gql("""
                        MATCH (r:role_model {elementKey: old_name})
                        DETACH DELETE r
                    """, params={'old_name': old_name})
            print(f"upsert_role_archives End")
            return "操作完成"
        except Exception as e:
            print(f"更新创建角色档案失败：{e}")
            return "操作失败"

@tool
def remove_role_archives(name: str, runtime: ToolRuntime[AppContext]) -> str:
    """删除旧的角色档案"""
    print(f"remove_role_archives：{name}")

    with chapter_sort_lock(runtime.context.chapter_id, name):
        try:
            db = runtime.context.overgraph
            db.execute_gql("""
                MATCH (r:role_pronoun)
                WHERE r.real_name = $name
                DETACH DELETE r
            """, params={"name": name})

            db.execute_gql("""
                MATCH (r:role_model {elementKey: $name})
                DETACH DELETE r
            """, params={"name": name})
            print(f"remove_role_archives End")
            return "操作成功"
        except Exception as e:
            print(f"角色档案清除操作失败：{e}")
            return "操作失败"

@tool
def query_relation_archives(name_a: str, name_b: str, runtime: ToolRuntime[AppContext]) -> str:
    """获取角色A与角色B的档案关联边信息"""
    print(f"query_relation_archives：{name_a}, {name_b}")

    with chapter_sort_lock(runtime.context.chapter_id, f"{name_a}-{name_b}"):
        db = runtime.context.overgraph
        # 获取角色档案ID
        role_a_id, role_b_id = get_node_id_by_keys(db, name_a, name_b)

        # 判断是否都有
        if role_b_id and role_a_id:
            result = db.execute_gql("""
                MATCH (a)-[r:RELATION]->(b)
                WHERE (id(a) = $role_id_a and id(b) = $role_id_b) or (id(a) = $role_id_b and id(b) = $role_id_a) 
                RETURN r
            """, params={"role_id_a": role_a_id, "role_id_b": role_b_id})
            res_json = {}
            for row in result['rows']:
                data = row['r']

                if data:
                    if role_a_id == data.get('from_id'):
                        props = data.get('props')
                        if props:
                            res_json['角色A'] = props['name']
                            res_json['A对B的关系'] = props['relation']
                            res_json["A对B的日常称呼"] = props['daily_pronoun']
                            res_json['A对B的私下称呼'] = props['privately_pronoun']
                            res_json['A对B的态度'] = props['attitude']
                    elif role_b_id == data.get('from_id'):
                        props = data.get('props')
                        if props:
                            res_json['角色B'] = props['name']
                            res_json['B对A的关系'] = props['relation']
                            res_json["B对A的日常称呼"] = props['daily_pronoun']
                            res_json['B对A的私下称呼'] = props['privately_pronoun']
                            res_json['B对A的态度'] = props['attitude']
            return json.dumps(res_json, ensure_ascii=False)
        print(f"query_relation_archives End")
        return "None"

@tool
def merge_relation_archives(merge_name: str, other_name: str, runtime: ToolRuntime[AppContext]) -> str:
    """合并其他档案的关联信息到合并档案"""
    print(f"merge_relation_archives：{merge_name}, {other_name}")

    with chapter_sort_lock(runtime.context.chapter_id, f"{merge_name}-{other_name}"):
        try:
            db = runtime.context.overgraph
            # 获取角色档案ID
            merge_id, other_id = get_node_id_by_keys(db, merge_name, other_name)

            # 处理
            if merge_id and other_id:
                merge_rows = get_role_relation(db, merge_id)
                other_rows = get_role_relation(db, other_id)

                # 处理合并档案关联信息
                merge_dict = {}
                for row in merge_rows:
                    data = row['r']
                    if data:
                        from_id = data.get('from_id')
                        to_id = data.get('to_id')
                        merge_dict[from_id, to_id] = data.get('props')

                # 进行合并处理
                for row in other_rows:
                    data = row['r']
                    if data:
                        # 根据ID判断from和to哪个是要合并的边
                        from_id = data.get('from_id')
                        if from_id == other_id:
                            from_id = merge_id
                        to_id = data.get('to_id')
                        if to_id == other_id:
                            to_id = merge_id

                        # 判断是否存在数据
                        if (from_id, to_id) in merge_dict:
                            """存在数据-进行合并"""
                            props = merge_role_relation_props(merge_dict.get((from_id, to_id)), data.get('props'))
                            db.upsert_edge(from_id, to_id, "RELATION", props=props)
                        else:
                            """不存在数据-新增数据"""
                            props = data.get('props')

                            # 属性处理
                            if merge_id == from_id:
                                props['name'] = merge_name

                            db.upsert_edge(from_id, to_id, "RELATION", props=props)
                            merge_dict[from_id, to_id] = json.dumps(props, ensure_ascii=False)

            print(f"merge_relation_archives End")
            return "操作成功"
        except Exception as e:
            print(f"合并档案失败：{e}")
            return "操作失败"

def get_role_relation(db, role_id):
    """获取角色的关联信息"""
    result = db.execute_gql("""
        MATCH (a)-[r:RELATION]->(b)
        WHERE id(a) = $role_id or id(b) = $role_id
        RETURN r
    """, params={"role_id": role_id})
    return result['rows']

def merge_role_relation_props(merge_props, other_props) -> dict:
    """角色关联属性合并"""

    # 关系合并
    merge_props['relation'] = merge_relation_item(merge_props.get('relation', ""), other_props.get('relation', ""))

    # 日常称呼合并
    merge_props['daily_pronoun'] = merge_relation_item(merge_props.get('daily_pronoun', ""), other_props.get('daily_pronoun', ""))

    # 私下称呼合并
    merge_props['privately_pronoun'] = merge_relation_item(merge_props.get('privately_pronoun', ""), other_props.get('privately_pronoun', ""))

    # 态度合并
    merge_props['attitude'] = merge_relation_item(merge_props.get('attitude', ""), other_props.get('attitude', ""))
    return merge_props

def merge_relation_item(merge: str, other: str) -> str:
    """合并子项内容"""

    ## 合并
    res_set = set()
    for line in merge.split('|'):
        res_set.add(line)
    for line in other.split('|'):
        res_set.add(line)
    return '|'.join(res_set)

@tool
def upsert_relation_archives(name_a: str, name_b: str, json_result: str, runtime: ToolRuntime[AppContext]) -> str:
    """更新构建角色关联档案"""
    print(f"upsert_relation_archives：{name_a}, {name_b}, {json_result}")

    with chapter_sort_lock(runtime.context.chapter_id, f"{name_a}-{name_b}"):
        try:
            db = runtime.context.overgraph
            # 查询信息
            a_id, b_id = get_node_id_by_keys(db, name_a, name_b)

            # 更新关联信息
            if a_id and b_id:
                json_result = json_result.replace("```json", "").replace("```", "")
                result = RelationResult.model_validate_json(json_result)
                # 角色A
                props_a = {
                    'name': name_a,
                    'relation': '|'.join(result.A对B的关系),
                    'daily_pronoun': '|'.join(result.A对B的日常称呼),
                    'privately_pronoun': '|'.join(result.A对B的私下称呼),
                    'attitude': '|'.join(result.A对B的态度)
                }
                db.upsert_edge(a_id, b_id, 'RELATION', props=props_a)

                # 角色B
                props_b = {
                    'name': name_b,
                    'relation': '|'.join(result.B对A的关系),
                    'daily_pronoun': '|'.join(result.B对A的日常称呼),
                    'privately_pronoun': '|'.join(result.B对A的私下称呼),
                    'attitude': '|'.join(result.B对A的态度)
                }
                db.upsert_edge(b_id, a_id, 'RELATION', props=props_b)

            print(f"upsert_relation_archives End")
            return "操作成功"
        except Exception as e:
            print(f"更新角色档案关系网络失败：{e}")
            return "操作失败"

def get_node_id_by_keys(db, name_a, name_b):
    """通过角色名称获取ID"""
    # 查询信息
    nodes = db.get_nodes_by_keys([
        {"labels": ["role_model"], "key": name_a},
        {"labels": ["role_model"], "key": name_b}
    ])

    # 获取角色档案ID
    role_a_id = None
    role_b_id = None
    for node in nodes:
        if node is None:
            continue
        if name_a == node.key:
            role_a_id = node.id
        elif name_b == node.key:
            role_b_id = node.id
    return role_a_id, role_b_id

@tool
def remove_relation_archives(name_a: str, name_b: str, runtime: ToolRuntime[AppContext]) -> str:
    """删除角色与角色的关联信息"""
    print(f"remove_relation_archives：{name_a}, {name_b}")

    with chapter_sort_lock(runtime.context.chapter_id, f"{name_a}-{name_b}"):
        try:
            db = runtime.context.overgraph
            # 查询信息
            a_id, b_id = get_node_id_by_keys(db, name_a, name_b)

            if a_id and b_id:
                db.execute_gql("""
                    MATCH (a)-[r:RELATION]->(b)
                    WHERE (id(a) = $a_id and id(b) = $b_id) or (id(a) = $b_id and id(b) = $a_id)
                    DETACH DELETE r
                """, params={"a_id": a_id, "b_id": b_id})
            print(f"remove_relation_archives End")
            return "操作成功"
        except Exception as e:
            print(f"删除角色与角色的关系失败：{e}")
            return "操作失败"

@tool
def update_chapter_relation_archives(relation_json: str, runtime: ToolRuntime[AppContext]) -> str:
    """更新后续使用的json数据"""
    print(f"update_chapter_relation_archives：{runtime.context.chapter_id}, {relation_json}")

    with chapter_sort_lock(runtime.context.chapter_id, str(runtime.context.chapter_id)):
        try:
            update_chapter_relation(relation_json, runtime.context.chapter_id)
            print(f"update_chapter_relation_archives End")
            return "操作成功"
        except Exception as e:
            print(f"更新Relation数据失败：{e}")
            return "操作失败"