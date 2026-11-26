from pojo.bo.polish.PolishTransmit import Transmit
from stream.LlmStreamValidator import PUNCT_RE, StreamingValidator


def parse_context(context: str) -> str:
    """分割内容"""

    # 行级分割
    lines = content_to_line_list(context)

    # 获取补位行数
    line_len = len(lines)
    substitute_len = len(str(line_len))

    # 循环处理
    res_str = []
    sort = 1
    for line in lines:
        line = line.strip()
        if len(line) < 1:
            continue

        res_str.append(f"[S{sort:0{substitute_len}d}] {line}")
        sort += 1

    return "\n".join(res_str)

def content_to_line_list(context: str):
    # 行分割
    lines = context.splitlines()
    if not lines:
        return context
    if len(lines) < 1:
        return context
    if len(lines) < 2:
        lines = context.split("\n")
        if len(lines) < 2:
            lines = context.split("\\n")

    return lines

def content_to_line_filter_short(content):
    """过滤长度小于10字符内容"""

    lines = content_to_line_list(content)
    res_lines = []
    for line in lines:
        if len(line) > 9:
            line = line.strip()
            line = PUNCT_RE.sub('', line)
            res_lines.append(line)
    return res_lines


def chapter_last_check(new_content, old_content, transmit: Transmit) -> bool:
    """章节尾部内容校验"""

    # 判断是否为空
    if new_content is None or old_content is None:
        return True
    if len(new_content) < 1 or len(old_content) < 1:
        return True

    # 校验对象
    validator = StreamingValidator(
        window_size=transmit.out_conf.repetition_windows_size,
        similarity_threshold=transmit.out_conf.repetition_windows_threshold,
        onomatopoeia_threshold=transmit.out_conf.onomatopoeia_threshold
    )

    # 切割处理
    new_lines = content_to_line_filter_short(new_content)
    for line in new_lines:
        validator.lines.append(line)
    old_lines = content_to_line_filter_short(old_content)
    last_lines = old_lines[-3:]
    # 是否存在
    is_exist = False
    for line in last_lines:
        repeat_streak, result = validator.feed(line+"\n")
        if repeat_streak > 0:
            is_exist = True
            break
    return is_exist

def chapter_before_check(new_content, before_content, transmit: Transmit) -> bool:
    """章节尾部内容是否越界到前述内容"""

    if new_content is None or before_content is None:
        return False
    if len(new_content) < 1 or len(before_content) < 1:
        return False

    # 校验对象
    validator = StreamingValidator(
        window_size=transmit.out_conf.repetition_windows_size,
        similarity_threshold=transmit.out_conf.repetition_windows_threshold,
        onomatopoeia_threshold=transmit.out_conf.onomatopoeia_threshold
    )

    new_lines = content_to_line_filter_short(new_content)
    new_last_lines = new_lines[-3:]
    new_before_lists = new_lines[:3]
    for item in new_before_lists:
        new_last_lines.append(item)
    before_lines = content_to_line_filter_short(before_content)
    for line in before_lines:
        validator.lines.append(line)
    # 是否存在
    is_exist = False
    for line in new_last_lines:
        repeat_streak, result = validator.feed(line+"\n")
        if repeat_streak > 0:
            print(f"before检验失败：{line}")
            is_exist = True
            break
    return is_exist

def chapter_after_check(new_content, after_content, transmit: Transmit) -> bool:
    """章节内容是否越界到后续内容"""

    if new_content is None or after_content is None:
        return False
    if len(new_content) < 1 or len(after_content) < 1:
        return False

    # 校验对象
    validator = StreamingValidator(
        window_size=transmit.out_conf.repetition_windows_size,
        similarity_threshold=transmit.out_conf.repetition_windows_threshold,
        onomatopoeia_threshold=transmit.out_conf.onomatopoeia_threshold
    )

    new_lines = content_to_line_filter_short(new_content)
    for line in new_lines:
        validator.lines.append(line)
    after_lines = content_to_line_filter_short(after_content)
    after_last_lines = after_lines[:5]
    # 是否存在
    is_exist = False
    for line in after_last_lines:
        repeat_streak, result = validator.feed(line+"\n")
        if repeat_streak > 0:
            print(f"after检验失败：{line}")
            is_exist = True
            break
    return is_exist