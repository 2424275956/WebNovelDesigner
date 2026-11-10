from typing import List

from pydantic import BaseModel, Field


class RoleResult(BaseModel):
    """角色分析"""

    user_name_list: List[str] = Field(default=[], description="角色名称与代称")