from PySide6.QtCore import Qt
from PySide6.QtWidgets import QVBoxLayout, QLabel

from config.GlobalMap import APP_STATE, APP_CHAPTER_INDEX_MAP
from pojo.table.Chapter import ChapterType, sqliteToChapter, ChapterBO
from resources.style.StyleSheet import label_style_sheet
from sqlite.ChapterDB import query_project_chapter_by_id, count_all_chapter_num, count_success_chapter_num, \
    count_fail_chapter_num, count_extra_chapter_num, query_chapter_by_id, query_before_chapter
from utils.StatusDot import StatusDot
from windows.project.NovelChapterDomain import create_frame, create_novel_item, create_frame_layout, \
    create_item_container, set_item_container_layout, review_chapter_status, review_chapter_name, \
    review_chapter_word_count, review_chapter_running_status, review_chapter_running_word_count


def novel_chapter(self, project_id, chapter_id=None, is_stop=False):
    """
    章节列表
    """
    # 记录当前状态
    scroll_pos = self.chapter_list.verticalScrollBar().value()

    ## 是否刷新列表
    if chapter_id is None:
        """清空列表"""
        self.chapter_list.clear()

        """查询章节列表"""
        chapter_list = query_project_chapter_by_id(project_id)
        is_current_running = False
        project_status = APP_STATE.get(project_id)
        if 2 == project_status:
            is_current_running = True

        """循环处理"""
        if chapter_list:
            for chapter in chapter_list:
                # 转化数据
                chapter_model = sqliteToChapter(chapter)

                # 创建item占位
                chapter_item = create_novel_item(chapter_model)
                self.chapter_list.addItem(chapter_item)

                # 判断是否当前选择的章节
                if self.chapter_list_choose_id:
                    if self.chapter_list_choose_id == chapter_model.id:
                        self.chapter_list.setCurrentItem(chapter_item)

                # ===== 关键：创建一个居中容器 =====
                container = create_item_container()

                # 创建卡片
                model_frame = create_frame()

                # 容器内部使用水平布局，让卡片居中
                set_item_container_layout(container, model_frame)

                # 创建卡片布局
                frame_layout = create_frame_layout(model_frame)

                # 状态提示
                frame_layout.addWidget(review_chapter_status(chapter_model, is_current_running))

                # 章节名称
                chapter_layout = QVBoxLayout()
                chapter_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                frame_layout.addLayout(chapter_layout)

                # 章节名称
                chapter_layout.addWidget(review_chapter_name(chapter_model))

                # 章节字数
                chapter_layout.addWidget(review_chapter_word_count(chapter_model, is_current_running))

                # 将容器设置为列表项
                self.chapter_list.setItemWidget(chapter_item, container)
    else:
        chapter = query_chapter_by_id(chapter_id)
        # 转化数据
        chapter_model = sqliteToChapter(chapter)

        ## 尝试通过索引处理（用于提速）
        if chapter_model.id in APP_CHAPTER_INDEX_MAP:
            global_index = APP_CHAPTER_INDEX_MAP[chapter_model.id]
            if global_index:
                ## 尝试获取数据
                item = self.chapter_list.item(global_index)
                item_data: ChapterBO = item.data(Qt.ItemDataRole.UserRole)
                ### 属于当前数据
                if chapter_model.id == item_data:
                    custom_widget = self.chapter_list.itemWidget(item)
                    if custom_widget:
                        # 描述展示
                        review_chapter_running_status(custom_widget, is_stop, chapter_model)

                        # 状态展示
                        review_chapter_running_word_count(custom_widget, is_stop, chapter_model)
                    return
                else:
                    del APP_CHAPTER_INDEX_MAP[chapter_model.id]

        ## 未获取到index数据
        ## 原文
        if ChapterType.ORIGINAL_POLISH.value == chapter_model.type:
            for index in range(self.chapter_list.count()):
                item = self.chapter_list.item(index)
                item_data: ChapterBO = item.data(Qt.ItemDataRole.UserRole)

                ### 属于当前数据
                if chapter_model.id == item_data.id:
                    # 设置index索引
                    APP_CHAPTER_INDEX_MAP[chapter_model.id] = index

                    # 处理
                    custom_widget = self.chapter_list.itemWidget(item)
                    if custom_widget:
                        # 描述展示
                        review_chapter_running_status(custom_widget, is_stop, chapter_model)

                        # 状态展示
                        review_chapter_running_word_count(custom_widget, is_stop, chapter_model)
                    return
        ## 番外
        else:
            # 获取上一个章节信息
            before_chapter_list = query_before_chapter(chapter_model.project_id, chapter_model.sort, 1)
            # 转化数据
            before_chapter_model = sqliteToChapter(before_chapter_list[0])

            for index in range(self.chapter_list.count()):
                item = self.chapter_list.item(index)
                item_data: ChapterBO = item.data(Qt.ItemDataRole.UserRole)

                # 匹配到上一章节信息
                if item_data.id == before_chapter_model.id:
                    # 获取下个item数据
                    extra_item = self.chapter_list.item(index + 1)
                    extra_item_data: ChapterBO = extra_item.data(Qt.ItemDataRole.UserRole)

                    # 判断是否为番外信息
                    if extra_item_data.id == chapter_model.id:
                        # 设置index索引
                        APP_CHAPTER_INDEX_MAP[chapter_model.id] = index + 1

                        # 处理
                        custom_widget = self.chapter_list.itemWidget(extra_item)
                        if custom_widget:
                            # 描述展示
                            review_chapter_running_status(custom_widget, is_stop, chapter_model)

                            # 状态展示
                            review_chapter_running_word_count(custom_widget, is_stop, chapter_model)
                        return
                    else:
                        """不是番外章节，需要插入"""
                        # 设置index索引
                        APP_CHAPTER_INDEX_MAP[chapter_model.id] = index + 1

                        # 创建item占位
                        chapter_item = create_novel_item(chapter_model)
                        self.chapter_list.insertItem(index + 1, chapter_item)

                        # ===== 关键：创建一个居中容器 =====
                        container = create_item_container()

                        # 创建卡片
                        model_frame = create_frame()

                        # 容器内部使用水平布局，让卡片居中
                        set_item_container_layout(container, model_frame)

                        # 创建卡片布局
                        frame_layout = create_frame_layout(model_frame)

                        # 状态提示
                        chapter_status = StatusDot("#FFA500", size=8)
                        chapter_status.setObjectName("wordStatus")
                        chapter_status.setFixedSize(10, 10)
                        chapter_status.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                        frame_layout.addWidget(chapter_status)

                        # 章节名称
                        chapter_layout = QVBoxLayout()
                        chapter_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                        frame_layout.addLayout(chapter_layout)
                        # 章节名称1
                        chapter_title = QLabel(chapter['title'])
                        chapter_title.setAlignment(Qt.AlignmentFlag.AlignLeft)
                        chapter_title.setStyleSheet(label_style_sheet("white", font_size=16))
                        chapter_title.setToolTip(chapter['title'])
                        chapter_layout.addWidget(chapter_title)
                        # 章节字数
                        word_label = QLabel(f"场景角色分析中···")
                        word_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
                        word_label.setStyleSheet(label_style_sheet("white", font_size=12))
                        word_label.setObjectName('wordObj')
                        chapter_layout.addWidget(word_label)

                        # 将容器设置为列表项
                        self.chapter_list.setItemWidget(chapter_item, container)
                        return

    # 更新都当前滑动条
    self.chapter_list.verticalScrollBar().setValue(scroll_pos)


