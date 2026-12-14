from over_graph.OverGraphDB import OverGraphManager

names = ['洛青舟', '小月', '龙儿']
try:
    db = OverGraphManager().get_over_graph_db(52)
    """新增或更新团队信息"""
    print(f"upsert_peer_role_edges：{names}")
        # 获取已有关联信息
    result = db.execute_gql("""
            MATCH (a)-[r:PEER_ROLE]->(b)
            WHERE a.name IN $role_names or b.name IN $role_names
            RETURN id(a) AS a_id, id(b) AS b_id
        """, params={"role_names": names})
    print(len(result))

    rows = result.get('rows', [])
    node_ids = set()
    for row in rows:
        node_ids.add(row['a_id'])
        node_ids.add(row['b_id'])
    # 判断是否存在团队
    if len(node_ids) > 0:
        """存在信息先清空"""
        count_res = db.execute_gql("""
            MATCH (a)-[r:PEER_ROLE]->(b)
            WHERE id(a) IN $role_ids or id(b) IN $role_ids
            RETURN count(r) AS cnt
        """, params={"role_ids": list(node_ids)})
        print(f"node_ids={len(node_ids)}, 待删除边数={count_res}")

    #     db.execute_gql("""
    #             MATCH (a)-[r:PEER_ROLE]->(b)
    #             WHERE id(a) IN $role_ids or id(b) IN $role_ids
    #             DELETE r
    #         """, params={"role_ids": list(node_ids)})
    # # 查询角色
    # role_result = db.execute_gql("""
    #         MATCH (r:role_model)
    #         WHERE r.name IN $role_names
    #         RETURN id(r) AS role_id
    #     """, params={"role_names": names})
    # role_rows = role_result.get('rows', [])
    # for row in role_rows:
    #     node_ids.add(row['role_id'])
    #
    # # 判断团队大于1人
    # if len(node_ids) > 1:
    #     pairs = list(combinations(list(node_ids), 2))
    #     for left, right in pairs:
    #         db.upsert_edge(left, right, "PEER_ROLE")

except Exception as e:
    print(f"合并档案失败：{e}")