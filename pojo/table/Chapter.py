import json
from typing import Optional

from pydantic import BaseModel, Field


class ChapterBO(BaseModel):
    id: int = Field(description="章节ID")
    project_id: int = Field(description="项目ID")
    title: str = Field(description="章节名称")
    before_content: Optional[str] = Field(default=None, description="前述剧情简述")
    after_content: Optional[str] = Field(default=None, description="后续剧情简述")
    old_len: Optional[int] = Field(default=None, description="原文内容长度")
    old_content: Optional[str] = Field(default=None, description="原文内容")
    relation_content: Optional[str] = Field(default=None, description="关系分析")
    process_content: Optional[str] = Field(default=None, description="章节流程控制")
    scene_content: Optional[str] = Field(default=None, description="场景分析")
    new_len: Optional[int] = Field(default=None, description="结果内容长度")
    new_content: Optional[str] = Field(default=None, description="结果内容")
    polish_len: Optional[int] = Field(default=None, description="章节内容润色长度")
    polish_content: Optional[str] = Field(default=None, description="章节内容润色内容")
    type: int = Field(description="章节类型")
    status: int = Field(description="章节状态")
    point: int = Field(description="章节节点")
    sort: int = Field(description="章节序号")


def sqliteToChapter(row) -> ChapterBO:
    """
    SQLite查询对象转Chapter对象
    """
    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ChapterBO.model_validate_json(row_json)
