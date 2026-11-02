
"""全局项目状态"""
APP_STATE = {}

"""全局线程信息"""
APP_FUTURE = {}

"""全局线程停止"""
APP_STOP_EVENT = {}

"""全局流式输出"""
APP_STREAM_OUT = {}

"""全局流式最新内容"""
APP_STREAM_CHUNK = {}

"""全局项目章节ID"""
APP_PROJECT_CHAPTER_ID = {}

"""全局项目章节ID key-项目ID value-章节ID数组"""
APP_PROJECT_CHAPTER_MAP: dict[int, list[int]] = {}

"""全局冻结章节索引 key-项目ID value-[章节ID]"""
APP_PROJECT_STOP_CHAPTER_MAP = {}