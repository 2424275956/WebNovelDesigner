import time

from config.GlobalMap import APP_STATE
from pojo.bo.polish.PolishTransmit import Transmit
from pojo.table import Chapter
from pojo.table.Chapter import ChapterPoint, ChapterStatus, ChapterType
from sqlite.ChapterDB import query_next_wait_polish_chapter, query_before_chapter, \
    query_after_chapter, \
    update_chapter_status
from sqlite.ProjectDB import edit_project_status
from windows.polish.ChapterPolish import process_chapter_polish, \
    original_scene_chapter_polish, original_framework_chapter_polish, extra_scene_chapter_plish, \
    extra_framework_chapter_polish, polish_chapter_repetition, role_react_chapter_polish

"""全局润色方法"""
GLOBAL_POLISH_FUNC = {
    ChapterPoint.ROLE_ANALYSIS.value: role_react_chapter_polish,
    ChapterPoint.PROCESS_CHOOSES.value: process_chapter_polish,
    ChapterPoint.ORIGINAL_SCENE.value: original_scene_chapter_polish,
    ChapterPoint.ORIGINAL_FRAMEWORK.value: original_framework_chapter_polish,
    ChapterPoint.EXTRA_SCENE.value: extra_scene_chapter_plish,
    ChapterPoint.EXTRA_FRAMEWORK.value: extra_framework_chapter_polish,
    ChapterPoint.REPETITION_ORGANIZE.value: polish_chapter_repetition
}
"""全局节点名称"""
GLOBAL_POINT_NAME = {
    ChapterPoint.ROLE_ANALYSIS.value: "角色分析",
    ChapterPoint.PROCESS_CHOOSES.value: "章节流程控制",
    ChapterPoint.ORIGINAL_SCENE.value: "原文场景分析",
    ChapterPoint.ORIGINAL_FRAMEWORK.value: "原文改写",
    ChapterPoint.EXTRA_SCENE.value: "番外场景分析",
    ChapterPoint.EXTRA_FRAMEWORK.value: "番外撰写",
    ChapterPoint.REPETITION_ORGANIZE.value: "整理去重"
}

def polish(transmit: Transmit):
    """润色小说"""

    # 循环润色章节，按序号获取
    while True:
        # 获取下个章节内容
        chapter_list = query_next_wait_polish_chapter(transmit.project_id, transmit.chapter_sort)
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
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理完成")
                break

            # 状态判断
            if not transmit.isChapterPolishFail():
                # 执行数据
                start_time = time.perf_counter()
                # 当前节点
                this_point = GLOBAL_POINT_NAME.get(transmit.chapter_model.point)
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 开始处理{this_point}节点")
                GLOBAL_POLISH_FUNC.get(transmit.chapter_model.point)(transmit)
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理完成{this_point}节点，耗时：{time.perf_counter() - start_time:.6f}秒")
                transmit.reflushPolishPage(transmit.chapter_is_stop)
            else:
                transmit.runningLog(f"章节：{transmit.chapter_model.title} 处理失败")
                break

    # 更新项目ID
    edit_project_status(transmit.project_id, 3)
    # 更行公共状态
    APP_STATE[transmit.project_id] = 3
    # 更新列表
    transmit.runningLog("项目章节全部处理完毕")
    transmit.reflushPolishPage()


