import json

from pydantic import BaseModel, Field


class Project(BaseModel):

    id: int = Field(description="项目ID")
    title: str = Field(description="项目名称")
    author: str = Field(description="项目作者")
    word_count: int = Field(description="字数（单位万）")
    status: int = Field(description="状态（1：未开始，2：进行中，3：已完成）")
    prompt_id: int = Field(description="提示词模版ID")
    role_model_id: int = Field(description="角色分析模型ID")
    process_model_id: int = Field(description="流程控制模型ID")
    scene_model_id: int = Field(description="场景规则模型ID")
    framework_model_id: int = Field(description="脉络改写模型ID")
    extra_scene_model_id: int = Field(description="番外扩写场景分析模型ID")
    extra_framework_model_id: int = Field(description="番外扩写脉络生成模型ID")
    polish_model_id: int = Field(description="结果润色模型ID")
    relation_model_id: int = Field(description="角色关系模型ID")
    polish_before_num: int = Field(description="附带前n章节")
    polish_after_num: int = Field(description="附带后n章节")
    extra_start_num: int = Field(description="番外插入开始章节")
    male_lead: str = Field(description="男主角团队")
    heroine: str = Field(description="女主角团队")



def sqliteToChapter(row) -> Project:
    """
    SQLite查询对象转Chapter对象
    """
    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return Project.model_validate_json(row_json)