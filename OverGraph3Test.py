"""获取角色A与角色B的档案关联边信息"""
import json

from over_graph.OverGraphDB import OverGraphManager
from tools.RoleReActTools import get_node_id_by_keys

name_a = "秦蒹葭"
name_b = "夏婵"
db =  OverGraphManager().get_over_graph_db(52)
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
    print(json.dumps(res_json, ensure_ascii=False))