def get_before_novel(transmit):
    """
    获取前述剧情
    """
    # 获取前几章内容
    transmit.chapter_model.before_content = ""
    chapter_before_list = query_before_chapter(transmit.project_id, transmit.chapter_model.sort, transmit.polish_before_num)
    if chapter_before_list:
        # 附带章节数
        before_len = len(chapter_before_list)
        for chapter_before in chapter_before_list:
            # 章节数
            before_len -= 1
            # 转换
            transmit.temp_model = Chapter.sqliteToChapter(chapter_before)
            # 判断是否最后一个章节
            if before_len < 1 and ChapterType.EXTRA_GENERATE.value == transmit.chapter_model.type:
                if transmit.temp_model.new_content is None or len(transmit.temp_model.new_content) < 1:
                    ## 不存在原文信息
                    if transmit.temp_model.old_content is None or len(transmit.temp_model.old_content) < 1:
                        continue
                    else:
                        transmit.runningLog(f"番外章节：{transmit.chapter_model.title} 前述章节：{transmit.temp_model.title} 原文内容长度：{len(transmit.temp_model.old_content)}")
                        transmit.chapter_model.before_content += transmit.temp_model.old_content
                else:
                    transmit.runningLog(f"番外章节：{transmit.chapter_model.title} 前述章节：{transmit.temp_model.title} 改写内容长度：{len(transmit.temp_model.new_content)}")
                    transmit.chapter_model.before_content += transmit.temp_model.new_content
                continue

            # 不存在润色结果内容
            if transmit.temp_model.new_content is None or len(transmit.temp_model.new_content) < 1:
                ## 不存在原文信息
                if transmit.temp_model.old_content is None or len(transmit.temp_model.old_content) < 1:
                    continue
                ## 存在原文信息
                else:
                    ### 不存在原文简述
                    if transmit.temp_model.original_resume is None or len(transmit.temp_model.original_resume) < 1:
                        transmit.chapter_model.before_content += transmit.temp_model.old_content
                        continue
                    ### 存在原文简述
                    else:
                        transmit.chapter_model.before_content += transmit.temp_model.original_resume
                        continue
            # 存在润色结果内容
            else:
                ## 不存在润色简述
                if transmit.temp_model.polish_resume is None or len(transmit.temp_model.polish_resume) < 1:
                    transmit.chapter_model.before_content += transmit.temp_model.new_content
                    continue
                ## 存在润色简述
                else:
                    transmit.chapter_model.before_content += transmit.temp_model.polish_resume
                    continue

def get_after_novel(transmit):
    """
    获取后续剧情简述
    """
    transmit.chapter_model.after_content = ""
    chapter_after_list = query_after_chapter(transmit.project_id, transmit.chapter_model.sort, transmit.polish_after_num)
    if chapter_after_list:
        # 是否首条内容，番外章节 首个章节内容不使用简述剧情，否则世界观会出现错误
        first_chapter = ChapterType.EXTRA_GENERATE.value == transmit.chapter_model.type
        for chapter_after in chapter_after_list:
            # 转换
            transmit.temp_model = Chapter.sqliteToChapter(chapter_after)

            # 首条处理
            if first_chapter:
                # 不存在润色结果内容
                if transmit.temp_model.new_content is None or len(transmit.temp_model.new_content) < 1:
                    ## 不存在原文信息
                    if transmit.temp_model.old_content is None or len(transmit.temp_model.old_content) < 1:
                        continue
                    else:
                        transmit.runningLog(f"番外章节：{transmit.chapter_model.title} 后续章节：{transmit.temp_model.title} 原文内容长度：{len(transmit.temp_model.old_content)}")
                        transmit.chapter_model.after_content += transmit.temp_model.old_content
                else:
                    transmit.runningLog(f"番外章节：{transmit.chapter_model.title} 后续章节：{transmit.temp_model.title} 改写内容长度：{len(transmit.temp_model.new_content)}")
                    transmit.chapter_model.after_content += transmit.temp_model.new_content
                first_chapter = False
                continue

            # 不存在润色结果内容
            if transmit.temp_model.new_content is None or len(transmit.temp_model.new_content) < 1:
                ## 不存在原文信息
                if transmit.temp_model.old_content is None or len(transmit.temp_model.old_content) < 1:
                    continue
                ## 存在原文信息
                else:
                    ### 不存在原文简述
                    if transmit.temp_model.original_resume is None or len(transmit.temp_model.original_resume) < 1:
                        transmit.chapter_model.after_content += transmit.temp_model.old_content
                        continue
                    ### 存在原文简述
                    else:
                        transmit.chapter_model.after_content += transmit.temp_model.original_resume
                        continue
            # 存在润色结果内容
            else:
                ## 不存在润色简述
                if transmit.temp_model.polish_resume is None or len(transmit.temp_model.polish_resume) < 1:
                    transmit.chapter_model.after_content += transmit.temp_model.new_content
                    continue
                ## 存在润色简述
                else:
                    transmit.chapter_model.after_content += transmit.temp_model.polish_resume
                    continue