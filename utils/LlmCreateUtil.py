from langchain_openai import ChatOpenAI

from config import GlobalHttpClient
from enums.ModelInfoEnum import ModelThinkingEffortEnum, ModelIsThinkingEnum

# 终止符
STOP_LIST = [
    # 格式终止符
    "\n\n\n\n\n\n",                    # 三个换行
    # 防止过度标点
    "！！！！！！",          # 三个感叹号
    "!!!!!!",
    "？？？？？？",          # 三个问号
    "??????",
    "，，，，，，",
    ",,,,,,",
    "。。。。。。"
]

def get_llm_model(model, project_id, thinking_effort, is_thinking, thinking_budget):
    return ChatOpenAI(
        model=model['model_id'],
        api_key=model['api_key'] if model['api_key'] else "Ollama",
        base_url=model['url'],
        temperature=model['temperature'],
        max_tokens=model['max_token'],
        top_p=model['top_p'],
        streaming=True,
        stop=STOP_LIST,
        http_client=GlobalHttpClient.get_or_create_http_client(project_id),
        reasoning_effort=get_llm_effort(thinking_effort),
        extra_body={
            "enable_thinking": ModelIsThinkingEnum.IS_THINKING.value == is_thinking,
            "thinking_budget": thinking_budget,
        }
    )

def get_llm_effort(thinking_effort):
    # 思考强度等级
    effort = "low"
    if ModelThinkingEffortEnum.LOW.value == thinking_effort:
        effort = "low"
    elif ModelThinkingEffortEnum.MEDIUM.value == thinking_effort:
        effort = "medium"
    elif ModelThinkingEffortEnum.HIGH.value == thinking_effort:
        effort = "high"
    elif ModelThinkingEffortEnum.XHIGH.value == thinking_effort:
        effort = "xhigh"
    elif ModelThinkingEffortEnum.MAX.value == thinking_effort:
        effort = "max"
    return effort

def get_oMLX_llm_model(model : ChatOpenAI, project_id, thinking_effort, is_thinking, thinking_budget):
    return ChatOpenAI(
        model=model['model_id'],
        api_key=model['api_key'] if model['api_key'] else "Ollama",
        base_url=model['url'],
        temperature=model['temperature'],
        max_tokens=model['max_token'],
        top_p=model['top_p'],
        streaming=True,
        stop=STOP_LIST,
        http_client=GlobalHttpClient.get_or_create_http_client(project_id),
        reasoning_effort=get_llm_effort(thinking_effort),
        extra_body={
            "enable_thinking": ModelIsThinkingEnum.IS_THINKING.value == is_thinking,
            "thinking_budget": thinking_budget,
        },
        default_headers={
            "X-oMLX-Cache-Store": "off"
        }
    )