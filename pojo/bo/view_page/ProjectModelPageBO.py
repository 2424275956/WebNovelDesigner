import json

from pydantic import BaseModel, ConfigDict, Field


class ProjectModelPageBO(BaseModel):
    """项目模型页面BO"""

    # 核心：允许任意类型
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 模型配置ID
    id: int|None = Field(default=None, description="项目模型配置ID")

    ## 角色档案分析
    role_model_id: int|None = Field(default=None, description="角色档案分析模型ID")
    role_is_thinking: int|None = Field(default=1, description="角色档案分析是否开启思考（1-是，2-否）")
    role_thinking_effort: int|None = Field(default=1, description="角色档案分析思考强度")
    role_thinking_budget: int|None = Field(default=None, description="角色档案分析思考预算")
    ## 章节流程控制
    process_model_id: int|None = Field(default=None, description="章节流程控制模型ID")
    process_is_thinking: int|None = Field(default=1, description="章节流程控制是否开启思考（1-是，2-否）")
    process_thinking_effort: int|None = Field(default=1, description="章节流程控制思考强度")
    process_thinking_budget: int|None = Field(default=None, description="章节流程控制思考预算")
    ## 原文场景分析
    original_scene_model_id: int|None = Field(default=None, description="原文场景分析模型ID")
    original_scene_is_thinking: int|None = Field(default=1, description="原文场景分析是否开启思考（1-是，2-否）")
    original_scene_thinking_effort: int|None = Field(default=1, description="原文场景分析思考强度")
    original_scene_thinking_budget: int|None = Field(default=None, description="原文场景分析思考预算")
    ## 原文剧情改写
    original_framework_model_id: int|None = Field(default=None, description="原文剧情改写模型ID")
    original_framework_is_thinking: int|None = Field(default=1, description="原文剧情改写是否开启思考（1-是，2-否）")
    original_framework_thinking_effort: int|None = Field(default=1, description="原文剧情改写思考强度")
    original_framework_thinking_budget: int|None = Field(default=None, description="原文剧情改写思考预算")
    ## 番外场景分析
    extra_scene_model_id: int|None = Field(default=None, description="番外场景分析模型ID")
    extra_scene_is_thinking: int|None = Field(default=1, description="番外场景分析是否开启思考（1-是，2-否）")
    extra_scene_thinking_effort: int|None = Field(default=1, description="番外场景分析思考强度")
    extra_scene_thinking_budget: int|None = Field(default=None, description="番外场景分析思考预算")
    ## 番外剧情撰写
    extra_framework_model_id: int|None = Field(default=None, description="番外剧情撰写模型ID")
    extra_framework_is_thinking: int|None = Field(default=1, description="番外剧情撰写是否开启思考（1-是，2-否）")
    extra_framework_thinking_effort: int|None = Field(default=1, description="番外剧情撰写思考强度")
    extra_framework_thinking_budget: int|None = Field(default=None, description="番外剧情撰写思考预算")
    ## 重复内容整理
    repetition_model_id: int|None = Field(default=None, description="重复内容整理模型ID")
    repetition_is_thinking: int|None = Field(default=1, description="重复内容整理是否开启思考（1-是，2-否）")
    repetition_thinking_effort: int|None = Field(default=1, description="重复内容整理思考强度")
    repetition_thinking_budget: int|None = Field(default=None, description="重复内容整理思考预算")
    # 章节内容润色
    polish_model_id: int|None = Field(default=None, description="章节内容润色模型ID")
    polish_is_thinking: int|None = Field(default=1, description="章节内容润色是否开启思考（1-是，2-否）")
    polish_thinking_effort: int|None = Field(default=1, description="章节内容润色思考强度")
    polish_thinking_budget: int|None = Field(default=None, description="章节内容润色思考预算")
    polish_is_enable: int|None = Field(default=2, description="章节内容润色是否开启润色")

def sqliteToChapter(row) -> ProjectModelPageBO:
    """
    SQLite查询对象转Chapter对象
    """
    if row is None:
        return ProjectModelPageBO()

    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ProjectModelPageBO.model_validate_json(row_json)