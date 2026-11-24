import threading

from pojo.bo.view_page.ProjectPageBO import ProjectPageBO
from pojo.bo.view_page.PromptPageBO import PromptPageBO

project_page_context: dict[int, ProjectPageBO] = {}
prompt_page_context: dict[int, PromptPageBO] = {}
_view_page_lock = threading.RLock()

def get_project_page(project_id):
    """获取项目页面 left：是否存在，right：对象字典"""
    with _view_page_lock:
        project_page = project_page_context.get(project_id, None)

    if project_page is None:
        project_page = ProjectPageBO()
        project_page_context[project_id] = project_page
    else:
        project_page.is_data_none = False
    return project_page

def get_prompt_page(prompt_id):
    """获取提示词页面信息"""
    with _view_page_lock:
        prompt_page = prompt_page_context.get(prompt_id, None)

    if prompt_page is None:
        prompt_page = PromptPageBO()
        prompt_page_context[prompt_id] = prompt_page
    else:
        prompt_page.is_data_none = False
    return prompt_page