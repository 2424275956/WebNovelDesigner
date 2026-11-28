from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QVBoxLayout, QApplication

from config.GlobalMap import APP_STATE, APP_PROJECT_STOP_CHAPTER_MAP
from enums.ProjectPolishStatusEnum import ProjectPolishStatusEnum
from pojo.bo.view_page.ProjectPageBO import ProjectPageBO
from pojo.table.Chapter import sqliteToChapter
from sqlite.ChapterDB import query_project_chapter_by_id, count_all_chapter_num, count_success_chapter_num, \
    count_fail_chapter_num, count_extra_chapter_num, query_chapter_by_id, \
    query_project_chapter_max_sort
from windows.project.NovelChapterDomain import create_frame, create_novel_item, create_frame_layout, \
    create_item_container, set_item_container_layout, review_chapter_status, review_chapter_name, \
    review_chapter_word_count, review_chapter_running_status, review_chapter_running_word_count


def novel_chapter(project_page: ProjectPageBO, chapter_id=None, is_stop=False):
    """
    章节列表
    """
    # 记录当前状态
    scroll_pos = project_page.chapter_list.verticalScrollBar().value()

    # 是否当前页面
    is_current_running = False
    project_status = APP_STATE.get(project_page.project.id)
    if ProjectPolishStatusEnum.RUNNING.value == project_status:
        is_current_running = True

    # 冻结列表
    if project_page.project.id not in APP_PROJECT_STOP_CHAPTER_MAP:
        APP_PROJECT_STOP_CHAPTER_MAP[project_page.project.id] = set()

    ## 是否刷新列表
    if chapter_id is None:
        """清空列表"""
        project_page.chapter_list.clear()

        """查询章节列表"""
        chapter_list = query_project_chapter_by_id(project_page.project.id)

        """循环处理"""
        if chapter_list:
            # 获取最大的序号并设置空item进行占位
            max_sort = query_project_chapter_max_sort(project_page.project.id)
            for i in range(max_sort['sort'] + 1):
                # 创建item占位
                chapter_item = create_novel_item(None)
                project_page.chapter_list.addItem(chapter_item)

                # ===== 关键：创建一个居中容器 =====
                container = create_item_container()

                # 将容器设置为列表项
                project_page.chapter_list.setItemWidget(chapter_item, container)

                # 列表隐藏
                container.setHidden(True)
                chapter_item.setHidden(True)
                chapter_item.setSizeHint(QSize(0, 0))

            # 数据补充
            for chapter in chapter_list:
                # 转化数据
                chapter_model = sqliteToChapter(chapter)

                # 获取item
                chapter_item = project_page.chapter_list.item(chapter_model.sort)
                chapter_item.setSizeHint(QSize(240, 80))  # 高度比卡片稍高

                # 设置展示
                chapter_item.setHidden(False)

                # 设置数据
                chapter_item.setData(Qt.ItemDataRole.UserRole, chapter_model)

                # 判断是否当前选择的章节
                if project_page.chapter:
                    if project_page.chapter.id == chapter_model.id:
                        project_page.chapter_list.setCurrentItem(chapter_item)

                # 获取容器
                container = project_page.chapter_list.itemWidget(chapter_item)
                container.setHidden(False)

                # 创建卡片
                model_frame = create_frame()

                # 容器内部使用水平布局，让卡片居中
                set_item_container_layout(container, model_frame)

                # 创建卡片布局
                frame_layout = create_frame_layout(model_frame)

                # 状态提示
                frame_layout.addWidget(review_chapter_status(chapter_model, is_current_running))

                # 章节名称布局
                chapter_layout = QVBoxLayout()
                chapter_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                frame_layout.addLayout(chapter_layout)

                # 章节名称
                chapter_layout.addWidget(review_chapter_name(chapter_model))

                # 章节字数
                chapter_layout.addWidget(review_chapter_word_count(chapter_model, is_current_running))
    else:
        chapter = query_chapter_by_id(chapter_id)
        # 转化数据
        chapter_model = sqliteToChapter(chapter)

        # 通过 sort 获取数据 item
        chapter_item = project_page.chapter_list.item(chapter_model.sort)

        if chapter_item.isHidden():
            """隐藏状态->新增处理"""

            # 设置数据
            chapter_item.setData(Qt.ItemDataRole.UserRole, chapter_model)
            chapter_item.setSizeHint(QSize(240, 80))  # 高度比卡片稍高

            # 获取容器
            container = project_page.chapter_list.itemWidget(chapter_item)

            # 创建卡片
            model_frame = create_frame()

            # 容器内部使用水平布局，让卡片居中
            set_item_container_layout(container, model_frame)

            # 创建卡片布局
            frame_layout = create_frame_layout(model_frame)

            # 状态提示
            frame_layout.addWidget(review_chapter_status(chapter_model, is_current_running))

            # 章节名称布局
            chapter_layout = QVBoxLayout()
            chapter_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            frame_layout.addLayout(chapter_layout)

            # 章节名称
            chapter_layout.addWidget(review_chapter_name(chapter_model))

            # 章节字数
            chapter_layout.addWidget(review_chapter_word_count(chapter_model, is_current_running))

            # 展示数据
            chapter_item.setHidden(False)
            container.setHidden(False)
        else:
            """显示状态-> 更新"""

            # 更新冻结列表
            chapter_ids = APP_PROJECT_STOP_CHAPTER_MAP[project_page.project.id]
            if is_stop:
                chapter_ids.add(chapter_id)
            else:
                if chapter_id in chapter_ids:
                    chapter_ids.remove(chapter_id)
            APP_PROJECT_STOP_CHAPTER_MAP[project_page.project.id] = chapter_ids

            # 获取容器
            container = project_page.chapter_list.itemWidget(chapter_item)

            # 描述展示
            review_chapter_running_status(container, is_stop, chapter_model)

            # 状态展示
            review_chapter_running_word_count(container, is_stop, chapter_model)

    # 强制处理一次事件队列，让界面完成布局和渲染
    QApplication.processEvents()
    # 更新都当前滑动条
    project_page.chapter_list.verticalScrollBar().setValue(scroll_pos)


