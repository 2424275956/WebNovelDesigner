from pojo.bo.view_page.ProjectOutPageBO import ProjectOutPageBO
from sqlite.SqliteDB import SqliteDB


def query_out_conf_by_project_id(project_id):
    return SqliteDB.query_execute("SELECT * FROM project_out_conf WHERE project_id = ?", (project_id,))

def append_conf(value, field_name, sql_before_str, sql_after_str, req_conf):
    if value:
        sql_before_str += f", {field_name}"
        sql_after_str += ", ?"
        req_conf += (value,)
    return sql_before_str, sql_after_str, req_conf

def insert_out_conf(project_id, conf: ProjectOutPageBO):

    sql_before_str = "INSERT INTO project_out_conf (project_id"
    sql_after_str = "VALUES(?"
    req_conf = (project_id,)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.repetition_windows_size, "repetition_windows_size", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.repetition_windows_threshold, "repetition_windows_threshold", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.repetition_max_num, "repetition_max_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.repetition_check_num, "repetition_check_num", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.onomatopoeia_threshold, "onomatopoeia_threshold", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.max_retries, "max_retries", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.max_refusal, "max_refusal", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.head_refusal_size, "head_refusal_size", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.black_hole_check1_len_size, "black_hole_check1_len_size", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.black_hole_check1_check_size, "black_hole_check1_check_size", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.black_hole_check2_len_size, "black_hole_check2_len_size", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.black_hole_check2_check_size, "black_hole_check2_check_size", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.max_stream_out_len, "max_stream_out_len", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.original_english_threshold, "original_english_threshold", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.extra_english_threshold, "extra_english_threshold", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.repetition_english_threshold, "repetition_english_threshold", sql_before_str, sql_after_str, req_conf)
    sql_before_str, sql_after_str, req_conf = append_conf(conf.polish_english_threshold, "polish_english_threshold", sql_before_str, sql_after_str, req_conf)
    SqliteDB.execute(f"{sql_before_str}) {sql_after_str})", req_conf)

def append_update_conf(value, field_name, sql_str, req_conf, is_prefit=False):
    if value:
        if is_prefit:
            sql_str += f" {field_name}=?"
        else:
            sql_str += f", {field_name}=?"
        req_conf += (value,)
    return sql_str, req_conf

def update_out_conf(conf: ProjectOutPageBO):
    sql_str = "UPDATE project_out_conf SET"
    req_conf = ()
    sql_str, req_conf = append_update_conf(conf.repetition_windows_size, "repetition_windows_size", sql_str, req_conf, is_prefit=True)
    sql_str, req_conf = append_update_conf(conf.repetition_windows_threshold, "repetition_windows_threshold", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.repetition_max_num, "repetition_max_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.repetition_check_num, "repetition_check_num", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.onomatopoeia_threshold, "onomatopoeia_threshold", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.max_retries, "max_retries", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.max_refusal, "max_refusal", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.head_refusal_size, "head_refusal_size", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.black_hole_check1_len_size, "black_hole_check1_len_size", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.black_hole_check1_check_size, "black_hole_check1_check_size", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.black_hole_check2_len_size, "black_hole_check2_len_size", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.black_hole_check2_check_size, "black_hole_check2_check_size", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.max_stream_out_len, "max_stream_out_len", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.original_english_threshold, "original_english_threshold", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.extra_english_threshold, "extra_english_threshold", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.repetition_english_threshold, "repetition_english_threshold", sql_str, req_conf)
    sql_str, req_conf = append_update_conf(conf.polish_english_threshold, "polish_english_threshold", sql_str, req_conf)
    sql_str += " WHERE id = ?"
    req_conf += (conf.id,)
    SqliteDB.execute(sql_str, req_conf)

def insert_project_out_conf(project_id):
    """初始化配置"""
    SqliteDB.execute("INSERT INTO project_out_conf(project_id) VALUES (?)", (project_id,))