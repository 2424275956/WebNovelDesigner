from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, ConfigDict

from config.GlobalMap import APP_STOP_EVENT
from enums.ChapterEnum import ChapterStatus
from pojo.bo.view_page.ProjectModelPageBO import ProjectModelPageBO
from pojo.bo.view_page.ProjectOutPageBO import ProjectOutPageBO
from pojo.bo.view_page.ProjectPolishPageBO import ProjectPolishPageBO
from pojo.table.Chapter import ChapterBO
from utils.PolishBridge import PolishBridge


class Transmit(BaseModel):
    # 允许任意类型，跳过对 PolishBridge 的 schema 生成和字段验证
    model_config = ConfigDict(arbitrary_types_allowed=True)

    """----------------项目信息---Start-------------"""
    project_id : int = Field(default=None, description="项目ID")
    chapter_sort: int = Field(default=0, description="当前章节序号")
    chapter_is_stop: bool = Field(default=False, description="章节是否冻结状态")
    """----------------项目信息---End-------------"""



    """----------------提示词工程---Start-------------"""
    # 章节流程控制
    process_system : str = Field(default=None, description="章节流程控制系统提示词")
    process_user : str = Field(default=None, description="章节流程控制用户提示词")
    # 原文场景分析
    original_scene_system : str = Field(default=None, description="原文场景分析系统提示词")
    original_scene_user : str = Field(default=None, description="原文场景分析用户提示词")
    original_scene_identity : dict[str, str] = Field(default=None, description="原文场景分析识别数组")
    original_scene_polish : dict[str, str] = Field(default=None, description="原文场景分析规则数组")
    # 原文剧情改写
    original_framework_system : str = Field(default=None, description="原文剧情改写系统提示词")
    original_framework_user : str = Field(default=None, description="原文剧情改写用户提示词")
    # 番外场景分析
    extra_scene_system : str = Field(default=None, description="番外场景分析系统提示词")
    extra_scene_user : str = Field(default=None, description="番外场景分析用户提示词")
    extra_scene_identify : dict[str, str] = Field(default=None, description="番外场景分析识别规则")
    extra_scene_polish : dict[str, str] = Field(default=None, description="番外场景分析改写规则")
    # 番外剧情撰写
    extra_framework_system : str = Field(default=None, description="番外剧情撰写系统提示词")
    extra_framework_user : str = Field(default=None, description="番外剧情撰写用户提示词")
    # 重复内容整理
    repetition_system : str = Field(default=None, description="重复内容整理系统提示词")
    repetition_user : str = Field(default=None, description="重复内容整理用户提示词")
    # 章节内容润色
    polish_system : str = Field(default=None, description="章节内容润色系统提示词")
    polish_user : str = Field(default=None, description="章节内容润色用户提示词")
    """----------------提示词工程---End-------------"""



    """----------------项目配置---Start-------------"""
    model_conf: ProjectModelPageBO = Field(default=None, description="项目模型配置")
    polish_conf: ProjectPolishPageBO = Field(default=None, description="项目改写配置")
    out_conf: ProjectOutPageBO = Field(default=None, description="项目输出配置")
    """----------------项目配置---End-------------"""



    """----------------AI模型实例---Start-------------"""
    role_llm : ChatOpenAI = Field(default=None, description="角色档案分析llm")
    process_llm : ChatOpenAI = Field(default=None, description="章节流程控制llm")
    original_scene_llm : ChatOpenAI = Field(default=None, description="原文场景分析llm")
    original_framework_llm : ChatOpenAI = Field(default=None, description="原文剧情改写llm")
    extra_scene_llm : ChatOpenAI = Field(default=None, description="番外场景分析llm")
    extra_framework_llm : ChatOpenAI = Field(default=None, description="番外剧情撰写llm")
    repetition_llm : ChatOpenAI = Field(default=None, description="重复内容整理llm")
    polish_llm : ChatOpenAI = Field(default=None, description="章节内容润色llm")
    """----------------AI模型实例---End-------------"""



    """----------------信号量通知---Start-------------"""
    project_bridge : PolishBridge = Field(default=None, description="项目线程信号传输对象")
    """----------------信号量通知---End----------------"""



    """----------------章节数据对象---Start-------------"""
    chapter_model : ChapterBO = Field(default=None, description="当前章节内容")
    temp_model : ChapterBO = Field(default=None, description="临时章节内容（简述使用）")
    """----------------章节数据对象---End----------------"""

    # 封装函数方法
    def runningLog(self, log):
        self.project_bridge.running_log.emit(self.project_id, log)

    # 刷新项目页面
    def reflushPolishPage(self, is_stop = False):
        self.project_bridge.progress.emit(self.project_id, self.chapter_model.id, is_stop)
        self.chapter_is_stop = False

    # 定义当前章节处理失败
    def chapterParseFail(self):
        self.chapter_model.status = ChapterStatus.FAIL.value

    # 当前章节是否处理失败
    def isChapterPolishFail(self):
        return self.chapter_model.status == ChapterStatus.FAIL.value

    # 是否结束当前线程
    def isStopThread(self):
        stop_event = APP_STOP_EVENT.get(self.project_id)
        if stop_event and stop_event.is_set():
            return True
        return False
