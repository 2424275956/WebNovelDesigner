import time

from config.GlobalMap import APP_STATE
from enums.ChapterEnum import ChapterStatus, ChapterPoint
from enums.ModelInfoEnum import ModelIsEnableEnum
from enums.ProjectEnum import ProjectStatus
from pojo.bo.polish.PolishTransmit import Transmit
from pojo.table import Chapter
from sqlite.ChapterDB import query_next_wait_polish_chapter, query_before_chapter, \
    query_after_chapter, \
    update_chapter_status, query_next_polish_chapter
from sqlite.ProjectDB import edit_project_status
from windows.polish.ChapterPolish import process_chapter_polish, \
    original_scene_chapter_polish, original_framework_chapter_polish, extra_scene_chapter_plish, \
    extra_framework_chapter_polish, repetition_chapter_polish, role_react_chapter_polish, polish_chapter_polish

"""全局节点方法"""
GLOBAL_POLISH_FUNC = {
    ChapterPoint.ROLE_ANALYSIS.value: lambda transmit, attempt: role_react_chapter_polish(transmit, max_num=attempt),
    ChapterPoint.PROCESS_CHOOSES.value: lambda transmit, attempt: process_chapter_polish(transmit, max_num=attempt),
    ChapterPoint.ORIGINAL_SCENE.value: lambda transmit, attempt: original_scene_chapter_polish(transmit, max_num=attempt),
    ChapterPoint.ORIGINAL_FRAMEWORK.value: lambda transmit, attempt: original_framework_chapter_polish(transmit, max_num=attempt),
    ChapterPoint.EXTRA_SCENE.value: lambda transmit, attempt: extra_scene_chapter_plish(transmit, max_num=attempt),
    ChapterPoint.EXTRA_FRAMEWORK.value: lambda transmit, attempt: extra_framework_chapter_polish(transmit, max_num=attempt),
    ChapterPoint.REPETITION_ORGANIZE.value: lambda transmit, attempt: repetition_chapter_polish(transmit, max_num=attempt),
    ChapterPoint.POLISH_CONTENT.value: lambda transmit, attempt: polish_chapter_polish(transmit, max_num=attempt)
}
"""全局节点名称"""
GLOBAL_POINT_NAME = {
    ChapterPoint.ROLE_ANALYSIS.value: "角色档案分析",
    ChapterPoint.PROCESS_CHOOSES.value: "章节流程控制",
    ChapterPoint.ORIGINAL_SCENE.value: "原文场景分析",
    ChapterPoint.ORIGINAL_FRAMEWORK.value: "原文剧情改写",
    ChapterPoint.EXTRA_SCENE.value: "番外场景分析",
    ChapterPoint.EXTRA_FRAMEWORK.value: "番外剧情撰写",
    ChapterPoint.REPETITION_ORGANIZE.value: "重复内容整理",
    ChapterPoint.POLISH_CONTENT.value: "章节内容润色"
}

