import os
from contextlib import closing

from sqlite.SqliteDB import SqliteDB
from utils.paths import user_data_path


def _is_database_empty(table, cursor):
    # 获取链接
    cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type = 'table' 
                AND name = ?
        """, (table,))
    # 如果没有用户表，认为数据库为空
    return len(cursor.fetchall()) == 0

def get_columns(cursor, table_name):
    """返回表的字段名集合"""
    cur = cursor.execute(f'PRAGMA table_info("{table_name}")')
    return [r[1].lower() for r in cur.fetchall()]

def column_exist_parse(field, columns, cursor, table, field_script):
    if field not in columns:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {field_script};")

def db_table_init(db_path=user_data_path("resources/db/app.db")):
    """数据库启动初始化"""

    # 检查文件是否存在  # 单行注释：检查指定路径的数据库文件是否存在
    db_exists = os.path.exists(db_path)
    _conn = SqliteDB.get_conn(db_path)

    with closing(_conn.cursor()) as cursor:
        project_db_init(db_exists, cursor)
        project_model_conf_db_init(db_exists, cursor)
        project_polish_conf_db_init(db_exists, cursor)
        project_out_conf_db_init(db_exists, cursor)
        chapter_db_init(db_exists, cursor)
        model_info_db_init(db_exists, cursor)
        prompt_info_db_init(db_exists, cursor)
        prompt_rules_db_init(db_exists, cursor)


def project_db_init(db_exists, cursor):
    """项目初始化"""

    if not db_exists or _is_database_empty("project", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS project (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,           -- 项目ID
                    title TEXT NOT NULL,                            -- 小说名称
                    author TEXT NOT NULL,                           -- 作者
                    prompt_id INTEGER DEFAULT NULL,                 -- 提示词模版ID
                    word_count REAL NOT NULL,                       -- 字数（单位万）
                    status INTEGER NOT NULL DEFAULT 1               -- 状态（1：未开始，2：进行中，3：已完成）
                );
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "project")
    column_exist_parse("title", columns, cursor, "project", "title TEXT NOT NULL")
    column_exist_parse("author", columns, cursor, "project", "author TEXT NOT NULL")
    column_exist_parse("prompt_id", columns, cursor, "project", "prompt_id INTEGER DEFAULT NULL")
    column_exist_parse("word_count", columns, cursor, "project", "word_count REAL NOT NULL")
    column_exist_parse("status", columns, cursor, "project", "status INTEGER NOT NULL DEFAULT 1")

def project_model_conf_db_init(db_exists, cursor):

    # 项目模型配置
    if not db_exists or _is_database_empty("project_model_conf", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS project_model_conf (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,                       -- 配置ID
                    project_id INTEGER NOT NULL,                                -- 所属项目ID
                    role_model_id INTEGER DEFAULT NULL,                         -- 角色档案分析模型ID
                    role_is_thinking INTEGER DEFAULT 1,                         -- 角色档案分析是否开启思考（1-是，2-否")
                    role_thinking_effort INTEGER DEFAULT 1,                     -- 角色档案分析思考强度
                    role_thinking_budget INTEGER DEFAULT 8001,                  -- 角色档案分析思考预算
                    process_model_id INTEGER DEFAULT NULL,                      -- 章节流程控制模型ID
                    process_is_thinking INTEGER DEFAULT 1,                      -- 章节流程控制是否开启思考（1-是，2-否")
                    process_thinking_effort INTEGER DEFAULT 1,                  -- 章节流程控制思考强度
                    process_thinking_budget INTEGER DEFAULT 8001,               -- 章节流程控制思考预算
                    original_scene_model_id INTEGER DEFAULT NULL,               -- 原文场景分析模型ID
                    original_scene_is_thinking INTEGER DEFAULT 1,               -- 原文场景分析是否开启思考（1-是，2-否")
                    original_scene_thinking_effort INTEGER DEFAULT 1,           -- 原文场景分析思考强度
                    original_scene_thinking_budget INTEGER DEFAULT 8001,        -- 原文场景分析思考预算
                    original_framework_model_id INTEGER DEFAULT NULL,           -- 原文剧情改写模型ID
                    original_framework_is_thinking INTEGER DEFAULT 1,           -- 原文剧情改写是否开启思考（1-是，2-否")
                    original_framework_thinking_effort INTEGER DEFAULT 1,       -- 原文剧情改写思考强度
                    original_framework_thinking_budget INTEGER DEFAULT 24001,   -- 原文剧情改写思考预算
                    extra_scene_model_id INTEGER DEFAULT NULL,                  -- 番外场景分析模型ID
                    extra_scene_is_thinking INTEGER DEFAULT 1,                  -- 番外场景分析是否开启思考（1-是，2-否")
                    extra_scene_thinking_effort INTEGER DEFAULT 1,              -- 番外场景分析思考强度
                    extra_scene_thinking_budget INTEGER DEFAULT 8001,           -- 番外场景分析思考预算
                    extra_framework_model_id INTEGER DEFAULT NULL,              -- 番外剧情撰写模型ID
                    extra_framework_is_thinking INTEGER DEFAULT 1,              -- 番外剧情撰写是否开启思考（1-是，2-否")
                    extra_framework_thinking_effort INTEGER DEFAULT 1,          -- 番外剧情撰写思考强度
                    extra_framework_thinking_budget INTEGER DEFAULT 24001,      -- 番外剧情撰写思考预算
                    repetition_model_id INTEGER DEFAULT NULL,                   -- 重复内容整理模型ID
                    repetition_is_thinking INTEGER DEFAULT 1,                   -- 重复内容整理是否开启思考（1-是，2-否")
                    repetition_thinking_effort INTEGER DEFAULT 1,               -- 重复内容整理思考强度
                    repetition_thinking_budget INTEGER DEFAULT 12001,           -- 重复内容整理思考预算
                    polish_model_id INTEGER DEFAULT NULL,                       -- 章节内容润色模型ID
                    polish_is_thinking INTEGER DEFAULT 1,                       -- 章节内容润色是否开启思考（1-是，2-否"）
                    polish_thinking_effort INTEGER DEFAULT 1,                   -- 章节内容润色思考强度
                    polish_thinking_budget INTEGER DEFAULT 12001,               -- 章节内容润色思考预算
                    polish_is_enable INTEGER DEFAULT 2                          -- 章节内容润色是否开启润色
                );
                CREATE INDEX IF NOT EXISTS idx_project_model_project_id ON project_model_conf(project_id);
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "project_model_conf")
    column_exist_parse("role_model_id", columns, cursor, "project_model_conf", "role_model_id INTEGER DEFAULT NULL")
    column_exist_parse("role_is_thinking", columns, cursor, "project_model_conf", "role_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("role_thinking_effort", columns, cursor, "project_model_conf", "role_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("role_thinking_budget", columns, cursor, "project_model_conf", "role_thinking_budget INTEGER DEFAULT 8001")
    column_exist_parse("process_model_id", columns, cursor, "project_model_conf", "process_model_id INTEGER DEFAULT NULL")
    column_exist_parse("process_is_thinking", columns, cursor, "project_model_conf", "process_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("process_thinking_effort", columns, cursor, "project_model_conf", "process_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("process_thinking_budget", columns, cursor, "project_model_conf", "process_thinking_budget INTEGER DEFAULT 8001")
    column_exist_parse("original_scene_model_id", columns, cursor, "project_model_conf", "original_scene_model_id INTEGER DEFAULT NULL")
    column_exist_parse("original_scene_is_thinking", columns, cursor, "project_model_conf", "original_scene_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("original_scene_thinking_effort", columns, cursor, "project_model_conf", "original_scene_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("original_scene_thinking_budget", columns, cursor, "project_model_conf", "original_scene_thinking_budget INTEGER DEFAULT 8001")
    column_exist_parse("original_framework_model_id", columns, cursor, "project_model_conf", "original_framework_model_id INTEGER DEFAULT NULL")
    column_exist_parse("original_framework_is_thinking", columns, cursor, "project_model_conf", "original_framework_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("original_framework_thinking_effort", columns, cursor, "project_model_conf", "original_framework_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("original_framework_thinking_budget", columns, cursor, "project_model_conf", "original_framework_thinking_budget INTEGER DEFAULT 24001")
    column_exist_parse("extra_scene_model_id", columns, cursor, "project_model_conf", "extra_scene_model_id INTEGER DEFAULT NULL")
    column_exist_parse("extra_scene_is_thinking", columns, cursor, "project_model_conf", "extra_scene_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("extra_scene_thinking_effort", columns, cursor, "project_model_conf", "extra_scene_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("extra_scene_thinking_budget", columns, cursor, "project_model_conf", "extra_scene_thinking_budget INTEGER DEFAULT 8001")
    column_exist_parse("extra_framework_model_id", columns, cursor, "project_model_conf", "extra_framework_model_id INTEGER DEFAULT NULL")
    column_exist_parse("extra_framework_is_thinking", columns, cursor, "project_model_conf", "extra_framework_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("extra_framework_thinking_effort", columns, cursor, "project_model_conf", "extra_framework_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("extra_framework_thinking_budget", columns, cursor, "project_model_conf", "extra_framework_thinking_budget INTEGER DEFAULT 24001")
    column_exist_parse("repetition_model_id", columns, cursor, "project_model_conf", "repetition_model_id INTEGER DEFAULT NULL")
    column_exist_parse("repetition_is_thinking", columns, cursor, "project_model_conf", "repetition_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("repetition_thinking_effort", columns, cursor, "project_model_conf", "repetition_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("repetition_thinking_budget", columns, cursor, "project_model_conf", "repetition_thinking_budget INTEGER DEFAULT 12001")
    column_exist_parse("polish_model_id", columns, cursor, "project_model_conf", "polish_model_id INTEGER DEFAULT NULL")
    column_exist_parse("polish_is_thinking", columns, cursor, "project_model_conf", "polish_is_thinking INTEGER DEFAULT 1")
    column_exist_parse("polish_thinking_effort", columns, cursor, "project_model_conf", "polish_thinking_effort INTEGER DEFAULT 1")
    column_exist_parse("polish_thinking_budget", columns, cursor, "project_model_conf", "polish_thinking_budget INTEGER DEFAULT 12001")
    column_exist_parse("polish_is_enable", columns, cursor, "project_model_conf", "polish_is_enable INTEGER DEFAULT 2")

def project_polish_conf_db_init(db_exists, cursor):
    # 项目改写配置
    if not db_exists or _is_database_empty("project_polish_conf", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS project_polish_conf (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,                   -- 配置ID
                    project_id INTEGER NOT NULL,                            -- 所属项目ID
                    polish_before_num INTEGER DEFAULT 3,                    -- 改写时附带多少前述章节内容
                    polish_after_num INTEGER DEFAULT 1,                     -- 改写时附带多少后续章节内容
                    extra_start_num INTEGER DEFAULT 10,                     -- 多少章节后进行番外撰写
                    male_lead TEXT DEFAULT NULL,                            -- 男主角团队
                    heroine TEXT DEFAULT NULL,                              -- 女主角团队
                    role_attempt_num INTEGER DEFAULT 3,                     -- 角色档案分析尝试次数
                    process_attempt_num INTEGER DEFAULT 3,                  -- 章节流程控制尝试次数
                    original_scene_attempt_num INTEGER DEFAULT 3,           -- 原文场景分析尝试次数
                    original_framework_attempt_num INTEGER DEFAULT 3,       -- 原文剧情改写尝试次数
                    extra_scene_attempt_num INTEGER DEFAULT 3,              -- 番外场景分析尝试次数
                    extra_framework_attempt_num INTEGER DEFAULT 3,          -- 番外剧情撰写尝试次数
                    repetition_attempt_num INTEGER DEFAULT 3,               -- 重复内容整理尝试次数
                    polish_attempt_num INTEGER DEFAULT 3,                   -- 章节内容润色尝试次数
                    original_framework_threshold_len INTEGER DEFAULT 3500,  -- 原文剧情改写输出阈值长度
                    extra_framework_threshold_len INTEGER DEFAULT 3500,     -- 番外剧情撰写输出阈值长度
                    repetition_threshold_len INTEGER DEFAULT 3500,          -- 重复内容整理输出阈值长度
                    polish_threshold_len INTEGER DEFAULT 3500,              -- 章节内容润色输出阈值长度
                    role_peer_is_enable INTEGER DEFAULT 2,                  -- 是否启用同行角色
                    role_area_is_enable INTEGER DEFAULT 2                   -- 是否启用区域角色
                );
                CREATE INDEX IF NOT EXISTS idx_project_polish_project_id ON project_polish_conf(project_id);
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "project_polish_conf")
    column_exist_parse("polish_before_num", columns, cursor, "project_polish_conf", "polish_before_num INTEGER DEFAULT 3")
    column_exist_parse("polish_after_num", columns, cursor, "project_polish_conf", "polish_after_num INTEGER DEFAULT 1")
    column_exist_parse("extra_start_num", columns, cursor, "project_polish_conf", "extra_start_num INTEGER DEFAULT 10")
    column_exist_parse("male_lead", columns, cursor, "project_polish_conf", "male_lead TEXT DEFAULT NULL")
    column_exist_parse("heroine", columns, cursor, "project_polish_conf", "heroine TEXT DEFAULT NULL")
    column_exist_parse("role_attempt_num", columns, cursor, "project_polish_conf", "role_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("process_attempt_num", columns, cursor, "project_polish_conf", "process_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("original_scene_attempt_num", columns, cursor, "project_polish_conf", "original_scene_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("original_framework_attempt_num", columns, cursor, "project_polish_conf", "original_framework_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("extra_scene_attempt_num", columns, cursor, "project_polish_conf", "extra_scene_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("extra_framework_attempt_num", columns, cursor, "project_polish_conf", "extra_framework_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("repetition_attempt_num", columns, cursor, "project_polish_conf", "repetition_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("polish_attempt_num", columns, cursor, "project_polish_conf", "polish_attempt_num INTEGER DEFAULT 3")
    column_exist_parse("original_framework_threshold_len", columns, cursor, "project_polish_conf", "original_framework_threshold_len INTEGER DEFAULT 3500")
    column_exist_parse("extra_framework_threshold_len", columns, cursor, "project_polish_conf", "extra_framework_threshold_len INTEGER DEFAULT 3500")
    column_exist_parse("repetition_threshold_len", columns, cursor, "project_polish_conf", "repetition_threshold_len INTEGER DEFAULT 3500")
    column_exist_parse("polish_threshold_len", columns, cursor, "project_polish_conf", "polish_threshold_len INTEGER DEFAULT 3500")
    column_exist_parse("role_peer_is_enable", columns, cursor, "project_polish_conf", "role_peer_is_enable INTEGER DEFAULT 2")
    column_exist_parse("role_area_is_enable", columns, cursor, "project_polish_conf", "role_area_is_enable INTEGER DEFAULT 2")

def project_out_conf_db_init(db_exists, cursor):

    # 项目输出配置
    if not db_exists or _is_database_empty("project_out_conf", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS project_out_conf (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,               -- 章节ID
                    project_id INTEGER NOT NULL,                        -- 所属项目ID
                    repetition_windows_size INTEGER DEFAULT 150,        -- 重复内容窗口长度（向前多少行内容进行校验）
                    repetition_windows_threshold REAL DEFAULT 0.95,     -- 重复内容相似度阈值（与窗口的每行内容的相似度阈值判断）
                    repetition_max_num INTEGER DEFAULT 15,              -- 重复内容最大重复次数
                    repetition_check_num INTEGER DEFAULT 5,             -- 重复内容是否需要整理阈值判断
                    onomatopoeia_threshold REAL DEFAULT 0.9,            -- 拟声词相似度阈值（判断输出内容与拟声词的相似度）
                    max_retries INTEGER DEFAULT 3,                      -- 流式输出最大尝试次数
                    max_refusal INTEGER DEFAULT 5,                      -- 流式输出最大伦理拒绝次数
                    head_refusal_size INTEGER DEFAULT 200,              -- 流式输出头部内容伦理检测长度
                    black_hole_check1_len_size INTEGER DEFAULT 200,     -- 流式输出逻辑黑洞‘检测一’行内容长度
                    black_hole_check1_check_size INTEGER DEFAULT 50,    -- 流式输出逻辑黑洞‘检测一’尾部检测内容长度
                    black_hole_check2_len_size INTEGER DEFAULT 400,     -- 流式输出逻辑黑洞‘检测二’行内容长度
                    black_hole_check2_check_size INTEGER DEFAULT 100,   -- 流式输出逻辑黑洞‘检测二’尾部检测内容长度
                    max_stream_out_len INTEGER DEFAULT 30000,           -- 流式输出最长输出长度配置
                    original_english_threshold REAL DEFAULT 0.3,        -- 原文剧情改写输出内容英文占比阈值判断
                    extra_english_threshold REAL DEFAULT 0.3,           -- 番外剧情撰写输出内容英文占比阈值判断
                    repetition_english_threshold REAL DEFAULT 0.3,      -- 重复内容整理输出内容英文占比阈值判断
                    polish_english_threshold REAL DEFAULT 0.3           -- 章节内容润色输出内容英文占比阈值判断
                );
                CREATE INDEX IF NOT EXISTS idx_project_out_project_id ON project_out_conf(project_id);
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "project_out_conf")
    column_exist_parse("repetition_windows_size", columns, cursor, "project_out_conf", "repetition_windows_size INTEGER DEFAULT 150")
    column_exist_parse("repetition_windows_threshold", columns, cursor, "project_out_conf", "repetition_windows_threshold REAL DEFAULT 0.95")
    column_exist_parse("repetition_max_num", columns, cursor, "project_out_conf", "repetition_max_num INTEGER DEFAULT 15")
    column_exist_parse("repetition_check_num", columns, cursor, "project_out_conf", "repetition_check_num INTEGER DEFAULT 5")
    column_exist_parse("onomatopoeia_threshold", columns, cursor, "project_out_conf", "onomatopoeia_threshold REAL DEFAULT 0.9")
    column_exist_parse("max_retries", columns, cursor, "project_out_conf", "max_retries INTEGER DEFAULT 3")
    column_exist_parse("max_refusal", columns, cursor, "project_out_conf", "max_refusal INTEGER DEFAULT 5")
    column_exist_parse("head_refusal_size", columns, cursor, "project_out_conf", "head_refusal_size INTEGER DEFAULT 200")
    column_exist_parse("black_hole_check1_len_size", columns, cursor, "project_out_conf", "black_hole_check1_len_size INTEGER DEFAULT 200")
    column_exist_parse("black_hole_check1_check_size", columns, cursor, "project_out_conf", "black_hole_check1_check_size INTEGER DEFAULT 50")
    column_exist_parse("black_hole_check2_len_size", columns, cursor, "project_out_conf", "black_hole_check2_len_size INTEGER DEFAULT 400")
    column_exist_parse("black_hole_check2_check_size", columns, cursor, "project_out_conf", "black_hole_check2_check_size INTEGER DEFAULT 100")
    column_exist_parse("max_stream_out_len", columns, cursor, "project_out_conf", "max_stream_out_len INTEGER DEFAULT 30000")
    column_exist_parse("original_english_threshold", columns, cursor, "project_out_conf", "original_english_threshold REAL DEFAULT 0.3")
    column_exist_parse("extra_english_threshold", columns, cursor, "project_out_conf", "extra_english_threshold REAL DEFAULT 0.3")
    column_exist_parse("repetition_english_threshold", columns, cursor, "project_out_conf", "repetition_english_threshold REAL DEFAULT 0.3")
    column_exist_parse("polish_english_threshold", columns, cursor, "project_out_conf", "polish_english_threshold REAL DEFAULT 0.3")

def chapter_db_init(db_exists, cursor):

    # 章节目录
    if not db_exists or _is_database_empty("chapter", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS chapter (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,           -- 章节ID
                    project_id INTEGER NOT NULL,                    -- 所属项目ID
                    title TEXT NOT NULL,                            -- 章节名称
                    old_len INTEGER DEFAULT 0,                      -- 原始章节字数
                    old_content TEXT DEFAULT NULL,                  -- 原始章节内容
                    relation_content TEXT DEFAULT NULL,             -- 角色关系内容
                    process_content TEXT DEFAULT NULL,              -- 章节流程控制内容
                    scene_content TEXT DEFAULT NULL,                -- 场景规则内容
                    new_len INTEGER DEFAULT 0,                      -- 新章节字数
                    new_content TEXT DEFAULT NULL,                  -- 新章节内容
                    polish_len INTEGER DEFAULT 0,                   -- 章节内容润色字数
                    polish_content TEXT DEFAULT NULL,               -- 章节内容润色内容
                    type INTEGER NOT NULL DEFAULT 1,                -- 章节类型（1：原文剧情改写，2：番外剧情撰写）
                    status INTEGER NOT NULL DEFAULT 1,              -- 状态（1：未开始，2：进行中，3：已完成，4：已失败）
                    point INTEGER NOT NULL DEFAULT 100,             -- 节点（100：分析角色模型，200：章节流程控制判断，300：改写-匹配场景规则，310：改写-改写发展脉络，400：番外-匹配场景规则，410：番外-生成发展脉络，550：重复内容整理，600：章节内容润色，700：已完成）
                    sort INTEGER NOT NULL DEFAULT 0                 -- 排序
                );
                CREATE INDEX IF NOT EXISTS idx_chapter_project_id ON chapter(project_id);
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "chapter")
    column_exist_parse("title", columns, cursor, "chapter", "title TEXT NOT NULL")
    column_exist_parse("old_len", columns, cursor, "chapter", "old_len INTEGER DEFAULT 0")
    column_exist_parse("old_content", columns, cursor, "chapter", "old_content TEXT DEFAULT NULL")
    column_exist_parse("relation_content", columns, cursor, "chapter", "relation_content TEXT DEFAULT NULL")
    column_exist_parse("process_content", columns, cursor, "chapter", "process_content TEXT DEFAULT NULL")
    column_exist_parse("scene_content", columns, cursor, "chapter", "scene_content TEXT DEFAULT NULL")
    column_exist_parse("new_len", columns, cursor, "chapter", "new_len INTEGER DEFAULT 0")
    column_exist_parse("new_content", columns, cursor, "chapter", "new_content TEXT DEFAULT NULL")
    column_exist_parse("polish_len", columns, cursor, "chapter", "polish_len INTEGER DEFAULT 0")
    column_exist_parse("polish_content", columns, cursor, "chapter", "polish_content TEXT DEFAULT NULL")
    column_exist_parse("type", columns, cursor, "chapter", "INTEGER NOT NULL DEFAULT 1")
    column_exist_parse("status", columns, cursor, "chapter", "status INTEGER NOT NULL DEFAULT 1")
    column_exist_parse("point", columns, cursor, "chapter", "point INTEGER NOT NULL DEFAULT 100")
    column_exist_parse("sort", columns, cursor, "chapter", "sort INTEGER NOT NULL DEFAULT 0")

def model_info_db_init(db_exists, cursor):

    # 模型配置表
    if not db_exists or _is_database_empty("model_info", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS model_info (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,           -- 模型配置ID
                    name TEXT NOT NULL,                             -- 模型名称
                    type INTEGER NOT NULL DEFAULT 1,                -- 配置类型（1：网络模型，2：本地Ollama模型，3：本地oMLX模型）
                    api_key TEXT DEFAULT NULL,                      -- 模型API KEY
                    url TEXT NOT NULL,                              -- 模型地址
                    model_id TEXT NOT NULL,                         -- 模型ID
                    temperature REAL NOT NULL DEFAULT '0.7',        -- 模型温度
                    top_p REAL NOT NULL DEFAULT '0.9',              -- Top-P选择
                    max_token INTEGER NOT NULL DEFAULT 32768,       -- token长度
                    time_out INTEGER NOT NULL DEFAULT 300           -- 超时时间
                );
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "model_info")
    column_exist_parse("name", columns, cursor, "model_info", "name TEXT NOT NULL")
    column_exist_parse("type", columns, cursor, "model_info", "type INTEGER NOT NULL DEFAULT 1")
    column_exist_parse("api_key", columns, cursor, "model_info", "api_key TEXT DEFAULT NULL")
    column_exist_parse("url", columns, cursor, "model_info", "url TEXT NOT NULL")
    column_exist_parse("model_id", columns, cursor, "model_info", "model_id TEXT NOT NULL")
    column_exist_parse("temperature", columns, cursor, "model_info", "temperature REAL NOT NULL DEFAULT '0.7'")
    column_exist_parse("top_p", columns, cursor, "model_info", "top_p REAL NOT NULL DEFAULT '0.9'")
    column_exist_parse("max_token", columns, cursor, "model_info", "max_token INTEGER NOT NULL DEFAULT 32768")

def prompt_info_db_init(db_exists, cursor):
    # 提示词配置
    if not db_exists or _is_database_empty("prompt_info", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS prompt_info (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,           -- 提示词配置ID
                    name TEXT NOT NULL                              -- 提示词配置名称
                );
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "prompt_info")
    column_exist_parse("name", columns, cursor, "prompt_info", "name TEXT NOT NULL")

def prompt_rules_db_init(db_exists, cursor):
    # 提示词规则配置
    if not db_exists or _is_database_empty("prompt_rules", cursor):
        cursor.executescript("""
                CREATE TABLE IF NOT EXISTS prompt_rules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,           -- 提示词规则ID
                    prompt_id INTEGER NOT NULL,                     -- 提示词配置ID
                    scene_name TEXT DEFAULT NULL,                   -- 场景提示词名称
                    scene_identify TEXT DEFAULT NULL,               -- 场景提示词识别规则
                    context TEXT DEFAULT NULL,                      -- 提示词规则    
                    point_type INTEGER NOT NULL DEFAULT 1,          -- 节点类型（10：章节流程控制，20：原文场景分析，25：原文剧情改写，30：番外场景分析，35：番外剧情撰写，40：重复内容整理）
                    type INTEGER NOT NULL DEFAULT 1                 -- 提示词类型（1：系统提示词，2：用户提示词，3：场景提示词）
                );
                CREATE INDEX IF NOT EXISTS idx_prompt_id ON prompt_rules(prompt_id);
            """)
        return

    # 判断是否存在字段遗漏
    columns = get_columns(cursor, "prompt_rules")
    column_exist_parse("scene_name", columns, cursor, "prompt_rules", "scene_name TEXT DEFAULT NULL")
    column_exist_parse("scene_identify", columns, cursor, "prompt_rules", "scene_identify TEXT DEFAULT NULL")
    column_exist_parse("context", columns, cursor, "prompt_rules", "context TEXT DEFAULT NULL")
    column_exist_parse("point_type", columns, cursor, "prompt_rules", "point_type INTEGER NOT NULL DEFAULT 1")
    column_exist_parse("type", columns, cursor, "prompt_rules", "type INTEGER NOT NULL DEFAULT 1")
