from enum import Enum


class ModelInfoType(Enum):
    CUSTOM = 1
    OLLAMA = 2
    O_MLX = 3

    @classmethod
    def is_o_mlx(cls, model_type : int) -> bool:
        """是否oMLX模型"""
        return ModelInfoType.O_MLX.value == model_type