import json

from langchain_core.runnables import RunnableConfig
from langchain_core.stores import InMemoryStore
from langgraph.prebuilt import ToolRuntime

from config.GlobalGraphContext import AppContext
from over_graph.OverGraphDB import OverGraphManager
from tools.RoleReActTools import query_role_by_eq_name

runtime = ToolRuntime(
    state={"messages": []},
    config=RunnableConfig(configurable={"thread_id": "1"}),
    stream_writer=None,  # 测试时通常可以为 None
    context=AppContext(
        overgraph=OverGraphManager().get_over_graph_db(project_id=52),
        chapter_id=149,
        embedding=None,
        peer_is_enable=2,
        area_is_enable=2
    ),
    tool_call_id="test_call_001",
    store=InMemoryStore(),
    tools=[]
)
names = [['洛青舟'], ['龙儿'], ['月姐姐', '月儿'], ['令狐清竹', '清竹', '师叔'], ['秦文政'], ['秦川', '秦二哥'], ['宋如月', '如月'], ['秦二小姐', '秦微墨', '微墨'], ['秦大小姐'], ['秦朗', '朗儿', '大哥'], ['梅儿'], ['青儿'], ['百灵'], ['夏婵', '婵婵'], ['珠儿'], ['小蝶'], ['秋儿'], ['南宫美骄']]
res_all_list = []
# 循环处理
for name in names:
    # 精确匹配
    is_exits, res_list = query_role_by_eq_name(name, runtime)
    if is_exits:
        for res in res_list:
            res_all_list.append(res)
        continue

res_dict: dict[str, list|dict] = {"角色数组": res_all_list}

# 同行查询

print(f"query_role_by_name End")
print(json.dumps(res_dict, ensure_ascii=False))