import threading

from pojo.bo.project.ProjectPageBO import ProjectPageBO

project_page_context: dict[int, ProjectPageBO] = {}
_project_page_lock = threading.RLock()

def get_project_page(project_id):
    """获取项目页面 left：是否存在，right：对象字典"""
    with _project_page_lock:
        project_page = project_page_context.get(project_id, None)

    if project_page is None:
        project_page = ProjectPageBO()
        project_page_context[project_id] = project_page
    else:
        project_page.is_data_none = False
    return project_page