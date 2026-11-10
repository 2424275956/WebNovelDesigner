from over_graph.OverGraphDB import OverGraphManager
from tools.RoleReActTools import query_role_by_name, query_role_by_link_name, remove_role_archives

with OverGraphManager().get_over_graph_db() as db:
# # # 长久：11 宁小龄：12
#     db.upsert_edge(17, 20, "RELATION", props={"name": "宁长久", "pronoun": "龄儿|师妹"})
#     db.upsert_edge(20, 17, "RELATION", props={"name": "宁小龄", "pronoun": "长久|师兄"})
#     db.execute_gql("""
#         MATCH (a)-[r:RELATION]->(b)
#         WHERE id(startNode(r)) = 17 AND id(endNode(r)) = 20
#         DELETE r
#     """)
#     db.execute_gql("""
#             MATCH (a)-[r:RELATION]->(b)
#             WHERE id(startNode(r)) = 20 AND id(endNode(r)) = 17
#             DELETE r
#         """)

    result = db.execute_gql("""
        MATCH (a)-[r:RELATION]->(b)
        RETURN r.pronoun, r.name
        LIMIT 5
    """)
    print(result)

    print("--------------")

    result = db.execute_gql("""
        MATCH (r:role_model)
        RETURN r
    """)
    print(result)

    print("--------------")

    result = db.execute_gql("""
            MATCH (r:role_pronoun)
            RETURN r
        """)
    print(result)


    # db.upsert_node("role_model", "赵襄儿", props={"name":"赵襄儿","real_name":"赵襄儿","sex":"女性","race":"人族"})
    # db.upsert_node("role_pronoun", "襄儿", props={"name":"襄儿","real_name":"赵襄儿"})
    #
    # db.upsert_node("role_model", "宁长久", props={"name":"宁长久","real_name":"宁长久","sex":"男性","race":"人族"})
    # db.upsert_node("role_pronoun", "长久", props={"name":"长久","real_name":"宁长久"})
    # db.upsert_node("role_pronoun", "宁大剑仙", props={"name":"宁大剑仙","real_name":"宁长久"})

    # db.upsert_node("role_model", "宁小龄", props={"name":"宁小龄","real_name":"宁小龄","sex":"女性","race":"人族"})
    # db.upsert_node("role_pronoun", "小龄", props={"name":"小龄","real_name":"宁小龄"})

    # nodes = db.find_nodes("role_model", "名称", "翰池")
    # if nodes:
    #     node_id = nodes[0]
    #
    #     node = db.get_node(node_id)
    #     print(node.props.values())

