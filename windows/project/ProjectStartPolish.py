import threading
import time

import shiboken6
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QMessageBox
from openai import OpenAI

from config.GlobalHttpClient import emergency_stop
from config.GlobalMap import APP_STATE, APP_FUTURE, APP_STOP_EVENT, APP_STREAM_OUT, APP_PROJECT_CHAPTER_ID, \
    APP_STREAM_CHUNK
from config.GlobalOverGraphContext import cleanup_project_over_graph
from config.GlobalProjectPageContext import get_project_page
from enums import PromptEnum
from enums.ModelInfoEnum import ModelIsEnableEnum
from enums.ProjectEnum import ProjectStatus
from pojo.bo.polish import PolishTransmit
from pojo.bo.view_page import ProjectModelPageBO, ProjectPolishPageBO, ProjectOutPageBO
from pojo.bo.view_page.ProjectPageBO import ProjectPageBO
from pojo.table import Project
from sqlite.ModelDB import query_model_by_id
from sqlite.ProjectDB import query_project_by_id
from sqlite.ProjectModelConfDB import query_model_conf_by_project_id
from sqlite.ProjectOutConfDB import query_out_conf_by_project_id
from sqlite.ProjectPolishConfDB import query_polish_conf_by_project_id
from sqlite.PromptDB import query_prompt_template, query_prompt_info_by_id
from utils import paths
from utils.LlmCreateUtil import get_llm_model
from utils.PolishBridge import PolishBridge
from windows.polish.NovelPolish import polish
from windows.project.NovelChapterList import novel_chapter, update_chapter_num, update_chapter_title


def prompt_rules_parse(self, prompt_id, point_type, prompt_type, title):
    """提示词规则处理"""
    prompt_list = query_prompt_template(prompt_id, point_type, prompt_type)
    if prompt_list is None or len(prompt_list) < 1:
        QMessageBox.warning(self, "", f"项目{title}提示词配置信息为空")
        return None
    prompt = prompt_list[0]
    if prompt is None or len(prompt['context']) < 1:
        QMessageBox.warning(self, "", f"项目{title}提示词配置规则为空")
        return None
    return prompt['context']

def model_connection_check(self, model_id, title, model_map):
    """模型校验处理"""
    # 模型ID判断
    if model_id is None:
        QMessageBox.warning(self, "", f"项目{title}模型ID为空")
        return False
    # 判断模型map中是否存在, 存在直接返回
    model = model_map.get(model_id)
    if model:
        return True
    # 校验信息
    model = query_model_by_id(model_id)
    if model is None:
        QMessageBox.warning(self, "", f"项目{title}模型信息为空")
        return False
    if len(model['url']) < 1:
        QMessageBox.warning(self, "", f"项目{title}模型BaseURL地址为空")
        return False
    if len(model['model_id']) < 1:
        QMessageBox.warning(self, "", f"项目{title}模型ID为空")
        return False
    if model['type'] is None:
        QMessageBox.warning(self, "", f"项目{title}模型类型为空")
        return False
    api_key = model['api_key']
    if 1 == model['type'] or 3 == model['type']:
        if len(model['api_key']) < 1:
            QMessageBox.warning(self, "", f"项目{title}模型ApiKey为空")
            return False
    else:
        api_key = "Ollama"
    if model['temperature'] is None:
        QMessageBox.warning(self, "", f"项目{title}模型温度(Temperature)为空")
        return False
    if model['temperature'] < 0 or model['temperature'] > 2.0:
        QMessageBox.warning(self, "", f"项目{title}模型温度(Temperature)范围应0.1~2.0")
        return False
    if model['top_p'] is None:
        QMessageBox.warning(self, "", f"项目{title}模型Top-P为空")
        return False
    if model['top_p'] <= 0 or model['top_p']  > 1.0:
        QMessageBox.warning(self, "", f"项目{title}模型Top-P范围应0.01~1.00")
        return False
    if model['max_token'] is None:
        QMessageBox.warning(self, "", f"项目{title}模型最大Token(Max Tokens)为空")
        return False
    if model['time_out'] is None:
        QMessageBox.warning(self, "", f"项目{title}模型超时时间为空")
        return False
    model_map[model_id] = model
    # 测试连接通畅度
    try:
        client = OpenAI(
            base_url = model['url'],
            api_key= api_key
        )
        # 发送一个极短的请求来测试连通性
        models = client.models.list()
        # next是防止提前返回
        next(iter(models))
        return True
    except Exception as e:
        print(e)
        QMessageBox.warning(self, "错误", f"项目{title}模型连接失败")
        return False

