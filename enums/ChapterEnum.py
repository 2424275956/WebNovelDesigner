from enum import Enum


class ChapterType(Enum):
    """
    章节类型
    """
    # 原文剧情改写
    ORIGINAL_POLISH = 1
    # 番外剧情撰写
    EXTRA_GENERATE = 2

class ChapterStatus(Enum):
    """
    章节状态
    """
    # 待开始
    WAIT = 1
    # 进行中
    RUNNING = 2
    # 已完成
    SUCCESS = 3
    # 已失败
    FAIL = 4


class ChapterPoint(Enum):
    """
    章节节点
    """
    # 角色档案分析
    ROLE_ANALYSIS = 100
    # 章节流程控制
    PROCESS_CHOOSES = 200
    # 原文场景分析
    ORIGINAL_SCENE = 300
    # 原文剧情改写
    ORIGINAL_FRAMEWORK = 310
    # 番外场景分析
    EXTRA_SCENE = 400
    # 番外剧情撰写
    EXTRA_FRAMEWORK = 410
    # 重复内容整理
    REPETITION_ORGANIZE = 550
    # 章节内容润色
    POLISH_CONTENT = 600
    # 已完成
    SUCCESS = 700