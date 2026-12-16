import json

from config.GlobalGraphContext import get_embedding_model
from over_graph.OverGraphDB import OverGraphManager
from pojo.bo.relation.RelationPromptResult import CharacterResult
from tools.RoleReActTools import query_text_vector, get_node_id_by_keys

json_result = "{\"名称\": \"南宫美骄\", \"代称\": [\"南宫郡主\", \"美骄\", \"郡主\", \"小郡主\", \"小美骄\", \"石灰女侠\", \"宫姑娘\", \"骄姐\", \"美骄姐\", \"南宫姑娘\"], \"性别\": \"女性\", \"种族\": \"人族\", \"身高\": \"1米70\", \"身材\": \"高挑丰满的沙漏型女性身材\", \"肤色\": \"莹白\", \"主角女性亲友\": true, \"面对敌人性格\": [\"冷酷派\", \"骄傲派\", \"执念派\", \"戏谑派\"], \"面对陌生人性格\": [\"高傲派\", \"戒备派\"], \"面对亲友性格\": [\"强势派\", \"控制派\", \"热烈派\", \"敏感派\", \"护短派\", \"傲娇派\"], \"胸部形状\": \"水滴形、内扣、丰腴\", \"乳头特征\": \"突出型、小而精致、朝前型\", \"乳头乳晕颜色\": \"浅粉色\", \"阴部外观\": \"馒头型（一线天）\", \"阴部毛发\": \"精致\", \"阴部颜色\": \"浅粉色\", \"阴茎特征\": \"直挺型、圆柱型\", \"所在区域\": \"大炎帝国→京都→内城→皇宫\", \"个人特征\": \"一双修长笔直大长腿最适合穿丝袜；一双纤巧白嫩少女玉足，惯穿雪白与粉色罗袜\", \"最近动作\": \"\"}"
name = "南宫美骄"
old_name = None
try:
    # 数据转换
    json_result = json_result.replace("```json", "").replace("```", "")
    result = CharacterResult.model_validate_json(json_result)

    # DB组装
    db = OverGraphManager().get_over_graph_db(project_id=52)
    # 获取json向量数据
    json_vector = query_text_vector(get_embedding_model(), json_result)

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
except Exception as e:
    print(e)