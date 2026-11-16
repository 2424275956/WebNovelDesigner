from sqlite.SqliteDB import SqliteDB

# 获取主角女性亲友信息
def query_family_role(project_id):
    return SqliteDB.query_execute_batch("SELECT * FROM role_model WHERE project_id = ? and protagonist_family = 1", (project_id,))

# 获取角色关联关系
def query_family_relation_name_a(project_id, ids):
    res_list = []
    for role_id in ids:
        query = SqliteDB.query_execute_batch("SELECT * FROM (SELECT * FROM role_relation WHERE project_id = ? and role_a_id = ? ORDER BY id DESC LIMIT 5) ORDER BY RANDOM() LIMIT 1", (project_id, role_id))
        if query:
            for item in query:
                res_list.append(item)
    return res_list
# 获取角色关联关系
def query_family_relation_name_b(project_id, ids):
    res_list = []
    for role_id in ids:
        query = SqliteDB.query_execute_batch("SELECT * FROM (SELECT * FROM role_relation WHERE project_id = ? and role_b_id = ? ORDER BY id DESC LIMIT 5) ORDER BY RANDOM() LIMIT 1", (project_id, role_id))
        if query:
            for item in query:
                res_list.append(item)
    return res_list