
def parse_context(context: str) -> str:
    """分割内容"""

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
