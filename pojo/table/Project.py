import json

from pydantic import BaseModel, Field


class ProjectBO(BaseModel):
    id: int|None = Field(default=None, description="项目ID")
    title: str = Field(description="小说名称")
    author: str = Field(description="作者")
    prompt_id: int|None = Field(default=None, description="提示词模版ID")
    word_count: float|None = Field(default=None, description="字数（单位万）")
    status: int|None = Field(default=None, description="状态（1：未开始，2：进行中，3：已完成）")

def sqliteToChapter(row) -> ProjectBO:
    """
    SQLite查询对象转Chapter对象
    """
    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ProjectBO.model_validate_json(row_json)