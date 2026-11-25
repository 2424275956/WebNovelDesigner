from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, ConfigDict

from config.GlobalMap import APP_STOP_EVENT
from pojo.table.Chapter import ChapterBO, ChapterStatus
from utils.PolishBridge import PolishBridge


class Transmit(BaseModel):
    # 允许任意类型，跳过对 PolishBridge 的 schema 生成和字段验证
    model_config = ConfigDict(arbitrary_types_allowed=True)

    """----------------项目信息---Start-------------"""
    project_id : int = Field(default=None, description="项目ID")
    chapter_sort: int = Field(default=0, description="当前章节序号")
    chapter_is_stop: bool = Field(default=False, description="章节是否冻结状态")
    """----------------项目信息---End-------------"""



    """----------------流式输出配置---Start-------------"""
    # 重复窗口配置
    repetition_windows_size : int = Field(default=150, description="重复内容窗口大小（向前多少行内容进行校验）")
    repetition_windows_threshold : float = Field(default=0.95, description="重复内容窗口相似度（与每行内容的相似度判断）")
    repetition_max : int = Field(default=33, description="流式输出当前轮次最大重复次数")
    # 重复处理配置
    repetition_check_num : int = Field(default=5, description="流式输出重复内容整理判断")
    # 拟声词判断比例
    onomatopoeia_threshold: float = Field(default=0.90, description="拟声词比例判断（超过阈值后判断为正常对话）")
    # 尝试次数配置
    max_retries : int = Field(default=3, description="流式输出最大尝试次数")
    # 伦理拒绝配置
    max_refusal : int = Field(default=5, description="流式输出最大伦理拒绝次数")
    head_refusal_size : int = Field(default=200, description="流式输出头部内容伦理检测长度")
    # 逻辑黑洞检测配置
    ## 检测一
    black_hole_check1_len_size : int = Field(default=200, description="流式输出逻辑黑洞‘检测一’行内容长度")
    black_hole_check1_check_size : int = Field(default=50, description="流式输出逻辑黑洞‘检测一’尾部检测内容长度")
    ## 检测二
    black_hole_check2_len_size : int = Field(default=400, description="流式输出逻辑黑洞‘检测二’行内容长度")
    black_hole_check2_check_size : int = Field(default=200, description="流式输出逻辑黑洞‘检测二’尾部检测内容长度")
    # 流式输出最长内容
    max_stream_out_len : int = Field(default=30000, description="流式输出最长输出长度配置")
    """----------------流式输出配置---End-------------"""



    """----------------提示词工程---Start-------------"""
    # 角色分析
    role_system : str = Field(default=None, description="角色分析系统提示词")
    role_user : str = Field(default=None, description="角色分析用户提示词")
    # 角色关系
    relation_system : str = Field(default=None, description="角色关系系统提示词")
    relation_user : str = Field(default=None, description="角色关系用户提示词")
    # 章节流程控制
    process_system : str = Field(default=None, description="章节流程控制系统提示词")
    process_user : str = Field(default=None, description="章节流程控制用户提示词")
    # 原文改写-场景分析
    original_scene_system : str = Field(default=None, description="原文场景分析系统提示词")
    original_scene_user : str = Field(default=None, description="原文场景分析用户提示词")
    original_scene_identity : dict[str, str] = Field(default=None, description="原文场景分析识别数组")
    original_scene_polish : dict[str, str] = Field(default=None, description="原文场景分析规则数组")
    # 原文改写-剧情改写
    original_framework_system : str = Field(default=None, description="原文脉络改写系统提示词")
    original_framework_user : str = Field(default=None, description="原文脉络改写用户提示词")
    # 番外撰写-场景分析
    extra_scene_system : str = Field(default=None, description="番外场景分析系统提示词")
    extra_scene_user : str = Field(default=None, description="番外场景分析用户提示词")
    extra_scene_identify : dict[str, str] = Field(default=None, description="番外场景分析识别规则")
    extra_scene_polish : dict[str, str] = Field(default=None, description="番外场景分析改写规则")
    # 番外撰写-剧情生成
    extra_framework_system : str = Field(default=None, description="番外脉络生成系统提示词")
    extra_framework_user : str = Field(default=None, description="番外脉络生成用户提示词")
    # 结果润色
    polish_system : str = Field(default=None, description="结果润色系统提示词")
    polish_user : str = Field(default=None, description="结果润色用户提示词")
    """----------------提示词工程---End-------------"""



    """----------------滑动窗口---Start-------------"""
    polish_before_num : int = Field(default=None, description="附带前n章片段")
    polish_after_num : int = Field(default=None, description="附带后n章片段")
    """----------------滑动窗口---End-------------"""



    """----------------番外章节配置---Start-------------"""
    extra_start_num : int = Field(default=None, description="番外插入开始章节")
    """----------------番外章节配置---End-------------"""



    """----------------主角团队---Start-------------"""
    male_lead : str = Field(default=None, description="男主角团队")
    heroine : str = Field(default=None, description="女主角团队")
    """----------------主角团队---End-------------"""



    """----------------AI模型实例---Start-------------"""
    role_llm : ChatOpenAI = Field(default=None, description="角色分析llm")
    relation_llm : ChatOpenAI = Field(default=None, description="角色关系llm")
    process_llm : ChatOpenAI = Field(default=None, description="章节流程控制llm")
    original_scene_llm : ChatOpenAI = Field(default=None, description="原文场景分析llm")
    original_framework_llm : ChatOpenAI = Field(default=None, description="原文脉络改写llm")
    extra_scene_llm : ChatOpenAI = Field(default=None, description="番外场景分析llm")
    extra_framework_llm : ChatOpenAI = Field(default=None, description="番外脉络生成llm")
    polish_llm : ChatOpenAI = Field(default=None, description="结果润色llm")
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

    # 刷新润色项目页面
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
