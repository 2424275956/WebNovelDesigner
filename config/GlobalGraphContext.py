import atexit
import gc
import os
import sys
import threading
from dataclasses import dataclass
from typing import TypedDict, Annotated

import torch
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage, RemoveMessage
from langgraph.graph import add_messages
from langgraph.prebuilt import ToolRuntime
from langgraph.types import Command
from overgraph import OverGraph
from sentence_transformers import SentenceTransformer


def get_embedding_model_path():
    """获取向量模型"""

    # 判断是否是打包后的环境
    if getattr(sys, 'frozen', False):
        # .app 运行时，_MEIPASS 指向 Contents/Resources
        base_path = sys._MEIPASS
    else:
        # 本地开发环境，指向当前脚本所在目录
        base_path = os.path.dirname(os.path.abspath(os.path.join(os.path.dirname(__file__))))

    # 拼接模型路径
    model_path = os.path.join(base_path, "embedding", "Yuan-embedding-2.0-zh")
    return model_path

# 本地向量模型
embedding_model = None
_embedding_lock = threading.Lock()
def get_embedding_model():
    global embedding_model
    if embedding_model is None:
        with _embedding_lock:
            if embedding_model is None:
                embedding_model = SentenceTransformer(get_embedding_model_path())
    return embedding_model


def cleanup_model():
    """
    清理全局模型，释放内存和显存。
    """
    global embedding_model
    print("正在清理模型资源...")
    
    # 1. 删除全局引用
    # 注意：这里需要使用 `global` 关键字，或者将模型放在一个可变的容器（如列表）中
    del embedding_model
    
    # 2. 强制进行垃圾回收
    gc.collect()
    
    # 3. 清空PyTorch的CUDA缓存（如果使用GPU）
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        # 可选：重置峰值内存统计
        # torch.cuda.reset_peak_memory_stats()
    
    print("模型资源清理完毕。")

# 在程序启动时，注册清理函数
atexit.register(cleanup_model)


class ConcurrentSafeState(TypedDict):
    messages: Annotated[list, add_messages]
    version: int          # OCC 读取时记录的版本号
    pending_writes: list  # OCC 暂存的本地草稿

@dataclass
class AppContext:
    overgraph: OverGraph
    embedding: SentenceTransformer
    chapter_id: int

# ---------- OCC 中间件 ----------
class OCCMiddleware(AgentMiddleware):
    def before_model(self, state: ConcurrentSafeState, runtime: ToolRuntime[AppContext]) -> Command | None:
        # 防止无休止重试撑爆 Token

        latest_version = get_node_last_version(runtime.context.overgraph)
        state_version = state.get("version", 0)

        # 版本不一致 = 其他线程已提交
        if latest_version != state_version:
            # 1. 找出要保留的最后一条用户输入
            last_human = [m for m in state["messages"] if isinstance(m, HumanMessage)][-1]

            # 2. 生成所有现存消息的删除指令
            remove_msgs = [RemoveMessage(id=m.id) for m in state["messages"] if getattr(m, "id", None)]


            return Command(
                            goto="_start_",
                            update={
                                "version": latest_version,
                                "pending_writes": [],
                                "messages": remove_msgs + [last_human],
                            },
                        )
        return None

    def after_model(self, state: ConcurrentSafeState, runtime: ToolRuntime[AppContext]) -> Command | dict | None:
        if not state.get("pending_writes"):
            return None

        latest_version = get_node_last_version(runtime.context.overgraph)
        state_version = state.get("version", 0)

        # CAS 校验
        if latest_version == state_version:
            # 🟢 关键修正：数据库写入的版本号必须是 state_version + 1
            new_version = state_version + 1
            runtime.context.overgraph.upsert_node(
                "role_model", "role_archives",
                props={"version": new_version}
                # 此处还应把 pending_writes 里的真实业务数据一并 upsert 进去
            )

            # 提交成功：返回 +1 后的版本号，清空草稿
            return {
                "version": new_version,
                "pending_writes": [],
            }
        else:
            # 1. 找出要保留的最后一条用户输入
            last_human = [m for m in state["messages"] if isinstance(m, HumanMessage)][-1]

            # 2. 生成所有现存消息的删除指令
            remove_msgs = [RemoveMessage(id=m.id) for m in state["messages"] if getattr(m, "id", None)]

            return Command(
                goto="model",
                update={
                    "version": latest_version,
                    "pending_writes": [],
                    "messages": remove_msgs + [last_human],
                },
            )

def get_node_last_version(db):
    node_record = db.get_node_by_key("role_model", "role_archives")
    latest_version = 0
    if node_record:
        latest_version = node_record.props.get("version", 0)
    return latest_version