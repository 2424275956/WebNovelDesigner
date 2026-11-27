import atexit
import threading
from concurrent.futures.thread import ThreadPoolExecutor

"""定义全局线程池"""
GLOBAL_EXECUTOR = None
_EXECUTOR_LOCK = threading.Lock()

"""提供获取出口"""
def get_executor() -> ThreadPoolExecutor:
    global GLOBAL_EXECUTOR
    if GLOBAL_EXECUTOR is None:
        with _EXECUTOR_LOCK:
            if GLOBAL_EXECUTOR is None:
                ex = ThreadPoolExecutor(max_workers=8, thread_name_prefix="Global_Thread_")
                """注册退出钩子（程序结束时自动清理线程资源）"""
                atexit.register(ex.shutdown, wait=True)
                GLOBAL_EXECUTOR = ex
    return GLOBAL_EXECUTOR