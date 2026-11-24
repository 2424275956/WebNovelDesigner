import json

from pydantic import BaseModel, Field


class ProjectBO(BaseModel):
    id: int|None = Field(default=None, description="项目ID")
    title: str = Field(description="小说名称")
    author: str = Field(description="作者")
    prompt_id: int|None = Field(default=None, description="提示词模版ID")
    role_model_id: int|None = Field(default=None, description="角色分析模型ID")
    process_model_id: int|None = Field(default=None, description="章节流程控制模型ID")
    scene_model_id: int|None = Field(default=None, description="场景规则模型ID")
    framework_model_id: int|None = Field(default=None, description="脉络改写模型ID")
    extra_scene_model_id: int|None = Field(default=None, description="番外扩写场景分析模型ID")
    extra_framework_model_id: int|None = Field(default=None, description="番外扩写脉络生成模型ID")
    polish_model_id: int|None = Field(default=None, description="结果润色模型ID")
    relation_model_id: int|None = Field(default=None, description="角色关系模型ID")
    polish_before_num: int|None = Field(default=None, description="附带前n章节")
    polish_after_num: int|None = Field(default=None, description="附带后n章节")
    extra_start_num: int|None = Field(default=None, description="番外插入开始章节")
    male_lead: str|None = Field(default=None, description="男主角团队")
    heroine: str|None = Field(default=None, description="女主角团队")
    word_count: float|None = Field(default=None, description="字数（单位万）")
    status: int|None = Field(default=None, description="状态（1：未开始，2：进行中，3：已完成）")

def sqliteToChapter(row) -> ProjectBO:
    """
    SQLite查询对象转Chapter对象
    """
    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ProjectBO.model_validate_json(row_json)