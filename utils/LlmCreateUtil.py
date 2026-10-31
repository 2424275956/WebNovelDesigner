from langchain_openai import ChatOpenAI

from config import GlobalHttpClient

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

def get_llm_model(model, project_id):
    return ChatOpenAI(
        model=model['model_id'],
        api_key=model['api_key'] if model['api_key'] else "Ollama",
        base_url=model['url'],
        temperature=model['temperature'],
        max_tokens=model['max_token'],
        top_p=model['top_p'],
        streaming=True,
        stop=STOP_LIST,
        http_client=GlobalHttpClient.get_or_create_http_client(project_id)
    )

def get_oMLX_llm_model(model : ChatOpenAI):
    return ChatOpenAI(
        model=model.model,
        api_key=model.openai_api_key,
        base_url=model.openai_api_base,
        temperature=model.temperature,
        max_tokens=model.max_tokens,
        top_p=model.top_p,
        streaming=True,
        stop=STOP_LIST,
        default_headers={
            "X-oMLX-Cache-Store": "off"
        },
        http_client=model.http_client
    )