def polish(transmit: Transmit):
    """改写小说"""

    chapter_attempt_map = {
        ChapterPoint.ROLE_ANALYSIS.value: transmit.polish_conf.role_attempt_num,
        ChapterPoint.PROCESS_CHOOSES.value: transmit.polish_conf.process_attempt_num,
        ChapterPoint.ORIGINAL_SCENE.value: transmit.polish_conf.original_scene_attempt_num,
        ChapterPoint.ORIGINAL_FRAMEWORK.value: transmit.polish_conf.original_framework_attempt_num,
        ChapterPoint.EXTRA_SCENE.value: transmit.polish_conf.extra_scene_attempt_num,
        ChapterPoint.EXTRA_FRAMEWORK.value: transmit.polish_conf.extra_framework_attempt_num,
        ChapterPoint.REPETITION_ORGANIZE.value: transmit.polish_conf.repetition_attempt_num,
        ChapterPoint.POLISH_CONTENT.value: transmit.polish_conf.polish_attempt_num
    }

    # 循环改写章节，按序号获取
    while True:
        # 获取下个章节内容
        if ModelIsEnableEnum.NO_ENABLE.value == transmit.model_conf.polish_is_enable:
            # 未启用润色
            chapter_list = query_next_wait_polish_chapter(transmit.project_id, transmit.chapter_sort)
        else:
            # 启用润色
            chapter_list = query_next_polish_chapter(transmit.project_id, transmit.chapter_sort)
        if chapter_list is None or len(chapter_list) <= 0:
            break
        transmit.chapter_model = Chapter.sqliteToChapter(chapter_list[0])
        transmit.chapter_sort = transmit.chapter_model.sort

        # 初始化章节状态
        update_chapter_status(ChapterStatus.RUNNING.value, transmit.chapter_model.id)
        transmit.chapter_model.status = ChapterStatus.RUNNING.value

        # 更新列表
        transmit.reflushPolishPage()

        # 前述剧情
        get_before_novel(transmit)
        # 后续剧情
        get_after_novel(transmit)

        # 循环处理节点数据
        while True:
            # 节点停止判断
            if transmit.isStopThread():
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理终止")
                return

            # 结果判断
            if ChapterPoint.SUCCESS.value == transmit.chapter_model.point:
                # 判断润色
                if ModelIsEnableEnum.IS_ENABLE.value == transmit.model_conf.polish_is_enable:
                    if transmit.chapter_model.polish_content is None or len(transmit.chapter_model.polish_content) < 1:
                        chapter_polish_parse(transmit, ChapterPoint.POLISH_CONTENT.value, chapter_attempt_map.get(ChapterPoint.POLISH_CONTENT.value, 3))
                        continue

                # 处理完成
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理完成")
                break

            # 状态判断
            if not transmit.isChapterPolishFail():
                chapter_polish_parse(transmit, transmit.chapter_model.point, chapter_attempt_map.get(transmit.chapter_model.point, 3))
            else:
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理失败")
                break

    # 更新项目ID
    edit_project_status(transmit.project_id, ProjectStatus.SUCCESS.value)
    # 更行公共状态
    APP_STATE[transmit.project_id] = ProjectStatus.SUCCESS.value
    # 更新列表
    transmit.runningLog("项目章节全部处理完毕")
    transmit.reflushPolishPage()


def chapter_polish_parse(transmit: Transmit, chapter_point, chapter_attempt):
    # 执行数据
    start_time = time.perf_counter()
    # 当前节点
    this_point = GLOBAL_POINT_NAME.get(chapter_point)
    transmit.runningLog(f"章节：{transmit.chapter_model.title} 开始处理{this_point}节点")
    GLOBAL_POLISH_FUNC.get(chapter_point)(transmit, chapter_attempt)
    transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理完成{this_point}节点，耗时：{time.perf_counter() - start_time:.6f}秒")
    transmit.reflushPolishPage(transmit.chapter_is_stop)


def get_before_novel(transmit: Transmit):
    """
    获取前述剧情
    """
    # 获取前几章内容
    transmit.chapter_model.before_content = ""
    chapter_before_list = query_before_chapter(transmit.project_id, transmit.chapter_model.sort, transmit.polish_conf.polish_before_num)
    if chapter_before_list:
        # 附带章节数
        for chapter_before in chapter_before_list:
            # 转换
            transmit.temp_model = Chapter.sqliteToChapter(chapter_before)

            # 润色内容
            if transmit.temp_model.polish_content and len(transmit.temp_model.polish_content) > 0:
                transmit.chapter_model.before_content += transmit.temp_model.polish_content
                continue

            # 改写内容
            if transmit.temp_model.new_content and len(transmit.temp_model.new_content) > 0:
                transmit.chapter_model.before_content += transmit.temp_model.new_content
                continue

            # 原文内容
            if transmit.temp_model.old_content and len(transmit.temp_model.old_content) > 0:
                transmit.chapter_model.before_content += transmit.temp_model.old_content
                continue


def get_after_novel(transmit: Transmit):
    """
    获取后续剧情简述
    """
    transmit.chapter_model.after_content = ""
    chapter_after_list = query_after_chapter(transmit.project_id, transmit.chapter_model.sort, transmit.polish_conf.polish_after_num)
    if chapter_after_list:
        # 是否首条内容，番外章节 首个章节内容不使用简述剧情，否则世界观会出现错误
        for chapter_after in chapter_after_list:
            # 转换
            transmit.temp_model = Chapter.sqliteToChapter(chapter_after)

            # 润色内容
            if transmit.temp_model.polish_content and len(transmit.temp_model.polish_content) > 0:
                transmit.chapter_model.after_content += transmit.temp_model.polish_content
                continue

            # 改写内容
            if transmit.temp_model.new_content and len(transmit.temp_model.new_content) > 0:
                transmit.chapter_model.after_content += transmit.temp_model.new_content
                continue

            # 原文内容
            if transmit.temp_model.old_content and len(transmit.temp_model.old_content) > 0:
                transmit.chapter_model.after_content += transmit.temp_model.old_content
                continue