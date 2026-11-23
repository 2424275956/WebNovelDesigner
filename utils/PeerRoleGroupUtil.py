from collections import defaultdict


def get_group_result(edges, nodes):
    graph = defaultdict(list)
    for x, y in edges:
        graph[x].append(y)
        graph[y].append(x)

    visited = set()
    groups = []

    for node in nodes:
        if node in visited:
            continue
        stack = [node]
        visited.add(node)
        group = []
        while stack:
            cur = stack.pop()
            group.append(cur)
            for nxt in graph[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    stack.append(nxt)
        groups.append(group)

    # 按原数组顺序整理
    order = {x: i for i, x in enumerate(nodes)}
    groups = [sorted(g, key=lambda x: order[x]) for g in groups]
    return groups