def start(self, project_page: ProjectPageBO):
    """开始处理"""
    transmit = PolishTransmit.Transmit()
    transmit.project_id = project_page.project.id
    # 当前项目ID
    if transmit.project_id is None:
        QMessageBox.warning(self, "配置错误", "项目ID为空")
        return False

    # 获取当前项目状态
    project_status = APP_STATE.get(transmit.project_id)
    if project_status is None:
        QMessageBox.warning(self, "", "当前项目状态为空")
        return False

    # 待开始状态 或 完成状态直接退出
    if ProjectStatus.WAIT.value == project_status or ProjectStatus.SUCCESS.value == project_status:
        # 停止线程
        stop_event = APP_STOP_EVENT.get(transmit.project_id)
        if stop_event:
            stop_event.set()
        # 停止client
        emergency_stop(transmit.project_id)
        # 关闭overGraph
        cleanup_project_over_graph(transmit.project_id)
        # 更新ui
        update_progress(transmit.project_id, chapter_id=APP_PROJECT_CHAPTER_ID[transmit.project_id], is_stop=True)
        return True

    # 获取最新项目信息
    project_info = query_project_by_id(transmit.project_id)
    if project_info is None:
        QMessageBox.warning(self, "", "项目信息为空")
        return False
    project_page.project = Project.sqliteToChapter(project_info)

    """提示词模版信息"""
    # 获取提示词模版
    prompt_id = project_page.project.prompt_id
    if prompt_id is None:
        QMessageBox.warning(self, "", "项目提示词模版ID为空")
        return False

    # 获取提示词模版信息
    prompt_info = query_prompt_info_by_id(prompt_id)
    if prompt_info is None:
        QMessageBox.warning(self, "", "项目提示词配置信息为空")
        return False

    """项目配置"""
    # 模型配置
    model_conf = query_model_conf_by_project_id(transmit.project_id)
    transmit.model_conf = ProjectModelPageBO.sqliteToChapter(model_conf)
    # 改写配置
    polish_conf = query_polish_conf_by_project_id(transmit.project_id)
    transmit.polish_conf = ProjectPolishPageBO.sqliteToChapter(polish_conf)
    # 输出配置
    out_row = query_out_conf_by_project_id(transmit.project_id)
    transmit.out_conf = ProjectOutPageBO.sqliteToChapter(out_row)

    """章节流程控制"""
    # 获取章节流程控制系统提示词规则
    transmit.process_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.PROCESS.value, PromptEnum.PromptPoint.SYSTEM.value, "章节流程控制系统")
    if transmit.process_system is None:
        return False
    # 获取章节流程控制用户提示词规则
    transmit.process_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.PROCESS.value, PromptEnum.PromptPoint.USER.value, "章节流程控制用户")
    if transmit.process_user is None:
        return False
    """原文场景分析"""
    # 获取原文场景分析系统提示词规则
    transmit.original_scene_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.ORIGINAL_SCENE.value, PromptEnum.PromptPoint.SYSTEM.value, "原文场景分析系统")
    if transmit.original_scene_system is None:
        return False
    # 获取原文场景分析用户提示词规则
    transmit.original_scene_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.ORIGINAL_SCENE.value, PromptEnum.PromptPoint.USER.value, "原文场景分析用户")
    if transmit.original_scene_user is None:
        return False
    # 获取原文场景分析场景提示词规则
    # 1. 获取全部场景规则
    scene_prompt_list = query_prompt_template(prompt_id, PromptEnum.PromptType.ORIGINAL_SCENE.value, PromptEnum.PromptPoint.SCENE.value)
    if scene_prompt_list is None or len(scene_prompt_list) < 1:
        QMessageBox.warning(self, "", "项目原文场景分析场景提示词配置信息为空")
        return False
    # 2. 定义存储配置信息
    transmit.original_scene_identity = {}
    transmit.original_scene_polish = {}
    for scene_prompt in scene_prompt_list:
        if len(scene_prompt['scene_name']) < 1:
            QMessageBox.warning(self, "", f"项目原文场景分析场景提示词，序号：{scene_prompt['sort']} 场景名称为空")
            return False
        if len(scene_prompt['scene_identify']) < 1:
            QMessageBox.warning(self, "", f"项目原文场景分析场景提示词，序号：{scene_prompt['sort']} 场景识别规则为空")
            return False
        if len(scene_prompt['context']) < 1:
            QMessageBox.warning(self, "", f"项目原文场景分析场景提示词，序号：{scene_prompt['sort']} 场景改写规则为空")
            return False
        transmit.original_scene_identity[scene_prompt['scene_name']] = scene_prompt['scene_identify']
        transmit.original_scene_polish[scene_prompt['scene_name']] = scene_prompt['context']
    """原文剧情改写"""
    # 获取原文剧情改写系统提示词规则
    transmit.original_framework_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value, PromptEnum.PromptPoint.SYSTEM.value, "原文剧情改写系统")
    if transmit.original_framework_system is None:
        return False
    # 获取原文剧情改写用户提示词规则
    transmit.original_framework_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value, PromptEnum.PromptPoint.USER.value, "原文剧情改写用户")
    if transmit.original_framework_user is None:
        return False
    """番外场景分析"""
    # 获取番外场景分析系统提示词规则
    transmit.extra_scene_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.EXTRA_SCENE.value, PromptEnum.PromptPoint.SYSTEM.value, "番外场景分析系统")
    if transmit.extra_scene_system is None:
        return False
    # 获取番外场景分析用户提示词规则
    transmit.extra_scene_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.EXTRA_SCENE.value, PromptEnum.PromptPoint.USER.value, "番外场景分析用户")
    if transmit.extra_scene_user is None:
        return False
    # 获取番外场景分析场景提示词规则
    # 1. 获取全部场景规则
    extra_scene_prompt_list = query_prompt_template(prompt_id, PromptEnum.PromptType.EXTRA_SCENE.value, PromptEnum.PromptPoint.SCENE.value)
    if extra_scene_prompt_list is None or len(extra_scene_prompt_list) < 1:
        QMessageBox.warning(self, "", "项目番外场景分析场景提示词配置信息为空")
        return False
    # 2. 定义存储配置信息
    transmit.extra_scene_identify = {}
    transmit.extra_scene_polish = {}
    for scene_prompt in extra_scene_prompt_list:
        if len(scene_prompt['scene_name']) < 1:
            QMessageBox.warning(self, "", f"项目番外场景分析场景提示词，序号：{scene_prompt['sort']} 场景名称为空")
            return False
        if len(scene_prompt['scene_identify']) < 1:
            QMessageBox.warning(self, "", f"项目番外场景分析场景提示词，序号：{scene_prompt['sort']} 场景识别规则为空")
            return False
        if len(scene_prompt['context']) < 1:
            QMessageBox.warning(self, "", f"项目番外场景分析场景提示词，序号：{scene_prompt['sort']} 场景改写规则为空")
            return False
        transmit.extra_scene_identify[scene_prompt['scene_name']] = scene_prompt['scene_identify']
        transmit.extra_scene_polish[scene_prompt['scene_name']] = scene_prompt['context']
    """番外剧情撰写"""
    # 获取番外剧情撰写系统提示词规则
    transmit.extra_framework_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.EXTRA_FRAMEWORK.value, PromptEnum.PromptPoint.SYSTEM.value, "番外剧情撰写系统")
    if transmit.extra_framework_system is None:
        return False
    # 获取番外剧情撰写用户提示词规则
    transmit.extra_framework_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.EXTRA_FRAMEWORK.value, PromptEnum.PromptPoint.USER.value, "番外剧情撰写用户")
    if transmit.extra_framework_user is None:
        return False
    """重复内容整理"""
    # 获取重复内容整理系统提示词规则
    transmit.repetition_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.REPETITION.value, PromptEnum.PromptPoint.SYSTEM.value, "重复内容整理系统")
    if transmit.repetition_system is None:
        return False
    # 获取重复内容整理用户提示词规则
    transmit.repetition_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.REPETITION.value, PromptEnum.PromptPoint.USER.value, "重复内容整理用户")
    if transmit.repetition_user is None:
        return False
    """章节内容润色"""
    if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
        # 获取章节内容润色系统提示词规则
        transmit.polish_system = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.POLISH.value, PromptEnum.PromptPoint.SYSTEM.value, "章节内容润色系统")
        if transmit.polish_system is None:
            return False
        # 获取章节内容润色用户提示词规则
        transmit.polish_user = prompt_rules_parse(self, prompt_id, PromptEnum.PromptType.POLISH.value, PromptEnum.PromptPoint.USER.value, "章节内容润色用户")
        if transmit.polish_user is None:
            return False

    """主角团队"""
    # 男主角
    if transmit.polish_conf.male_lead is None:
        QMessageBox.warning(self, "", "男主角团队信息为空")
        return False
    # 女主角
    if transmit.polish_conf.heroine is None:
        QMessageBox.warning(self, "", "女主角团队信息为空")
        return False

    """模型配置"""
    model_map = {}
    # 获取角色档案分析模型配置信息
    if not model_connection_check(self, transmit.model_conf.role_model_id, "角色档案分析", model_map):
        return False
    # 获取章节流程控制模型配置信息
    if not model_connection_check(self, transmit.model_conf.process_model_id, "章节流程控制", model_map):
        return False
    ## 获取原文场景分析模型配置信息
    if not model_connection_check(self, transmit.model_conf.original_scene_model_id, "原文场景分析", model_map):
        return False
    ## 获取原文剧情改写模型配置信息
    if not model_connection_check(self, transmit.model_conf.original_framework_model_id, "原文剧情改写", model_map):
        return False
    ## 获取番外场景分析模型配置信息
    if not model_connection_check(self, transmit.model_conf.extra_scene_model_id, "番外场景分析", model_map):
        return False
    ## 获取番外剧情撰写模型配置信息
    if not model_connection_check(self, transmit.model_conf.extra_framework_model_id, "番外剧情撰写", model_map):
        return False
    # 获取重复内容整理模型配置信息
    if not model_connection_check(self, transmit.model_conf.repetition_model_id, "重复内容整理", model_map):
        return False
    # 获取章节内容润色模型配置信息
    if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
        if not model_connection_check(self, transmit.model_conf.polish_model_id, "章节内容润色", model_map):
            return False

    """模型llm创建"""
    # 角色档案分析
    role_model = model_map[transmit.model_conf.role_model_id]
    transmit.role_llm = get_llm_model(role_model, transmit.project_id, transmit.model_conf.role_thinking_effort, transmit.model_conf.role_is_thinking, transmit.model_conf.role_thinking_budget)
    # 章节流程控制
    process_model = model_map[transmit.model_conf.process_model_id]
    transmit.process_llm = get_llm_model(process_model, transmit.project_id, transmit.model_conf.process_thinking_effort, transmit.model_conf.process_is_thinking, transmit.model_conf.process_thinking_budget)
    # 原文场景分析
    original_scene_model = model_map[transmit.model_conf.original_scene_model_id]
    transmit.original_scene_llm = get_llm_model(original_scene_model, transmit.project_id, transmit.model_conf.original_scene_thinking_effort, transmit.model_conf.original_scene_is_thinking, transmit.model_conf.original_scene_thinking_budget)
    # 原文剧情改写
    original_framework_model = model_map[transmit.model_conf.original_framework_model_id]
    transmit.original_framework_llm = get_llm_model(original_framework_model, transmit.project_id, transmit.model_conf.original_framework_thinking_effort, transmit.model_conf.original_framework_is_thinking, transmit.model_conf.original_framework_thinking_budget)
    # 番外场景分析
    extra_scene_model = model_map[transmit.model_conf.extra_scene_model_id]
    transmit.extra_scene_llm = get_llm_model(extra_scene_model, transmit.project_id, transmit.model_conf.extra_scene_thinking_effort, transmit.model_conf.extra_scene_is_thinking, transmit.model_conf.extra_scene_thinking_budget)
    # 番外剧情撰写
    extra_framework_model = model_map[transmit.model_conf.extra_framework_model_id]
    transmit.extra_framework_llm = get_llm_model(extra_framework_model, transmit.project_id, transmit.model_conf.extra_framework_thinking_effort, transmit.model_conf.extra_framework_is_thinking, transmit.model_conf.extra_framework_thinking_budget)
    # 重复内容整理
    repetition_model = model_map[transmit.model_conf.repetition_model_id]
    transmit.repetition_llm = get_llm_model(repetition_model, transmit.project_id, transmit.model_conf.repetition_thinking_effort, transmit.model_conf.repetition_is_thinking, transmit.model_conf.repetition_thinking_budget)
    # 章节内容润色
    if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
        polish_model = model_map[transmit.model_conf.polish_model_id]
        transmit.polish_llm = get_llm_model(polish_model, transmit.project_id, transmit.model_conf.polish_thinking_effort, transmit.model_conf.polish_is_thinking, transmit.model_conf.polish_thinking_budget)

    # 处理模型任务
    future = APP_FUTURE.get(transmit.project_id)
    if future:
        # 任务还在执行
        if not future.done():
            # 发送停止事件
            stop_event = APP_STOP_EVENT.get(transmit.project_id)
            if stop_event:
                stop_event.set()
            else:
                QMessageBox.warning(self, "", "项目存在旧任务线程但未获取到停止事件信息")
                return False
            # 循环3次，每次5秒钟
            for i in range(3):
                # 睡眠5秒钟
                time.sleep(5)
                # 判断任务状态, 结束退出循环
                if future.done():
                    break
            # 判断3次循环后，是否依旧未结束
            if not future.done():
                QMessageBox.warning(self, "", "项目存在旧任务线程且尝试结束失败，请等待一段时间后重试")
                return False

    # 生成新的停止事件
    APP_STOP_EVENT[transmit.project_id] = threading.Event()
    # 创建新的任务
    bridge = PolishBridge()
    bridge.progress.connect(lambda project_id, chapter_id, is_stop: update_progress(project_id, chapter_id=chapter_id, is_stop=is_stop))
    bridge.running_log.connect(lambda project_id, log: update_running_log(project_id, log))
    bridge.stream_out.connect(lambda project_id, chunk, one_chunk: update_stream_out(project_id, chunk, one_chunk))
    transmit.project_bridge = bridge
    future = self.executor.submit(polish, transmit)
    # 放入全局
    APP_FUTURE[transmit.project_id] = future
    return True


