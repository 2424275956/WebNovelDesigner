from pydantic import BaseModel, Field


class PromptPageBO(BaseModel):
    """提示词页面BO"""

    # 字段定义
    is_data_none: bool = Field(default=True, description="数据是否为空")