# query_role_by_name(["宁小龄"])
# query_role_by_link_name("师妹", ["宁长久", "襄儿", "赵襄儿"])
from tools.RoleReActTools import remove_role_archives, query_relation_archives, query_role_by_vector_name, \
    query_role_by_name, upsert_role_archives

# remove_role_archives("宁小龄")
# res = query_relation_archives("宁小龄", "宁长久")
# print(query_role_by_name(['唐三', '唐昊', '老杰克', '杰克']))
req_json = """
{"名称": "女高中生", "代称": ["女高中生"], "性别": "女性", "身份": ["喰种"], "种族": "喰种", "身高": "未知", "身材": "纤细", "肤色": "未知", "主角女性亲友": false, "面对敌人性格": ["果断", "狠辣"], "面对陌生人性格": ["主动", "开放"], "面对亲友性格": ["未知"], "胸部形状": "未知", "胸部大小": "未知", "乳头特征": "未知", "乳头乳晕颜色": "未知", "阴部外观": "未知", "阴部毛发": "未知", "阴部颜色": "未知", "阴茎特征": "无", "阴茎长短": "无", "阴茎粗细": "无", "个人特征": "穿着校服的女高中生，清凉上衣，黑色短裙，黑色长筒袜，纤细双腿，拥有很细的赫子，是公园捕食场的喰种", "最近动作": "在公园长椅上主动搭讪苏晓，夜晚用赫子斩首入侵其捕食场的喰种"}
"""
res = upsert_role_archives("女高中生", None, req_json)

print(res)

res_str = """
[S001] xxxfda
[S002]ageafs
"""
# import re
# pattern = re.compile(r'^\[S\d+\]\s*', re.MULTILINE)
# res_str = pattern.sub('', res_str)
# print(res_str)