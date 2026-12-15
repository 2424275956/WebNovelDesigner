import asyncio

from langchain.agents import create_agent
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

from config.GlobalGraphContext import AppContext, get_embedding_model
from config.GlobalMap import APP_CHAPTER_SORT_QUEUE, APP_CHAPTER_CONFIRM_USER_MAP
from config.GlobalOverGraphContext import get_project_over_graph
from enums.ChapterEnum import ChapterType, ChapterStatus, ChapterPoint
from enums.ModelInfoEnum import ModelIsEnableEnum
from pojo.bo.polish.PolishTransmit import Transmit
from pojo.bo.process.ProcessPromptResult import ProcessPromptResult
from pojo.bo.scene.ScenePromptResult import ScenePromptResult
from pojo.bo.stream.LlmStreamResult import LlmStreamResult
from prompt.RolePrompt import get_role_prompt
from sqlite.ChapterDB import update_chapter_role_to_process, update_chapter_status, \
    update_chapter_process_to_original_scene, update_chapter_scene_to_framework, \
    update_chapter_framework_to_repetition, \
    update_chapter_framework_to_success, \
    update_chapter_scene_to_success, query_chapter_by_id, insert_extra_chapter, update_chapter_polish_to_success, \
    update_chapter_framework_to_polish
from stream.LlmStreamRetryable import RetryableStreamChain
from stream.LlmStreamValidator import StreamingValidator
from tools.RoleReActTools import query_role_by_name, query_role_by_link_name, \
    upsert_role_archives, remove_role_archives, query_relation_archives, merge_relation_archives, \
    upsert_relation_archives, remove_relation_archives, update_chapter_relation_archives, remove_peer_role_edges, \
    upsert_peer_role_edges
from utils.ChapterContextParseUtil import parse_context
from windows.polish.DynamicPromptTemplate import \
    get_process_prompt_template, get_original_scene_prompt_template, get_original_framework_prompt_template, \
    get_extra_scene_prompt_template, get_extra_framework_prompt_template, \
    get_repetition_prompt_template, get_polish_prompt_template


