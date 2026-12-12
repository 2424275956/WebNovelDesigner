from pojo.bo.view_page.ProjectModelPageBO import ProjectModelPageBO
from sqlite.SqliteDB import SqliteDB


def query_model_conf_by_project_id(project_id):
    """根据项目ID获取模型配置"""

    return SqliteDB.query_execute("SELECT * FROM project_model_conf WHERE project_id = ?", (project_id,))

def append_conf(value, field_name, sql_before_str, sql_after_str, req_conf):
    if value:
        sql_before_str += f", {field_name}"
        sql_after_str += ", ?"
        req_conf += (value,)
    return sql_before_str, sql_after_str, req_conf

def insert_model_conf(project_id, model: ProjectModelPageBO):
    """新增配置"""

    sql_before_str = "INSERT INTO project_model_conf (project_id"
    sql_after_str = "VALUES(?"
    req_conf = (project_id,)
    sql_before_str, sql_after_str, req_conf = append_conf(model.role_model_id, "role_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.role_is_thinking, "role_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.role_thinking_effort, "role_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.role_thinking_budget, "role_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.process_model_id, "process_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.process_is_thinking, "process_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.process_thinking_effort, "process_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.process_thinking_budget, "process_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_scene_model_id, "original_scene_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_scene_is_thinking, "original_scene_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_scene_thinking_effort, "original_scene_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_scene_thinking_budget, "original_scene_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_framework_model_id, "original_framework_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_framework_is_thinking, "original_framework_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_framework_thinking_effort, "original_framework_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.original_framework_thinking_budget, "original_framework_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_scene_model_id, "extra_scene_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_scene_is_thinking, "extra_scene_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_scene_thinking_effort, "extra_scene_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_scene_thinking_budget, "extra_scene_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_framework_model_id, "extra_framework_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_framework_is_thinking, "extra_framework_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_framework_thinking_effort, "extra_framework_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.extra_framework_thinking_budget, "extra_framework_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.repetition_model_id, "repetition_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.repetition_is_thinking, "repetition_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.repetition_thinking_effort, "repetition_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.repetition_thinking_budget, "repetition_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.polish_model_id, "polish_model_id", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.polish_is_thinking, "polish_is_thinking", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.polish_thinking_effort, "polish_thinking_effort", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.polish_thinking_budget, "polish_thinking_budget", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(model.polish_is_enable, "polish_is_enable", sql_before_str, sql_after_str, req_conf)
    SqliteDB.execute(f"{sql_before_str}) {sql_after_str})", req_conf)

def append_update_conf(value, field_name, sql_str, req_conf, is_prefit=False):
    if value:
        if is_prefit:
            sql_str += f" {field_name}=?"
        else:
            sql_str += f", {field_name}=?"
        req_conf += (value,)
    return sql_str, req_conf

def update_model_conf(model: ProjectModelPageBO):
    """更新配置"""

    sql_str = "UPDATE project_model_conf SET"
    req_conf = ()
    sql_str, req_conf = append_update_conf(model.role_model_id, "role_model_id", sql_str, req_conf, is_prefit=True)
    sql_str, req_conf = append_update_conf(model.role_is_thinking, "role_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.role_thinking_effort, "role_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.role_thinking_budget, "role_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.process_model_id, "process_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.process_is_thinking, "process_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.process_thinking_effort, "process_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.process_thinking_budget, "process_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_scene_model_id, "original_scene_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_scene_is_thinking, "original_scene_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_scene_thinking_effort, "original_scene_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_scene_thinking_budget, "original_scene_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_framework_model_id, "original_framework_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_framework_is_thinking, "original_framework_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_framework_thinking_effort, "original_framework_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.original_framework_thinking_budget, "original_framework_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_scene_model_id, "extra_scene_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_scene_is_thinking, "extra_scene_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_scene_thinking_effort, "extra_scene_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_scene_thinking_budget, "extra_scene_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_framework_model_id, "extra_framework_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_framework_is_thinking, "extra_framework_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_framework_thinking_effort, "extra_framework_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.extra_framework_thinking_budget, "extra_framework_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.repetition_model_id, "repetition_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.repetition_is_thinking, "repetition_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.repetition_thinking_effort, "repetition_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.repetition_thinking_budget, "repetition_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.polish_model_id, "polish_model_id", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.polish_is_thinking, "polish_is_thinking", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.polish_thinking_effort, "polish_thinking_effort", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.polish_thinking_budget, "polish_thinking_budget", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(model.polish_is_enable, "polish_is_enable", sql_str, req_conf)
    sql_str += " WHERE id = ?"
    req_conf += (model.id,)
    SqliteDB.execute(sql_str, req_conf)

def insert_project_model_conf(project_id):
    """初始化配置"""
    SqliteDB.execute("INSERT INTO project_model_conf(project_id) VALUES (?)", (project_id,))