def update_chapter_num(project_page: ProjectPageBO, project_id):
    """章节统计1"""
    all_chapter = (count_all_chapter_num(project_id))[0]
    project_page.all_chapter_count.setText(f"项目共有 {all_chapter} 章节")
    """章节统计2"""
    success_chapter = (count_success_chapter_num(project_id))[0]
    project_page.success_chapter_count.setText(f"项目已完成 {success_chapter} 章节")
    """章节统计3"""
    fail_chapter = (count_fail_chapter_num(project_id))[0]
    project_page.fail_chapter_count.setText(f"项目已失败 {fail_chapter} 章节")
    """章节统计4"""
    wait_chapter = all_chapter - success_chapter - fail_chapter
    project_page.wait_chapter_count.setText(f"项目待完成 {wait_chapter} 章节")
    """章节统计5"""
    expansion_num = (count_extra_chapter_num(project_id))[0]
    project_page.expansion_chapter_count.setText(f"项目已新增 {expansion_num} 章节")

def update_chapter_title(project_page: ProjectPageBO, project_id):
    project_status = APP_STATE.get(project_id)
    color = ""
    size = 16
    status_str = ""
    if ProjectPolishStatusEnum.WAIT.value == project_status:
        color += "#9E9E9E"
        status_str += "待开始"
    elif ProjectPolishStatusEnum.RUNNING.value == project_status:
        color += "#FFA500"
        status_str += "进行中"
    elif ProjectPolishStatusEnum.SUCCESS.value == project_status:
        color += "#00FF00"
        status_str += "已完成"

    if len(color) > 0:
        project_page.project_status_color.setStyleSheet(f"""
            QLabel {{
                background-color: {color};
                border-radius: {size // 2}px;  /* 半径 = 边长一半，形成正圆 */
                border: 1px solid rgba(0,0,0,0.1);
            }}
        """)
        project_page.project_status_title.setText(status_str)