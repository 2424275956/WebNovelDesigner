import re

from langchain_core.prompts import ChatPromptTemplate


def special_chars_parse(text):
    """检查文本中的特殊字符"""
    text = str(text)
    text = re.sub(r'(?<!\{)\{(?!\{)', '{{', text)
    text = re.sub(r'(?<!})}(?!})', '}}', text)
    return text

def get_repetition_prompt_template(inputs) -> ChatPromptTemplate:
    """对结果进行重复内容整理"""

    # 系统提示词
    system_template = str(inputs['system_prompt'])
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['user_prompt'])
    user_template = user_template.replace("{polish_text}", str(inputs['polish_text']))
    user_template = special_chars_parse(user_template)
    return ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])

def get_polish_prompt_template(inputs) -> ChatPromptTemplate:

    # 系统提示词
    system_template = str(inputs['system_prompt'])
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['user_prompt'])
    user_template = user_template.replace("{polish_text}", str(inputs['polish_text']))
    user_template = special_chars_parse(user_template)
    return ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])

def get_process_prompt_template(inputs) -> ChatPromptTemplate:
    """获取章节流程控制提示词模版"""

    # 系统提示词
    system_template = str(inputs['process_prompt_system'])
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['process_prompt_user'])
    user_template = (user_template
                     .replace("{reference_before_text}", str(inputs['reference_before_text']))
                     .replace("{original_text}", str(inputs['original_text']))
                     .replace("{relation_analysis}", str(inputs['relation_analysis'])))
    user_template = special_chars_parse(user_template)
    template = ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])
    return template

def get_original_scene_prompt_template(inputs) -> ChatPromptTemplate:
    """获取原文场景分析提示词模版"""

    # 系统提示词
    system_template = str(inputs['original_scene_prompt_system'])
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['original_scene_prompt_user'])
    user_template = (user_template
                     .replace("{original_text}", str(inputs['original_text']))
                     .replace("{relation_analysis}", str(inputs['relation_analysis']))
                     .replace("{scene_list}", str(inputs['scene_list'])))
    user_template = special_chars_parse(user_template)
    template = ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])
    return template

def get_original_framework_prompt_template(inputs) -> ChatPromptTemplate:
    """获取原文剧情改写提示词模版"""

    # 系统提示词
    system_template = str(inputs['system_prompt'])
    system_template = (system_template
                       .replace("{male_lead}", str(inputs['male_lead']))
                       .replace("{heroine}", str(inputs['heroine'])))
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['user_prompt'])
    user_template = (user_template
                     .replace("{male_lead}", str(inputs['male_lead']))
                     .replace("{heroine}", str(inputs['heroine']))
                     .replace("{relation_analysis}", str(inputs['relation_analysis']))
                     .replace("{framework_analysis}", str(inputs['framework_analysis']))
                     .replace("{reference_before_text}", str(inputs['reference_before_text']))
                     .replace("{original_text}", str(inputs['original_text'])))
    user_template = special_chars_parse(user_template)
    template = ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])
    return template

def get_extra_scene_prompt_template(inputs) -> ChatPromptTemplate:
    """获取番外场景分析提示词模版"""

    # 系统提示词
    system_template = str(inputs['extra_scene_prompt_system'])
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['extra_scene_prompt_user'])
    user_template = (user_template
                     .replace("{reference_before_text}", str(inputs['reference_before_text']))
                     .replace("{reference_after_text}", str(inputs['reference_after_text']))
                     .replace("{relation_analysis}", str(inputs['relation_analysis']))
                     .replace("{process_analysis}", str(inputs['process_analysis']))
                     .replace("{scene_list}", str(inputs['scene_list'])))
    user_template = special_chars_parse(user_template)
    template = ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])
    return template

def get_extra_framework_prompt_template(inputs) -> ChatPromptTemplate:
    """获取番外剧情撰写提示词模版"""

    # 系统提示词
    system_template = str(inputs['system_prompt'])
    system_template = (system_template
                       .replace("{male_lead}", str(inputs['male_lead']))
                       .replace("{heroine}", str(inputs['heroine'])))
    system_template = special_chars_parse(system_template)
    # 用户提示词
    user_template = str(inputs['user_prompt'])
    user_template = (user_template
                     .replace("{male_lead}", str(inputs['male_lead']))
                     .replace("{heroine}", str(inputs['heroine']))
                     .replace("{relation_analysis}", str(inputs['relation_analysis']))
                     .replace("{create_framework_text} ", str(inputs['create_framework_text']))
                     .replace("{framework_analysis}", str(inputs['framework_analysis']))
                     .replace("{reference_before_text}", str(inputs['reference_before_text']))
                     .replace("{reference_after_text}", str(inputs['reference_after_text'])))
    user_template = special_chars_parse(user_template)
    template = ChatPromptTemplate.from_messages([
        ("system", system_template),
        ("user", user_template)
    ])
    return template