def role_react_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    """角色档案分析处理-ReAct版本"""
    try:
        sys_prompt = get_role_prompt(transmit)
        sys_prompt = sys_prompt.replace("{male_lead}", transmit.polish_conf.male_lead).replace("{heroine}", transmit.polish_conf.heroine)
        APP_CHAPTER_SORT_QUEUE[transmit.chapter_model.id] = None
        APP_CHAPTER_CONFIRM_USER_MAP[transmit.chapter_model.id] = []
        # 创建ReAct链
        role_agent = create_agent(
            model=transmit.role_llm,
            tools=[query_role_by_name, query_role_by_link_name,
                upsert_role_archives, remove_role_archives, query_relation_archives,
                merge_relation_archives, upsert_relation_archives, remove_relation_archives,
                update_chapter_relation_archives, remove_peer_role_edges, upsert_peer_role_edges],
            system_prompt=sys_prompt,
            context_schema=AppContext,
        ).with_config({
            "recursion_limit": 360
        })

        # 处理章节内容
        sort_context = parse_context(transmit.chapter_model.old_content)

        # 用户提示词
        user_msg = (
            f"""
            <source-text>
            {sort_context}
            </source-text>
            """
        )

        transmit.runningLog(f"章节：{transmit.chapter_model.title} ReAct 角色档案分析开始，尝试次数：{for_num}/{max_num}")
        # 执行操作
        role_agent.invoke(
            {"messages": [{"role": "user", "content": user_msg}]},
            context=AppContext(
                overgraph=get_project_over_graph(transmit.project_id),
                embedding=get_embedding_model(),
                chapter_id=transmit.chapter_model.id,
                peer_is_enable=transmit.polish_conf.role_peer_is_enable,
                area_is_enable=transmit.polish_conf.role_area_is_enable
            )
        )
        transmit.runningLog(f"章节：{transmit.chapter_model.title} ReAct 角色档案分析结束")

        # 查询最新信息
        current_chapter = query_chapter_by_id(transmit.chapter_model.id)
        # 是否保存关联信息校验
        relation_content = current_chapter['relation_content']
        if relation_content is None or len(relation_content) < 1:
            if max_num == for_num:
                update_chapter_status(4, transmit.chapter_model.id)
                transmit.chapterParseFail()
                return
            else:
                role_react_chapter_polish(transmit, for_num + 1)
                return

        # 取出最后
        update_chapter_role_to_process(transmit.chapter_model.id)
        transmit.chapter_model.point = ChapterPoint.PROCESS_CHOOSES.value
        transmit.chapter_model.relation_content = relation_content
        del APP_CHAPTER_CONFIRM_USER_MAP[transmit.chapter_model.id]
        del APP_CHAPTER_SORT_QUEUE[transmit.chapter_model.id]
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} ReAct 角色档案分析异常：{e}")
        # 清除kv
        del APP_CHAPTER_CONFIRM_USER_MAP[transmit.chapter_model.id]
        del APP_CHAPTER_SORT_QUEUE[transmit.chapter_model.id]
        # 退出循环
        if transmit.isStopThread():
            transmit.chapterParseFail()
            return
        if max_num == for_num:
            update_chapter_status(4, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return
        else:
            role_react_chapter_polish(transmit, for_num + 1)
            return

def process_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    try:
        """章节流程控制处理"""

        # 若小于流程直接跳到原文场景分析
        if transmit.chapter_model.sort <= transmit.polish_conf.extra_start_num * 2:
            update_chapter_process_to_original_scene("{}", ChapterPoint.ORIGINAL_SCENE.value, transmit.chapter_model.id)
            transmit.chapter_model.point = ChapterPoint.ORIGINAL_SCENE.value
            transmit.chapter_model.process_content = "{}"
            return

        # 模型处理
        process_chain = (
            RunnableLambda(get_process_prompt_template) |
            transmit.process_llm |
            StrOutputParser()
        )
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节流程控制开始，尝试次数：{for_num}/{max_num}")
        process = process_chain.invoke({
            "relation_analysis": transmit.chapter_model.relation_content,
            "process_prompt_system": transmit.process_system,
            "process_prompt_user": transmit.process_user,
            "reference_before_text": transmit.chapter_model.before_content,
            "original_text": transmit.chapter_model.old_content,
        })
        raw_text = process.content if hasattr(process, 'content') else str(process)
        raw_text = raw_text.replace("```json", "").replace("```", "")
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节流程控制结束，长度为：{len(raw_text)}")
        process_data = ProcessPromptResult.model_validate_json(raw_text)

        # 判断
        if process_data is None:
            if max_num == for_num:
                update_chapter_status(4, transmit.chapter_model.id)
                transmit.chapterParseFail()
                return
            else:
                process_chapter_polish(transmit, for_num + 1)
                return

        # 更新
        extra = process_data.extra

        # 更新文本
        update_chapter_process_to_original_scene(process_data.model_dump_json(), ChapterPoint.ORIGINAL_SCENE.value, transmit.chapter_model.id)
        transmit.chapter_model.point = ChapterPoint.ORIGINAL_SCENE.value
        transmit.chapter_model.process_content = process_data.model_dump_json()

        # 状态判断
        if "true" in str(extra).lower():
            # 新增番外章节
            insert_extra_chapter(transmit.chapter_model)
            # 查询下个内容
            transmit.chapter_sort = transmit.chapter_model.sort - 2
            transmit.chapter_model.point = ChapterPoint.SUCCESS.value
            transmit.chapter_is_stop = True
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节流程控制异常：{e}")
        # 退出循环
        if transmit.isStopThread():
            transmit.chapterParseFail()
            return
        if max_num == for_num:
            update_chapter_status(4, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return
        else:
            process_chapter_polish(transmit, for_num + 1)
            return

def original_scene_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    try:
        """原文场景分析"""

        original_chain = (
            RunnableLambda(get_original_scene_prompt_template) |
            transmit.original_scene_llm.with_structured_output(ScenePromptResult)
        )
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文场景分析开始，尝试次数：{for_num}/{max_num}")
        original_scene = original_chain.invoke({
            "relation_analysis": transmit.chapter_model.relation_content,
            "original_scene_prompt_system": transmit.original_scene_system,
            "original_scene_prompt_user": transmit.original_scene_user,
            "original_text": transmit.chapter_model.old_content,
            "scene_list": str(transmit.original_scene_identity)
        })
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文场景分析结束")
        # 格式校验
        scene = ScenePromptResult.model_validate(original_scene)
        # 更新状态
        if scene.is_polish:
            update_chapter_scene_to_framework(scene.model_dump_json(), ChapterPoint.ORIGINAL_FRAMEWORK.value, transmit.chapter_model.id)
            transmit.chapter_model.point = ChapterPoint.ORIGINAL_FRAMEWORK.value
            transmit.chapter_model.scene_content = scene.model_dump_json()
        else:
            update_chapter_scene_to_success(scene.model_dump_json(), transmit.chapter_model.id)
            transmit.chapter_model.point = ChapterPoint.SUCCESS.value
            transmit.chapter_model.scene_content = scene.model_dump_json()
        return True
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文场景分析异常：{e}")
        # 退出循环
        if transmit.isStopThread():
            transmit.chapterParseFail()
            return False
        if max_num == for_num:
            update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return False
        else:
            return original_scene_chapter_polish(transmit, for_num + 1)

async def generate_stream_polish(chain, inputs, chapter_point, transmit: Transmit, msg) -> LlmStreamResult:
    stream_chain = RetryableStreamChain(
        chain=chain,
        validator_factory=lambda : StreamingValidator(
            window_size=transmit.out_conf.repetition_windows_size,
            similarity_threshold=transmit.out_conf.repetition_windows_threshold,
            onomatopoeia_threshold=transmit.out_conf.onomatopoeia_threshold
        ),
        transmit=transmit,
        inputs=inputs,
        on_chunk=lambda text, one_chunk: transmit.project_bridge.stream_out.emit(transmit.project_id, text, one_chunk), # 实时打印
        on_retry=lambda log: transmit.runningLog(f"章节：{transmit.chapter_model.title} {msg}流式输出：{log}"),
        chapter_point=chapter_point
    )
    try:
        result = await stream_chain.async_invoke_with_retry()
        transmit.runningLog(f"章节：{transmit.chapter_model.title} {msg}流式输出长度为：{len(result.context)}")
        # 替换{ 与 }
        if len(result.context) > 0:
            result.context = result.context.replace("{", "(")
            result.context = result.context.replace("}", "")
        return result

    except RuntimeError as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} {msg}流式输出异常：{e}")
        return LlmStreamResult()

def original_framework_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    try:
        """原文剧情改写"""
        scene = ScenePromptResult.model_validate_json(transmit.chapter_model.scene_content)
        # 获取场景map
        original_analysis_text = {}
        for analysis in scene.scene_list:
            scene = transmit.original_scene_polish.get(analysis)
            original_analysis_text[analysis] = scene

        # 脉络修改
        original_framework_chain = (
            RunnableLambda(get_original_framework_prompt_template) |
            transmit.original_framework_llm |
            StrOutputParser()
        )
        inputs = {
            "relation_analysis": transmit.chapter_model.relation_content,
            "framework_analysis": str(original_analysis_text),
            "system_prompt": transmit.original_framework_system,
            "user_prompt": transmit.original_framework_user,
            "reference_before_text": transmit.chapter_model.before_content,
            "original_text": parse_context(transmit.chapter_model.old_content),
            "male_lead": transmit.polish_conf.male_lead,
            "heroine": transmit.polish_conf.heroine
        }
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文剧情改写开始，尝试次数：{for_num}/{max_num}")
        result = asyncio.run(generate_stream_polish(original_framework_chain, inputs, ChapterPoint.ORIGINAL_FRAMEWORK.value, transmit, "原文剧情改写"))
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文剧情改写结束，长度为：{len(result.context)}")

        # 长度判断
        old_len = max(transmit.polish_conf.original_framework_threshold_len, len(transmit.chapter_model.old_content))
        if len(result.context) < old_len:
            transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文剧情改写长度低于阈值：{len(result.context)}/{old_len}")
            if max_num == for_num:
                update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
                transmit.chapterParseFail()
            else:
                original_framework_chapter_polish(transmit, for_num + 1)
            return

        # 更新状态
        if result.is_check_repetition:
            """需要进行重复内容整理"""
            update_chapter_framework_to_repetition(result.context, transmit.chapter_model.id)
            transmit.chapter_model.point = ChapterPoint.REPETITION_ORGANIZE.value
            transmit.chapter_model.new_content = result.context
        else:
            """不需要进行重复内容整理"""
            if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
                update_chapter_framework_to_polish(result.context, transmit.chapter_model.id)
                transmit.chapter_model.point = ChapterPoint.POLISH_CONTENT.value
                transmit.chapter_model.new_content = result.context
            else:
                update_chapter_framework_to_success(result.context, transmit.chapter_model.id)
                transmit.chapter_model.point = ChapterPoint.SUCCESS.value
                transmit.chapter_model.new_content = result.context
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 原文剧情改写异常：{e}")
        # 退出循环
        if transmit.isStopThread():
            transmit.chapterParseFail()
            return
        if max_num == for_num:
            update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return
        else:
            original_framework_chapter_polish(transmit, for_num + 1)
            return

def extra_scene_chapter_plish(transmit: Transmit, for_num=1, max_num=3):
    try:
        """番外场景分析"""
        extra_scene_chain = (
            RunnableLambda(get_extra_scene_prompt_template) |
            transmit.extra_scene_llm.with_structured_output(ScenePromptResult)
        )
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外场景分析开始，尝试次数：{for_num}/{max_num}")
        extra_scene = extra_scene_chain.invoke({
                "extra_scene_prompt_system": transmit.extra_scene_system,
                "extra_scene_prompt_user": transmit.extra_scene_user,
                "reference_before_text": transmit.chapter_model.before_content,
                "reference_after_text": transmit.chapter_model.after_content,
                "relation_analysis": transmit.chapter_model.relation_content,
                "process_analysis": transmit.chapter_model.process_content,
                "scene_list": str(transmit.extra_scene_identify)
        })
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外场景分析结束")
        # 格式校验
        scene = ScenePromptResult.model_validate(extra_scene)
        # 更新信息
        update_chapter_scene_to_framework(scene.model_dump_json(), ChapterPoint.EXTRA_FRAMEWORK.value, transmit.chapter_model.id)
        transmit.chapter_model.scene_content = scene.model_dump_json()
        transmit.chapter_model.point = ChapterPoint.EXTRA_FRAMEWORK.value
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外场景分析异常：{e}")
        # 退出循环
        if transmit.isStopThread():
            transmit.chapterParseFail()
            return
        if max_num == for_num:
            update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
            transmit.chapterParseFail()
        else:
            extra_scene_chapter_plish(transmit, for_num + 1)

def extra_framework_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    try:
        """番外剧情撰写"""
        scene = ScenePromptResult.model_validate_json(transmit.chapter_model.scene_content)
        # 获取场景map
        extra_analysis_text = {}
        for extra_scene in scene.scene_list:
            scene = transmit.extra_scene_polish.get(extra_scene)
            extra_analysis_text[extra_scene] = scene

        extra_framework_chain = (
                RunnableLambda(get_extra_framework_prompt_template) |
                transmit.extra_framework_llm |
                StrOutputParser()
        )
        # 英文含量校验
        inputs = {
            "system_prompt": transmit.extra_framework_system,
            "user_prompt": transmit.extra_framework_user,
            "framework_analysis": str(extra_analysis_text),
            "reference_before_text": transmit.chapter_model.before_content,
            "reference_after_text": transmit.chapter_model.after_content,
            "relation_analysis": transmit.chapter_model.relation_content,
            "create_framework_text": transmit.chapter_model.process_content,
            "male_lead": transmit.polish_conf.male_lead,
            "heroine": transmit.polish_conf.heroine
        }
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外剧情撰写开始，尝试次数：{for_num}/{max_num}")
        result = asyncio.run(generate_stream_polish(extra_framework_chain, inputs, ChapterPoint.EXTRA_FRAMEWORK.value, transmit, "番外剧情撰写"))
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外剧情撰写结束，长度为：{len(result.context)}")

        # 长度判断
        if len(result.context) < transmit.polish_conf.extra_framework_threshold_len:
            transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外剧情撰写长度低于阈值：{len(result.context)}/{transmit.polish_conf.extra_framework_threshold_len}")
            if max_num == for_num:
                update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
                transmit.chapterParseFail()
            else:
                extra_framework_chapter_polish(transmit, for_num + 1)
            return

        # 更新状态
        if result.is_check_repetition:
            """需要重复内容整理"""
            update_chapter_framework_to_repetition(result.context, transmit.chapter_model.id)
            transmit.chapter_model.new_content = result.context
            transmit.chapter_model.point = ChapterPoint.REPETITION_ORGANIZE.value
        else:
            """不需要重复内容整理"""
            if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
                update_chapter_framework_to_polish(result.context, transmit.chapter_model.id)
                transmit.chapter_model.new_content = result.context
                transmit.chapter_model.point = ChapterPoint.POLISH_CONTENT.value
            else:
                update_chapter_framework_to_success(result.context, transmit.chapter_model.id)
                transmit.chapter_model.new_content = result.context
                transmit.chapter_model.point = ChapterPoint.SUCCESS.value

    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 番外剧情撰写异常：{e}")
        # 退出循环
        if transmit.isStopThread():
            transmit.chapterParseFail()
            return
        if max_num == for_num:
            update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return
        else:
            extra_framework_chapter_polish(transmit, for_num + 1)
            return

def repetition_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    """重复内容整理"""

    try:
        repetition_chain = (
            RunnableLambda(get_repetition_prompt_template) |
            transmit.repetition_llm |
            StrOutputParser()
        )
        inputs = {
            "system_prompt": transmit.repetition_system,
            "user_prompt": transmit.repetition_user,
            "polish_text": transmit.chapter_model.new_content
        }
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 重复内容整理开始，尝试次数：{for_num}/{max_num}")
        result = asyncio.run(generate_stream_polish(repetition_chain, inputs, ChapterPoint.REPETITION_ORGANIZE.value, transmit, "重复内容整理"))
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 重复内容整理结束，长度为：{len(result.context)}")

        # 长度判断
        old_len = transmit.polish_conf.repetition_threshold_len
        if ChapterType.ORIGINAL_POLISH.value == transmit.chapter_model.type:
            old_len = max(old_len, len(transmit.chapter_model.old_content))
        if len(result.context) < old_len:
            transmit.runningLog(f"章节：{transmit.chapter_model.title} 重复内容整理长度低于阈值：{len(result.context)}/{old_len}")
            if max_num == for_num:
                update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
                transmit.chapterParseFail()
            else:
                repetition_chapter_polish(transmit, for_num + 1)
            return

        # 结果处理
        if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
            update_chapter_framework_to_polish(result.context, transmit.chapter_model.id)
            transmit.chapter_model.new_content = result.context
            transmit.chapter_model.point = ChapterPoint.POLISH_CONTENT.value
        else:
            update_chapter_framework_to_success(result.context, transmit.chapter_model.id)
            transmit.chapter_model.new_content = result.context
            transmit.chapter_model.point = ChapterPoint.SUCCESS.value
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 重复内容整理异常：{e}")
        if max_num == for_num:
            update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return
        else:
            repetition_chapter_polish(transmit, for_num + 1)
            return

def polish_chapter_polish(transmit: Transmit, for_num=1, max_num=3):
    """章节内容润色"""

    try:
        polish_chain = (
            RunnableLambda(get_polish_prompt_template) |
            transmit.polish_llm |
            StrOutputParser()
        )
        inputs = {
            "system_prompt": transmit.polish_system,
            "user_prompt": transmit.polish_user,
            "polish_text": transmit.chapter_model.new_content
        }
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节内容润色开始，尝试次数：{for_num}/{max_num}")
        result = asyncio.run(generate_stream_polish(polish_chain, inputs, ChapterPoint.POLISH_CONTENT.value, transmit, "章节内容润色"))
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节内容润色结束，长度为：{len(result.context)}")

        # 长度判断
        old_len = transmit.polish_conf.polish_threshold_len
        if ChapterType.ORIGINAL_POLISH.value == transmit.chapter_model.type:
            old_len = max(old_len, len(transmit.chapter_model.old_content))
        if len(result.context) < old_len:
            transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节内容润色长度低于阈值：{len(result.context)}/{old_len}")
            if max_num == for_num:
                update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
                transmit.chapterParseFail()
            else:
                polish_chapter_polish(transmit, for_num + 1)
            return

        # 结果处理
        update_chapter_polish_to_success(result.context, transmit.chapter_model.id)
        transmit.chapter_model.polish_content = result.context
        transmit.chapter_model.point = ChapterPoint.SUCCESS.value
    except Exception as e:
        transmit.runningLog(f"章节：{transmit.chapter_model.title} 章节内容润色异常：{e}")
        if max_num == for_num:
            update_chapter_status(ChapterStatus.FAIL.value, transmit.chapter_model.id)
            transmit.chapterParseFail()
            return
        else:
            polish_chapter_polish(transmit, for_num + 1)
            return