import re

# 常见拟声词/语气词字符集（可按业务补充）
ONOMATOPOEIA_CHARS = set("啊啪咕唧啾噗哧嗤哈呵喔叽呼吸啦喘吁溜呀嗯哼呜咿嗷噢哎哟嗒吱嗞嘶嘿嗨啵哦咦齁")

# 去掉标点、空白，只保留有效字符
PUNCT_RE = re.compile(r'[\s，。！？、；：,.!?;:"“”‘’（）()\[\]【】—…~～]+')

def is_onomatopoeia_by_char(line: str, threshold: float = 0.8) -> dict:
    """
    单字匹配判断拟声文案：
    命中拟声单字数 / 有效字符数 >= threshold
    """

    # 去除符号
    core = PUNCT_RE.sub("", line)
    n = len(core)
    if n == 0:
        return {"text": line, "is_onomatopoeia": False,
                "coverage": 0.0, "hits": [], "reason": "空文本"}

    hits = [c for c in core if c in ONOMATOPOEIA_CHARS]
    m = len(hits)
    coverage = m / n

    return {
        "text": line,
        "core": core,
        "is_onomatopoeia": coverage >= threshold,
        "coverage": round(coverage, 3),
        "hits": hits,
        "reason": f"命中拟声字 {m}/{n} = {coverage:.0%}",
    }

class StreamingValidator:
    """
    流式输出实时重复校验器。
    维护滑动窗口，检测块状循环与行级重复。
    """

    def __init__(
            self,
            window_size: int = 10,           # 检测最近 N 行
            similarity_threshold: float = 0.90,
            onomatopoeia_threshold: float = 0.90
    ):
        self.lines: list[str] = []
        self.buffer: str = ""
        self.window_size = window_size
        self.threshold = similarity_threshold
        self.onomatopoeia_threshold = onomatopoeia_threshold
        self.repeat_streak = 0
        self.total_valid_text = ""       # 已确认的有效累积文本

    def _fingerprint(self, text: str) -> str:
        """简化指纹"""
        return text.strip().replace(" ", "").replace("　", "")[:30]

    def _is_duplicate_line(self, line: str) -> bool:
        fp = self._fingerprint(line)
        if len(fp) < 8:                     # 提高下限
            return False

        recent = self.lines[-self.window_size:] if self.lines else []
        for hist in recent:
            hist_fp = self._fingerprint(hist)
            if not hist_fp:
                continue

            # 长度差过大直接跳过：子串误判的核心保护
            len_ratio = min(len(fp), len(hist_fp)) / max(len(fp), len(hist_fp))
            if len_ratio < 0.8:
                continue

            # 完全相等
            if fp == hist_fp:
                return True

            # 包含关系：只在长度接近时才认为重复
            # "他走了" ⊂ "他走了出去站在门口" 长度比 3/10，不该判重
            if (fp in hist_fp or hist_fp in fp) and len_ratio >= 0.85:
                return True

            # 相似度：关 autojunk，阈值建议 0.95
            from difflib import SequenceMatcher
            sm = SequenceMatcher(None, fp, hist_fp, autojunk=False)
            if (sm.real_quick_ratio() > self.threshold
                    and sm.quick_ratio() > self.threshold
                    and sm.ratio() > self.threshold):
                return True
        return False

    def feed(self, chunk: str):
        """
        消费一个 chunk。
        返回: 重复次数，流式输出内容
        """
        # 累加字符块
        self.buffer += chunk

        # 判断是否存在换行
        if "\n" not in self.buffer:
            # 0次重复，输出字段块
            return 0, chunk

        # 根据换行符切割
        parts = self.buffer.split("\n")
        # 最后一行不完整，留到下次处理
        self.buffer = parts.pop()

        # 初始化
        ## 重复次数
        self.repeat_streak = 0

        # 循环处理
        for line in parts:
            # 去除头尾空格
            line = line.strip()
            # 行为空跳过
            if not line:
                continue

            # 🔴 拟声词判断
            onomatopoeia = is_onomatopoeia_by_char(line, self.onomatopoeia_threshold)
            if onomatopoeia['is_onomatopoeia']:
                # 拟声词不进行重复校验，直接追加
                self.lines.append(line)
                # 输出内容
                self.total_valid_text += line + "\n"
                print(line + "\n")
                continue

            # 🔴 重复检测
            if self._is_duplicate_line(line):
                self.lines.append(line)
                # 输出内容
                self.total_valid_text += line + "\n"
                # 重复次数+1
                self.repeat_streak += 1
                print("重复：  " + line + "\n")
                continue

            # 🔴 循环模式检测
            print(line + "\n")
            self.lines.append(line)
            self.total_valid_text += line + "\n"

        return self.repeat_streak, chunk

    def flush(self) -> str:
        """流结束，输出缓冲区剩余"""
        remaining = self.buffer.strip()
        self.buffer = ""
        if remaining and not self._is_duplicate_line(remaining):
            self.total_valid_text += remaining
            return remaining
        return ""

    def get_valid_text(self) -> str:
        """获取截至目前所有有效文本"""
        return self.total_valid_text