from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QFrame, QListWidget, QPlainTextEdit, QComboBox, QPushButton
from pydantic import BaseModel, Field, ConfigDict

from pojo.table.Chapter import ChapterBO
from pojo.table.Project import ProjectBO
from utils.StatusDot import StatusDot


class ProjectPageBO(BaseModel):
    # 核心：允许任意类型
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 顶层布局
    header_layout: QHBoxLayout|None = Field(default=None, description="头部布局")
    center_layout: QHBoxLayout|None = Field(default=None, description="中间布局")

    # 分割线
    frame: QFrame|None = Field(default=None, description="分割线")
    frame1: QFrame|None = Field(default=None, description="分割线")
    frame3: QFrame|None = Field(default=None, description="分割线")
    frame4: QFrame|None = Field(default=None, description="分割线")
    frame6: QFrame|None = Field(default=None, description="分割线")

    # 字段定义
    is_data_none: bool = Field(default=True, description="数据是否为空")

    # 页面对象
    chapter: ChapterBO|None = Field(default=None, description="当前章节信息")
    project: ProjectBO|None = Field(default=None, description="当前项目信息")

    # 状态渲染
    project_name: QLabel|None = Field(default=None, description="项目名称")
    project_status_color: StatusDot|None = Field(default=None, description="状态颜色对象")
    project_status_title: QLabel|None = Field(default=None, description="状态标题对象")

    # 章节列表
    chapter_title: QLabel|None = Field(default=None, description="章节导航文案")
    chapter_list: QListWidget|None = Field(default=None, description="章节列表")

    # 章节统计
    all_chapter_count: QLabel|None = Field(default=None, description="全部章节数")
    success_chapter_count: QLabel|None = Field(default=None, description="完成章节数")
    fail_chapter_count: QLabel|None = Field(default=None, description="失败章节数")
    wait_chapter_count: QLabel|None = Field(default=None, description="待完成章节数")
    expansion_chapter_count: QLabel|None = Field(default=None, description="新增章节数")

    # 按钮对象
    start_stop_btn: QPushButton|None = Field(default=None, description="开始/停止/导出按钮")
    log_clear_btn: QPushButton|None = Field(default=None, description="清空日志按钮")
    project_model_btn: QPushButton|None = Field(default=None, description="模型配置按钮")
    project_polish_btn: QPushButton | None = Field(default=None, description="提示词预览按钮")
    project_out_btn: QPushButton | None = Field(default=None, description="配置按钮")

    # 文本框
    text_title: QLabel|None = Field(default=None, description="文本区域")
    text_combo_box: QComboBox|None = Field(default=None, description="文本选择框")
    text_context: QPlainTextEdit|None = Field(default=None, description="内容文本框")

    # Stream流
    stream_title: QLabel|None = Field(default=None, description="Stream标题")
    stream_context: QPlainTextEdit|None = Field(default=None, description="流式文本框")

    # 日志
    log_context: QPlainTextEdit|None = Field(default=None, description="日志文本框")
    log_title: QLabel|None = Field(default=None, description="输出日志标题")
    log_pos: int = Field(default=0, description="日志内容指针")
    log_auto_scroll: bool = Field(default=True, description="是否自动滚动")
    log_timer: QTimer|None = Field(default=None, description="定时轮训对象")

    # 提示词
    prompt_title: QLabel|None = Field(default=None, description="项目提示词模版标题")
    prompt_combo_box: QComboBox|None = Field(default=None, description="提示词选择框")