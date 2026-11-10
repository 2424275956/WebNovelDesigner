from enum import Enum


class ChapterPoint(Enum):
    """章节节点"""

    # 分析角色模型
    ROLE_ANALYSIS = 100
    # 流程控制判断
    PROCESS_CHOOSES = 200
    # 原文改写-匹配场景规则
    ORIGINAL_SCENE = 300
    # 原文改写-脉络发展改写
    ORIGINAL_FRAMEWORK = 310
    # 番外生成-匹配场景规则
    EXTRA_SCENE = 400
    # 番外生成-脉络发展生成
    EXTRA_FRAMEWORK = 410
    # 润色输出内容
    POLISH_CONTENT = 500
    # 去重整理
    REPETITION_ORGANIZE = 550
    # 分析角色关系
    RELATION_ANALYSIS = 600
    # 已完成
    SUCCESS = 700

class ChapterStatus(Enum):
    """章节状态"""

    # 待开始
    WAIT = 1
    # 进行中
    RUNNING = 2
    # 已完成
    SUCCESS = 3
    # 已失败
    FAIL = 4


class ChapterType(Enum):
    """
    章节类型
    """
    # 原文改写
    ORIGINAL_POLISH = 1
    # 番外生成
    EXTRA_GENERATE = 2