def update_chapter_num(self, project_id):
    """章节统计1"""
    all_chapter = (count_all_chapter_num(project_id))[0]
    self.chapter_count1.setText(f"项目共有 {all_chapter} 章节")
    """章节统计2"""
    success_chapter = (count_success_chapter_num(project_id))[0]
    self.chapter_count2.setText(f"项目已完成 {success_chapter} 章节")
    """章节统计3"""
    fail_chapter = (count_fail_chapter_num(project_id))[0]
    self.chapter_count3.setText(f"项目已失败 {fail_chapter} 章节")
    """章节统计4"""
    wait_chapter = all_chapter - success_chapter - fail_chapter
    self.chapter_count4.setText(f"项目待完成 {wait_chapter} 章节")
    """章节统计5"""
    expansion_num = (count_extra_chapter_num(project_id))[0]
    self.chapter_count5.setText(f"项目已新增 {expansion_num} 章节")

def update_chapter_title(self, project_id):
    project_status = APP_STATE.get(project_id)
    color = ""
    size = 16
    status_str = ""
    if 1 == project_status:
        color += "#9E9E9E"
        status_str += "待开始"
    elif 2 == project_status:
        color += "#FFA500"
        status_str += "进行中"
    elif 3 == project_status:
        color += "#00FF00"
        status_str += "已完成"

    if len(color) > 0:
        self.project_status_color.setStyleSheet(f"""
            QLabel {{
                background-color: {color};
                border-radius: {size // 2}px;  /* 半径 = 边长一半，形成正圆 */
                border: 1px solid rgba(0,0,0,0.1);
            }}
        """)
        self.project_status_title.setText(status_str)