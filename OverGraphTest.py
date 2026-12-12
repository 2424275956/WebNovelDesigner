import json

from over_graph.OverGraphDB import OverGraphManager
from tools.RoleReActTools import get_role_relation, get_node_id_by_keys, merge_role_relation_props

merge_name = "南宫恪"
try:
    db = OverGraphManager().get_over_graph_db(52)
    # 获取角色档案ID
    merge_id, other_id = get_node_id_by_keys(db, merge_name, "端王爷")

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
                    print(1)
                    props = merge_role_relation_props(merge_dict.get((from_id, to_id)), data.get('props'))
                    db.upsert_edge(from_id, to_id, "RELATION", props=props)
                else:
                    print(2)
                    """不存在数据-新增数据"""
                    props = data.get('props')

                    # 属性处理
                    if merge_id == from_id:
                        props['name'] = merge_name

                    db.upsert_edge(from_id, to_id, "RELATION", props=props)
                    merge_dict[from_id, to_id] = json.dumps(props, ensure_ascii=False)

    print(f"merge_relation_archives End")
except Exception as e:
    print(f"合并档案失败：{e}")