import json

from pydantic import BaseModel, Field


class ProjectConfig(BaseModel):

    prompt_id: int = Field(description="提示词模版ID")

    role_model_id: int = Field(description="角色分析模型ID")
    process_model_id: int = Field(description="流程控制模型ID")
    original_scene_model_id: int = Field(description="原文场景模型ID")
    original_framework_model_id: int = Field(description="原文改写模型ID")
    extra_scene_model_id: int = Field(description="番外场景模型ID")
    extra_framework_model_id: int = Field(description="番外撰写模型ID")
    polish_model_id: int = Field(description="结果润色模型ID")
    relation_model_id: int = Field(description="关系分析模型ID")
    repetition_model_id: int = Field(description="去重整理模型ID")
    resume_model_id: int = Field(description="内容简述模型ID")

    slide_before_num: int = Field(description="改写时附带前面多少章节内容")
    slide_after_num: int = Field(description="改写时福袋后续多少章节内容")

    extra_start_num: int = Field(description="番外插入从多少章节开始")

    male_lead: str = Field(description="男主角")
    heroine: str = Field(description="女主角")



def sqliteToChapter(row) -> ProjectConfig:
    """
    SQLite查询对象转Chapter对象
    """
    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ProjectConfig.model_validate_json(row_json)