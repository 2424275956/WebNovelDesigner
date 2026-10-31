from sqlite.SqliteDB import SqliteDB

# 项目详情
def query_role_model(project_id, role_names):
    if not role_names:
        return  [] # 如果列表为空，直接返回，避免生成无效的 SQL
    # 动态生成占位符：'?,?,?'
    placeholders = ','.join('?' * len(role_names))

    # 拼接正确的 SQL
    sql = f"SELECT rm.* FROM role_model rm LEFT JOIN role_target rt ON rm.id = rt.role_id WHERE rm.project_id = ? AND rt.target IN ({placeholders})"

    # 注意：参数必须解包，project_id 和 role_names 中的每个元素都要作为独立参数传入
    params = [project_id] + role_names

    return SqliteDB.query_execute_batch(sql, tuple(params))

def query_role_relation(project_id, role_a, role_b):
    return SqliteDB.query_execute("SELECT relation FROM role_relation WHERE project_id = ? and role_a_id = ? and role_b_id = ?", (project_id, role_a, role_b))

def remove_repetition_name(role_ids):
    # 生成动态占位符
    placeholders = ','.join('?' * len(role_ids))
    # 删除同名角色信息
    SqliteDB.execute(f"DELETE FROM role_target WHERE role_id IN ({placeholders})", tuple(role_ids))
    SqliteDB.execute(f"DELETE FROM role_model WHERE id IN ({placeholders})", tuple(role_ids))

def update_role_relation(role_ids, new_role_id):
    # 生成动态占位符
    placeholders = ','.join('?' * len(role_ids))
    params = [new_role_id] + role_ids
    SqliteDB.execute(f"UPDATE role_relation SET role_a_id = ? WHERE role_a_id IN ({placeholders})", tuple(params))
    SqliteDB.execute(f"UPDATE role_relation SET role_b_id = ? WHERE role_b_id IN ({placeholders})", tuple(params))

def resort_role_relation_id(role_id):
    SqliteDB.execute("UPDATE role_relation SET role_a_id = min(role_a_id, role_b_id), role_b_id = max(role_a_id, role_b_id) WHERE role_a_id = ? or role_b_id = ?", (role_id, role_id))

def query_repetition_name(project_id, role_name):
    return SqliteDB.query_execute_batch("SELECT id FROM role_model WHERE project_id = ? and role_name = ?", (project_id, role_name))

def remove_old_role_model(project_id, role_id):
    # 注意：参数必须解包，project_id 和 role_names 中的每个元素都要作为独立参数传入
    SqliteDB.execute(f"DELETE FROM role_model WHERE project_id = ? and id = ?", (project_id, role_id))
    SqliteDB.execute(f"DELETE FROM role_target WHERE role_id = ?", (role_id,))

def insert_role_model(project_id, role_name, role_id, is_family, role_json):
    SqliteDB.execute("INSERT INTO role_model (id, project_id, role_name, protagonist_family, role_json) VALUES (?, ?, ?, ?, ?)", (role_id, project_id, str(role_name), is_family, str(role_json)))

def insert_role_target(role_id, targets):
    temp = []
    for target in targets:
        if target in temp:
            continue
        temp.append(target)
        SqliteDB.execute(f"INSERT INTO role_target (role_id, target) VALUES (?, ?)", (role_id, target))

def insert_role_model2(project_id, role_name, is_family, role_json):
    return SqliteDB.execute("INSERT INTO role_model (project_id, role_name, protagonist_family, role_json) VALUES (?, ?, ?, ?)", (project_id, str(role_name), is_family, str(role_json)))

def remove_old_role_relation(project_id, role_a, role_b):
    SqliteDB.execute("DELETE FROM role_relation WHERE project_id = ? and role_a_id = ? and role_b_id = ?", (project_id, role_a, role_b))

def insert_role_relation(project_id, role_a, role_b, relation):
    SqliteDB.execute("INSERT INTO role_relation (project_id, role_a_id, role_b_id, relation) VALUES (?, ?, ?, ?)", (project_id, str(role_a), str(role_b), str(relation)))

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