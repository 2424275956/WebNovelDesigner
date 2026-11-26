from sqlite.SqliteDB import SqliteDB

# 查询所有项目信息的函数
def query_all_project():
    # 执行SQL查询语句，获取project表中的所有数据
    # 返回查询结果
    return SqliteDB.query_execute_batch("SELECT * FROM project")

def query_project_by_id(project_id):
    return SqliteDB.query_execute("SELECT * FROM project WHERE id = ?", (project_id,))

def edit_project_prompt_id(prompt_id, project_id):
    SqliteDB.execute("UPDATE project SET prompt_id = ? WHERE id = ?", (prompt_id, project_id))

def edit_project_status(project_id, status):
    SqliteDB.execute("UPDATE project SET status = ? WHERE id = ?", (status, project_id))

# 保存新创建的项目信息
def insert_project_info(project):
    title = project['title']
    author = project['author']
    word_count = project['word_count']
    return SqliteDB.execute("INSERT INTO project (title, author, word_count) VALUES (?, ?, ?)", (title, author, word_count))

# 删除项目信息
def remove_novel_info(project_id):
    # 删除章节信息
    SqliteDB.execute("DELETE FROM chapter WHERE project_id = ?", (project_id,))
    # 删除项目模型配置
    SqliteDB.execute("DELETE FROM project_model_conf WHERE project_id = ?", (project_id,))
    # 删除项目改写配置
    SqliteDB.execute("DELETE FROM project_polish_conf WHERE project_id = ?", (project_id,))
    # 删除项目输出配置
    SqliteDB.execute("DELETE FROM project_out_conf WHERE project_id = ?", (project_id,))
    # 删除项目信息
    SqliteDB.execute("DELETE FROM project WHERE id = ?", (project_id,))