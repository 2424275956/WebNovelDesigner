from enum import Enum


class ProjectPolishStatusEnum(Enum):
    # 等待开始改写
    WAIT = 1
    # 改写中
    RUNNING = 2
    # 改写完毕，待导出
    SUCCESS = 3