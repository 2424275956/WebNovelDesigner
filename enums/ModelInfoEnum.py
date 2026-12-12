from enum import Enum


class ModelInfoTypeEnum(Enum):
    CUSTOM = 1
    OLLAMA = 2
    O_MLX = 3

    @classmethod
    def is_o_mlx(cls, model_type : int) -> bool:
        """是否oMLX模型"""
        return ModelInfoTypeEnum.O_MLX.value == model_type

class ModelIsThinkingEnum(Enum):
    IS_THINKING = 1
    NO_THINKING = 2

class ModelIsEnableEnum(Enum):
    IS_ENABLE = 1
    NO_ENABLE = 2

class ModelThinkingEffortEnum(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    XHIGH = 4
    MAX = 5
