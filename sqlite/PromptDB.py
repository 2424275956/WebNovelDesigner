from enums import PromptEnum
from pojo.bo.view_page.PromptPageBO import PromptPageBO
from sqlite.SqliteDB import SqliteDB

# 查询全部提示词
def query_all_prompt():
    return SqliteDB.query_execute_batch("SELECT * FROM prompt_info")

# 根据id获取模版提示词项目
def query_prompt_info_by_id(prompt_id):
    return SqliteDB.query_execute_batch("SELECT * FROM prompt_info WHERE id = ?", (prompt_id,))

# 新增提示词配置
def insert_prompt_conf(name):
    return SqliteDB.execute("INSERT INTO prompt_info (name) VALUES (?)", (name,))

# 查询场景提示词
def query_prompt_template(prompt_id, point_type, prompt_type):
    return SqliteDB.query_execute_batch("SELECT * FROM prompt_rules WHERE prompt_id = ? and point_type = ? and type = ?", (prompt_id,point_type, prompt_type))

# 保存提示词信息
def save_prompt_info(prompt_page: PromptPageBO, prompt_id):
    # 清除提示词配置
    SqliteDB.execute("DELETE FROM prompt_rules WHERE prompt_id = ?", (prompt_id,))
    # 提示词名称
    if prompt_page.name and len(prompt_page.name) > 0:
        SqliteDB.execute("UPDATE prompt_info SET name = ? WHERE id = ?", (prompt_page.name, prompt_id))
    # 章节流程控制
    if prompt_page.process_system and len(prompt_page.process_system) > 0:
        save_prompt(prompt_id, prompt_page.process_system, PromptEnum.PromptType.PROCESS.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.process_user and len(prompt_page.process_user) > 0:
        save_prompt(prompt_id, prompt_page.process_user, PromptEnum.PromptType.PROCESS.value, PromptEnum.PromptPoint.USER.value)
    # 原文场景分析
    if prompt_page.original_scene_system and len(prompt_page.original_scene_system) > 0:
        save_prompt(prompt_id, prompt_page.original_scene_system, PromptEnum.PromptType.ORIGINAL_SCENE.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.original_scene_user and len(prompt_page.original_scene_user) > 0:
        save_prompt(prompt_id, prompt_page.original_scene_user, PromptEnum.PromptType.ORIGINAL_SCENE.value, PromptEnum.PromptPoint.USER.value)
    if prompt_page.original_scene_list and len(prompt_page.original_scene_list) > 0:
        scene_data = []
        for item in prompt_page.original_scene_list:
            scene_data.append((prompt_id, item.scene_name, item.scene_identify, item.scene_rule, PromptEnum.PromptType.ORIGINAL_SCENE.value, PromptEnum.PromptPoint.SCENE.value))
        SqliteDB.execute_batch("INSERT INTO prompt_rules (prompt_id, scene_name, scene_identify, context, point_type, type) VALUES (?, ?, ?, ?, ?, ?)", scene_data)
    # 原文剧情改写
    if prompt_page.original_framework_system and len(prompt_page.original_framework_system) > 0:
        save_prompt(prompt_id, prompt_page.original_framework_system, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.original_framework_user and len(prompt_page.original_framework_user) > 0:
        save_prompt(prompt_id, prompt_page.original_framework_user, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value, PromptEnum.PromptPoint.USER.value)
    # 番外场景分析
    if prompt_page.extra_scene_system and len(prompt_page.extra_scene_system) > 0:
        save_prompt(prompt_id, prompt_page.extra_scene_system, PromptEnum.PromptType.EXTRA_SCENE.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.extra_scene_user and len(prompt_page.extra_scene_user) > 0:
        save_prompt(prompt_id, prompt_page.extra_scene_user, PromptEnum.PromptType.EXTRA_SCENE.value, PromptEnum.PromptPoint.USER.value)
    if prompt_page.extra_scene_list and len(prompt_page.extra_scene_list) > 0:
        scene_data = []
        for item in prompt_page.extra_scene_list:
            scene_data.append((prompt_id, item.scene_name, item.scene_identify, item.scene_rule, PromptEnum.PromptType.EXTRA_SCENE.value, PromptEnum.PromptPoint.SCENE.value))
        SqliteDB.execute_batch("INSERT INTO prompt_rules (prompt_id, scene_name, scene_identify, context, point_type, type) VALUES (?, ?, ?, ?, ?, ?)", scene_data)
    # 番外剧情撰写
    if prompt_page.extra_framework_system and len(prompt_page.extra_framework_system) > 0:
        save_prompt(prompt_id, prompt_page.extra_framework_system, PromptEnum.PromptType.EXTRA_FRAMEWORK.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.extra_framework_user and len(prompt_page.extra_framework_user) > 0:
        save_prompt(prompt_id, prompt_page.extra_framework_user, PromptEnum.PromptType.EXTRA_FRAMEWORK.value, PromptEnum.PromptPoint.USER.value)
    # 重复内容整理
    if prompt_page.repetition_system and len(prompt_page.repetition_system) > 0:
        save_prompt(prompt_id, prompt_page.repetition_system, PromptEnum.PromptType.REPETITION.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.repetition_user and len(prompt_page.repetition_user) > 0:
        save_prompt(prompt_id, prompt_page.repetition_user, PromptEnum.PromptType.REPETITION.value, PromptEnum.PromptPoint.USER.value)
    # 章节内容润色
    if prompt_page.polish_system and len(prompt_page.polish_system) > 0:
        save_prompt(prompt_id, prompt_page.polish_system, PromptEnum.PromptType.POLISH.value, PromptEnum.PromptPoint.SYSTEM.value)
    if prompt_page.polish_user and len(prompt_page.polish_user) > 0:
        save_prompt(prompt_id, prompt_page.polish_user, PromptEnum.PromptType.POLISH.value, PromptEnum.PromptPoint.USER.value)

# 保存提示词规则
def save_prompt(prompt_id, prompt_context, point_type, point):
    # 保存系统提示词
    SqliteDB.execute("INSERT INTO prompt_rules (prompt_id, context, point_type, type) VALUES (?, ?, ?, ?)", (prompt_id, prompt_context, point_type, point))

# 导入提示词信息
def import_prompt_template(prompt_page: PromptPageBO):
    # 获取名称
    prompt_id = insert_prompt_conf(prompt_page.name)
    save_prompt_info(prompt_page, prompt_id)

# 删除提示词模版
def remove_prompt(prompt_id):
    # 删除提示词规则
    SqliteDB.execute("DELETE FROM prompt_rules WHERE prompt_id = ?", (prompt_id,))
    # 提示词信息
    SqliteDB.execute("DELETE FROM prompt_info WHERE id = ?", (prompt_id,))