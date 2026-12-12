from pydantic import BaseModel, Field, ConfigDict

class PromptSceneBO(BaseModel):
    # 核心：允许任意类型
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 规则
    scene_name: str = Field(default="", description="场景名称")
    scene_identify: str = Field(default="", description="场景匹配规则")
    scene_rule: str = Field(default="", description="场景改写规则")


class PromptPageBO(BaseModel):
    """提示词页面BO"""

    # 核心：允许任意类型
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 字段定义
    is_data_none: bool = Field(default=True, description="数据是否为空")
    this_point_btn: int = Field(default=10, description="当前选择的提示词按钮")

    # 提示词名称
    name: str = Field(default="", description="提示词模版名称")

    # 章节流程控制
    process_system: str = Field(default="", description="章节流程控制系统提示词")
    process_user: str = Field(default="", description="章节流程控制用户提示词")

    # 原文场景分析
    original_scene_system: str = Field(default="", description="原文场景分析系统提示词")
    original_scene_user: str = Field(default="", description="原文场景分析用户提示词")
    original_scene_list: list[PromptSceneBO] = Field(default=[], description="原文场景分析规则列表")

    # 原文剧情改写
    original_framework_system: str = Field(default="", description="原文剧情改写系统提示词")
    original_framework_user: str = Field(default="", description="原文剧情改写用户提示词")

    # 番外场景分析
    extra_scene_system: str = Field(default="", description="番外场景分析系统提示词")
    extra_scene_user: str = Field(default="", description="番外场景分析用户提示词")
    extra_scene_list: list[PromptSceneBO] = Field(default=[], description="番外场景分析规则列表")

    # 番外剧情撰写
    extra_framework_system: str = Field(default="", description="番外剧情撰写系统提示词")
    extra_framework_user: str = Field(default="", description="番外剧情撰写用户提示词")

    # 重复内容整理
    repetition_system: str = Field(default="", description="重复内容整理系统提示词")
    repetition_user: str = Field(default="", description="重复内容整理用户提示词")

    # 章节内容润色
    polish_system: str = Field(default="", description="章节内容润色系统提示词")
    polish_user: str = Field(default="", description="章节内容润色用户提示词")