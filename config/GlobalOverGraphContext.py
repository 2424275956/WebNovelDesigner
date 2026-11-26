import atexit
import gc
import threading

from over_graph.OverGraphDB import OverGraphManager

over_graph_context = {}
_context_lock = threading.RLock()

def get_project_over_graph(project_id):
    """获取项目的全局向量数据库"""
    with _context_lock:
        over_graph_db = over_graph_context.get(project_id)

    if over_graph_db is not None:
        return over_graph_db

    # 没有配置
    over_graph_db = OverGraphManager().get_over_graph_db(project_id)
    over_graph_context[project_id] = over_graph_db
    return over_graph_db

def cleanup_over_graph():

    print("正在清理OverGraph资源...")
    with _context_lock:
        items = list(over_graph_context.items())
        over_graph_context.clear()

    for project_id, db in items:
        try:
            db.close()
        except Exception as e:
            print(f"关闭 project {project_id} 的 OverGraph 失败: {e}")

    gc.collect()
    print("OverGraph资源清理完毕。")


# 在程序启动时，注册清理函数
atexit.register(cleanup_over_graph)

def cleanup_project_over_graph(project_id):
    """通过项目ID进行关闭"""
    with _context_lock:
        over_graph_db = over_graph_context.pop(project_id, None)

    # close 放到锁外，避免 close 期间阻塞其他项目
    if over_graph_db is not None:
        try:
            over_graph_db.close()
        except Exception as e:
            print(f"关闭 project {project_id} 的 OverGraph 失败: {e}")
