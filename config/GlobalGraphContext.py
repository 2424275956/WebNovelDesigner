from dataclasses import dataclass
from typing import TypedDict, Annotated

from langgraph.graph import add_messages
from overgraph import OverGraph
from sentence_transformers import SentenceTransformer

# 本地向量模型
embedding_model = SentenceTransformer('embedding/IEITYuan:Yuan-embedding-2.0-zh')

class ConcurrentSafeState(TypedDict):
    messages: Annotated[list, add_messages]
    version: int          # OCC 读取时记录的版本号
    pending_writes: list  # OCC 暂存的本地草稿

@dataclass
class AppContext:
    overgraph: OverGraph
    embedding: SentenceTransformer

