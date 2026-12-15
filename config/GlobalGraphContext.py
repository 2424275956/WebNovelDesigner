import atexit
import gc
import os
import sys
import threading
from dataclasses import dataclass

import torch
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


@dataclass
class AppContext:
    overgraph: OverGraph
    embedding: SentenceTransformer
    chapter_id: int
    peer_is_enable: int
    area_is_enable: int
