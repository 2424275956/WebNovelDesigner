from enum import Enum


class PromptType(Enum):
    PROCESS = 10
    ORIGINAL_SCENE = 20
    ORIGINAL_FRAMEWORK = 25
    EXTRA_SCENE = 30
    EXTRA_FRAMEWORK = 35
    REPETITION = 40
    POLISH = 50

class PromptPoint(Enum):
    SYSTEM = 1
    USER = 2
    SCENE = 3