def update_progress(project_id, chapter_id=None, is_stop=False):
    """在主线程中执行"""
    project_page = get_project_page(project_id)
    # 判断对象是否销毁
    if not shiboken6.isValid(project_page.chapter_list):
        return
    if not shiboken6.isValid(project_page.all_chapter_count):
        return
    if not shiboken6.isValid(project_page.success_chapter_count):
        return
    if not shiboken6.isValid(project_page.fail_chapter_count):
        return
    if not shiboken6.isValid(project_page.wait_chapter_count):
        return
    if not shiboken6.isValid(project_page.expansion_chapter_count):
        return
    if not shiboken6.isValid(project_page.project_status_color):
        return
    if not shiboken6.isValid(project_page.project_status_title):
        return
    # 判断是否已停止
    project_status = APP_STATE.get(project_id)
    if ProjectStatus.RUNNING.value != project_status and not is_stop:
        return
    # 记录项目章节ID
    if chapter_id is not None:
        APP_PROJECT_CHAPTER_ID[project_id] = chapter_id
    # 更新信息
    novel_chapter(project_page, chapter_id=chapter_id, is_stop=is_stop)
    update_chapter_num(project_page, project_id)
    update_chapter_title(project_page, project_id)

def update_running_log(project_id, log):
    """在主线程中执行"""
    path = paths.user_data_path(f"logs/project-{project_id}.log")
    with open(path, 'a', encoding='utf-8', buffering=1) as f:
        print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {log}", file=f, flush=True)

def update_stream_out(project_id, chunk, one_chunk):
    """在主线程中执行"""
    project_page = get_project_page(project_id)
    if one_chunk:
        APP_STREAM_CHUNK[project_id] = ""
        APP_STREAM_OUT[project_id] = "" + chunk
    else:
        APP_STREAM_OUT[project_id] += chunk
        # 判断是否重复消费
        if APP_STREAM_CHUNK[project_id] == chunk:
            return
        else:
            APP_STREAM_CHUNK[project_id] = chunk

    if project_page.project.id == project_id:
        if one_chunk:
            project_page.stream_context.setPlainText(APP_STREAM_OUT[project_id])
            return

        # 判断是否在底部
        sb = project_page.stream_context.verticalScrollBar()
        at_bottom = sb.value() >= sb.maximum() - 4

        # 用一个临时 cursor 定位到文档末尾，不动全局 textCursor
        cursor = QTextCursor(project_page.stream_context.document())
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(chunk)

        # 3. 只有原本在底部，才把视图滚到底
        if at_bottom:
            sb.setValue(sb.maximum())