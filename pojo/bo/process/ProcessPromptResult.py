from typing import List

from pydantic import BaseModel, Field


class RoleOptionalResult(BaseModel):
    role_name: str = Field(description="角色的标准名称")
    reason: str = Field(description="适合的理由，包括角色状态、关系潜力、情感协调性")

class ProcessPromptResult(BaseModel):
    extra: bool = Field(description="是否可以插入番外(True/False)")
    insert_type : str | None = Field(default=None, description="过渡衔接型|同期并行型|独立番外型")
    insert_reason : str | None = Field(default=None, description="选择该插入类型的详细理由")
    time_relation : str | None = Field(default=None, description="时间关系描述（如'同时'、'前2小时'、'无关'）")
    reason : str | None = Field(default=None, description="无法插入番外的详细理由")
    recommended_roles : List[RoleOptionalResult] | None = Field(default=[], description="可以选择的角色")