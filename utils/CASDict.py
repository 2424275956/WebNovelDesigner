import threading

_SENTINEL = object()   # 区分"key 不存在"和"值为 None"

class CASDict(dict):
    """
    线程安全的 dict，支持字段级 CAS 更新。
    - compare_and_swap(key, expected, new) -> bool
    - cas_update(key, func, default=None)   -> 新值（基于旧值原子更新）
    - cas_setdefault(key, default)          -> 当前值（key 不存在时才写入）
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lock = threading.RLock()

    # ---------- 原子 CAS：仅当当前值 == expected 时替换 ----------
    def compare_and_swap(self, key, expected, new) -> bool:
        with self._lock:
            current = self.get(key, _SENTINEL)
            # 用哨兵处理 "key 不存在" 的情况
            if expected is _SENTINEL:
                if current is _SENTINEL:
                    self[key] = new
                    return True
                return False
            if current is not _SENTINEL and current == expected:
                self[key] = new
                return True
            return False

    # ---------- 原子读-改-写：func(old) -> new，返回最终值 ----------
    def cas_update(self, key, func, default=None):
        with self._lock:
            old = self.get(key, default)
            new = func(old)
            self[key] = new
            return new

    # ---------- 原子 setdefault ----------
    def cas_setdefault(self, key, default=None):
        with self._lock:
            if key not in self:
                self[key] = default
            return self[key]

    # ---------- 原子自增 / 自减 ----------
    def incr(self, key, delta=1, default=0):
        return self.cas_update(key, lambda v: v + delta, default=default)

    def decr(self, key, delta=1, default=0):
        return self.cas_update(key, lambda v: v - delta, default=default)