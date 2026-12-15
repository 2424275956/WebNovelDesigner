from pojo.bo.view_page.ProjectPolishPageBO import ProjectPolishPageBO
from sqlite.SqliteDB import SqliteDB


def query_polish_conf_by_project_id(project_id):
    """根据项目ID获取配置信息"""
    return SqliteDB.query_execute("SELECT * FROM project_polish_conf WHERE project_id = ?", (project_id,))

def append_conf(value, field_name, sql_before_str, sql_after_str, req_conf):
    if value:
        sql_before_str += f", {field_name}"
        sql_after_str += ", ?"
        req_conf += (value,)
    return sql_before_str, sql_after_str, req_conf

def insert_polish_conf(project_id, polish_conf: ProjectPolishPageBO):
    sql_before_str = "INSERT INTO project_polish_conf (project_id"
    sql_after_str = "VALUES(?"
    req_conf = (project_id,)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.polish_before_num, "polish_before_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.polish_after_num, "polish_after_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.extra_start_num, "extra_start_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.male_lead, "male_lead", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.heroine, "heroine", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.role_attempt_num, "role_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.process_attempt_num, "process_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.original_scene_attempt_num, "original_scene_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.original_framework_attempt_num, "original_framework_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.extra_scene_attempt_num, "extra_scene_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.extra_framework_attempt_num, "extra_framework_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.repetition_attempt_num, "repetition_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.polish_attempt_num, "polish_attempt_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.original_framework_threshold_len, "original_framework_threshold_len", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.extra_framework_threshold_len, "extra_framework_threshold_len", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.repetition_threshold_len, "repetition_threshold_len", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.polish_threshold_len, "polish_threshold_len", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.role_peer_is_enable, "role_peer_is_enable", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(polish_conf.role_area_is_enable, "role_area_is_enable", sql_before_str, sql_after_str, req_conf)
    SqliteDB.execute(f"{sql_before_str}) {sql_after_str})", req_conf)

def append_update_conf(value, field_name, sql_str, req_conf, is_prefit=False):
    if value:
        if is_prefit:
            sql_str += f" {field_name}=?"
        else:
            sql_str += f", {field_name}=?"
        req_conf += (value,)
    return sql_str, req_conf

def update_polish_conf(polish_conf: ProjectPolishPageBO):
    sql_str = "UPDATE project_polish_conf SET"
    req_conf = ()
    sql_str, req_conf = append_update_conf(polish_conf.polish_before_num, "polish_before_num", sql_str, req_conf, is_prefit=True)
    sql_str, req_conf = append_update_conf(polish_conf.polish_after_num, "polish_after_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.extra_start_num, "extra_start_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.male_lead, "male_lead", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.heroine, "heroine", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.role_attempt_num, "role_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.process_attempt_num, "process_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.original_scene_attempt_num, "original_scene_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.original_framework_attempt_num, "original_framework_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.extra_scene_attempt_num, "extra_scene_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.extra_framework_attempt_num, "extra_framework_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.repetition_attempt_num, "repetition_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.polish_attempt_num, "polish_attempt_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.original_framework_threshold_len, "original_framework_threshold_len", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.extra_framework_threshold_len, "extra_framework_threshold_len", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.repetition_threshold_len, "repetition_threshold_len", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.polish_threshold_len, "polish_threshold_len", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.role_peer_is_enable, "role_peer_is_enable", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(polish_conf.role_area_is_enable, "role_area_is_enable", sql_str, req_conf)
    sql_str += " WHERE id = ?"
    req_conf += (polish_conf.id,)
    SqliteDB.execute(sql_str, req_conf)

def insert_project_polish_conf(project_id):
    """初始化配置"""
    SqliteDB.execute("INSERT INTO project_polish_conf(project_id) VALUES (?)", (project_id,))