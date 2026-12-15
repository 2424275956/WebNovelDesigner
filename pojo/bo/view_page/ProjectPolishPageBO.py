import json

from pydantic import BaseModel, ConfigDict, Field


class ProjectPolishPageBO(BaseModel):
    # 核心：允许任意类型
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 配置ID
    id: int|None = Field(default=None, description="改写配置ID")

    # 改写附带
    polish_before_num: int|None = Field(default=3, description="改写时附带多少前述章节内容")
    polish_after_num: int|None = Field(default=1, description="改写时附带多少后续章节内容")

    # 番外撰写
    extra_start_num: int|None = Field(default=10, description="多少章节后进行番外撰写")

    # 主角团队
    male_lead: str|None = Field(default="", description="男主角团队")
    heroine: str|None = Field(default="", description="女主角团队")

    # 尝试次数
    role_attempt_num: int|None = Field(default=3, description="角色档案分析尝试次数")
    process_attempt_num: int|None = Field(default=3, description="章节流程控制尝试次数")
    original_scene_attempt_num: int|None = Field(default=3, description="原文场景分析尝试次数")
    original_framework_attempt_num: int|None = Field(default=3, description="原文剧情改写尝试次数")
    extra_scene_attempt_num: int|None = Field(default=3, description="番外场景分析尝试次数")
    extra_framework_attempt_num: int|None = Field(default=3, description="番外剧情撰写尝试次数")
    repetition_attempt_num: int|None = Field(default=3, description="重复内容整理尝试次数")
    polish_attempt_num: int|None = Field(default=3, description="章节内容润色尝试次数")

    # 输出长度阈值
    original_framework_threshold_len: int|None = Field(default=3500, description="原文剧情改写输出阈值长度")
    extra_framework_threshold_len: int|None = Field(default=3500, description="番外剧情撰写输出阈值长度")
    repetition_threshold_len: int|None = Field(default=3500, description="重复内容整理输出阈值长度")
    polish_threshold_len: int|None = Field(default=3500, description="章节内容润色输出阈值长度")

    # 角色档案配置（可选角色范围）
    role_peer_is_enable: int|None = Field(default=2, description="是否启用同行角色")
    role_area_is_enable: int|None = Field(default=2, description="是否启用区域角色")




def sqliteToChapter(row) -> ProjectPolishPageBO:
    """
    SQLite查询对象转Chapter对象
    """
    if row is None:
        return ProjectPolishPageBO()

    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ProjectPolishPageBO.model_validate_json(row_json)