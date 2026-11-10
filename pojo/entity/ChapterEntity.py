import json
from typing import Optional

from pydantic import BaseModel, Field


class ChapterBO(BaseModel):
    id: int = Field(description="章节ID")
    project_id: int = Field(description="项目ID")
    title: str = Field(description="章节名称")
    before_content: Optional[str] = Field(default=None, description="前述剧情简述")
    after_content: Optional[str] = Field(default=None, description="后续剧情简述")
    original_resume: Optional[str] = Field(default=None, description="原文剧情简述")
    polish_resume: Optional[str] = Field(default=None, description="润色内容简述")
    old_len: Optional[int] = Field(default=None, description="原文内容长度")
    old_content: Optional[str] = Field(default=None, description="原文内容")
    role_content: Optional[str] = Field(default=None, description="角色分析")
    relation_content: Optional[str] = Field(default=None, description="关系分析")
    process_content: Optional[str] = Field(default=None, description="流程控制")
    scene_content: Optional[str] = Field(default=None, description="场景分析")
    framework_content: Optional[str] = Field(default=None, description="脉络内容")
    new_len: Optional[int] = Field(default=None, description="润色内容长度")
    new_content: Optional[str] = Field(default=None, description="润色内容")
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
