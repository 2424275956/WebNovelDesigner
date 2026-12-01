from enum import Enum


class ChapterContentClean(Enum):
    # 全文匹配
    FULL_MATCHING = 1
    # 正则匹配
    REGEX_MATCHING = 2
    # 内容分割
    SPLIT_MATCHING = 3