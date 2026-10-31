from pydantic import BaseModel, Field


class LlmStreamResult(BaseModel):
    context : str = Field(default="", description="流式输出结果")
    repetition_num : int = Field(default=0, description="输出内容重复次数")
    is_check_repetition : bool = Field(default=False, description="是否需要进行内容重复处理")

    @classmethod
    def is_repetition(cls, repetition_threshold):
        """是否需要进行内容重复整理"""
        cls.is_check_repetition = cls.repetition_num > repetition_threshold
