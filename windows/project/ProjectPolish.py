import json
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QFrame, QListWidget, QPushButton, QPlainTextEdit, \
    QComboBox, QListWidgetItem, QMessageBox, QFileDialog

from config.GlobalMap import APP_STATE, APP_STREAM_OUT, APP_PROJECT_CHAPTER_MAP
from config.GlobalProjectPageContext import get_project_page
from pojo.bo.view_page.ProjectPageBO import ProjectPageBO
from pojo.table import Chapter, Project
from pojo.table.Chapter import ChapterBO
from resources.style.StyleSheet import title_style_sheet, line_edit_style_sheet, button_style_sheet, label_style_sheet, \
    list_widget_style_sheet
from sqlite.ChapterDB import count_all_chapter_num, count_success_chapter_num, count_fail_chapter_num, \
    count_extra_chapter_num, query_all_polish_chapter, query_chapter_by_id
from sqlite.ProjectDB import edit_project_prompt_id, edit_project_role_model_id, edit_polish_before_num, \
    edit_polish_after_num, edit_project_relation_model_id, edit_project_process_model_id, edit_project_scene_model_id, \
    edit_project_extra_scene_model_id, edit_project_framework_model_id, edit_project_extra_framework_model_id, \
    edit_project_polish_model_id, query_project_by_id, edit_project_status, edit_extra_start_num, \
    edit_project_male_lead, edit_project_heroine
from sqlite.PromptDB import query_prompt_template, query_all_prompt
from utils import paths, LogOut
from utils.ChapterContextParseUtil import content_to_line_list
from utils.ClearLayoutRecursive import clear_layout
from utils.StatusDot import StatusDot
from windows.project import NovelChapterList
from windows.project import ProjectStartPolish
from windows.project.config import ProjectModelConf, ProjectPolishConf, ProjectOutConf
from windows.project.config.ProjectModelConf import ModelConfDialog

"""全局项目页面：key(项目ID)，value(页面对象字典)"""
GLOBAL_PROJECT_PAGE = {}

def on_prompt_item_clicked(self, point_type, prompt_type):
    choose_project_id = self.prompt_combo.currentData()
    if choose_project_id is None:
        return
    prompt_list = query_prompt_template(choose_project_id, point_type, prompt_type)

    """文本处理"""
    prompt_text = ""
    if 3 == prompt_type:
        if prompt_list:
            for prompt in prompt_list:
                prompt_text = prompt_text + f"场景名称：{prompt['scene_name']}\n"
                prompt_text = prompt_text + f"识别规则：{prompt['scene_identify']}\n"
                prompt_text = prompt_text + f"执行规则：{prompt['context']}\n\n"
    else:
        if prompt_list:
            prompt = prompt_list[0]
            if prompt:
                prompt_text = prompt['context']

    self.text_content.setPlainText(prompt_text)
    QTimer.singleShot(0, lambda: self.text_content.verticalScrollBar().setValue(0))
    self.is_stream_btn = False

def text_json_formatted(content: str):
    if content is None or len(content) < 1:
        return content
    try:
        json_obj = json.loads(content)

        formatted_json = json.dumps(json_obj, indent=4, ensure_ascii=False)

        return formatted_json
    except Exception as e:
        print(f"Json转换失败：{e}")
        return content


def on_item_clicked(project_page, item: QListWidgetItem):
    """触发事件"""
    chapter: ChapterBO = item.data(Qt.ItemDataRole.UserRole)
    project_page.chapter = chapter

def stream_btn_clicked(self):
    stream_str = APP_STREAM_OUT.get(self.project_info['id'], None)
    if stream_str:
        self.text_content.setPlainText(stream_str)
    else:
        self.text_content.setPlainText("")
    self.text_content.moveCursor(QTextCursor.MoveOperation.End)
    self.is_stream_btn = True

def update_project_prompt_id(project_page: ProjectPageBO):
    """更新索引"""
    prompt_id = project_page.prompt_combo_box.currentData()
    if prompt_id:
        edit_project_prompt_id(prompt_id, project_page.project.id)

def update_project_male_lead(self, male_lead):
    """更新男主角团队"""
    male_lead_str = male_lead.text()
    if male_lead_str:
        edit_project_male_lead(male_lead_str, self.project_info['id'])

def update_project_heroine(self, heroine):
    """更新女主角团队"""
    heroine_str = heroine.text()
    if heroine_str:
        edit_project_heroine(heroine_str, self.project_info['id'])

def update_project_role_id(self, combo):
    """更新索引"""
    role_model_id = combo.currentData()
    if role_model_id:
        edit_project_role_model_id(role_model_id, self.project_info['id'])

def update_polish_before_num(self, chapter_before_num):
    """更新附带章节"""
    num = 0
    if len(chapter_before_num.text()) > 0:
        num = int(chapter_before_num.text())
    edit_polish_before_num(num, self.project_info['id'])

def update_polish_after_num(self, chapter_after_num):
    """更新附带章节"""
    num = 0
    if len(chapter_after_num.text()) > 0:
        num = int(chapter_after_num.text())
    edit_polish_after_num(num, self.project_info['id'])

def update_extra_start_num(self, extra_start_num):
    """更新番外插入开始章节数"""
    num = 5
    if len(extra_start_num.text()) > 0:
        num = int(extra_start_num.text())
    edit_extra_start_num(num, self.project_info['id'])

def update_project_relation_id(self, combo):
    """更新索引"""
    relation_model_id = combo.currentData()
    if relation_model_id:
        edit_project_relation_model_id(relation_model_id, self.project_info['id'])

def update_project_process_id(self, combo):
    """更新索引"""
    process_id = combo.currentData()
    if process_id:
        edit_project_process_model_id(process_id, self.project_info['id'])

def update_project_scene_id(self, combo):
    """更新索引"""
    scene_model_id = combo.currentData()
    if scene_model_id:
        edit_project_scene_model_id(scene_model_id, self.project_info['id'])

def update_project_extra_scene_id(self, combo):
    """更新索引"""
    extra_scene_id = combo.currentData()
    if extra_scene_id:
        edit_project_extra_scene_model_id(extra_scene_id, self.project_info['id'])

def update_project_framework_id(self, combo):
    """更新索引"""
    framework_model_id = combo.currentData()
    if framework_model_id:
        edit_project_framework_model_id(framework_model_id, self.project_info['id'])

def update_project_extra_framework_id(self, combo):
    """更新索引"""
    extra_framework_id = combo.currentData()
    if extra_framework_id:
        edit_project_extra_framework_model_id(extra_framework_id, self.project_info['id'])

def update_project_polish_id(self, combo):
    """更新索引"""
    polish_model_id = combo.currentData()
    if polish_model_id:
        edit_project_polish_model_id(polish_model_id, self.project_info['id'])

def text_combo_box_connect(project_page, text: str):
    """更新文本内容"""
    if project_page.chapter is None:
        return
    # 查询信息
    chapter = query_chapter_by_id(project_page.chapter.id)
    if chapter:
        chapter_model = Chapter.sqliteToChapter(chapter)
        if "原文内容" == text:
            project_page.text_context.setPlainText("")
            if chapter_model.old_content:
                for line in content_to_line_list(chapter_model.old_content):
                    project_page.text_context.appendPlainText(f"        {line}")
        elif "关系分析" == text:
            project_page.text_context.setPlainText(text_json_formatted(chapter_model.relation_content))
        elif "章节流程控制" == text:
            project_page.text_context.setPlainText(text_json_formatted(chapter_model.process_content))
        elif "场景规则" == text:
            project_page.text_context.setPlainText(text_json_formatted(chapter_model.scene_content))
        elif "结果内容" == text:
            project_page.text_context.setPlainText("")
            if chapter_model.new_content:
                for line in content_to_line_list(chapter_model.new_content):
                    project_page.text_context.appendPlainText(f"        {line}")
        QTimer.singleShot(0, lambda: project_page.text_context.verticalScrollBar().setValue(0))


def polist_page(self, project_id):
    """
    项目润色页面
    """

    self.super_project_page = True
    self.super_project_id = project_id
    # 存在数据则销毁
    if self.project_win_layout:
        clear_layout(self.project_win_layout)

    # 获取页面对象
    project_page: ProjectPageBO = get_project_page(project_id)
    if not project_page.is_data_none:
        """存在页面"""
        self.project_win_layout.addLayout(project_page.header_layout)
        self.project_win_layout.addWidget(project_page.frame)
        self.project_win_layout.addLayout(project_page.center_layout)
        project_page.frame.show()
        project_page.frame1.show()
        project_page.frame3.show()
        project_page.frame4.show()
        project_page.frame6.show()
        project_page.chapter_title.show()
        project_page.chapter_list.show()
        project_page.project_name.show()
        project_page.project_status_color.show()
        project_page.project_status_title.show()
        project_page.all_chapter_count.show()
        project_page.success_chapter_count.show()
        project_page.fail_chapter_count.show()
        project_page.wait_chapter_count.show()
        project_page.expansion_chapter_count.show()
        project_page.text_title.show()
        project_page.stream_title.show()
        project_page.text_combo_box.show()
        project_page.text_context.show()
        project_page.stream_context.show()
        project_page.log_context.show()
        project_page.log_title.show()
        project_page.log_clear_btn.show()
        project_page.prompt_title.show()
        project_page.prompt_combo_box.show()
        project_page.project_polish_btn.show()
        project_page.project_out_btn.show()
        project_page.start_stop_btn.show()
        project_page.project_model_btn.show()
        return

    # 项目处理
    project_info = query_project_by_id(project_id)
    project_page.project =  Project.sqliteToChapter(project_info)

    # 存在项目
    """顶部标题栏"""
    header_layout = QHBoxLayout()
    header_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    """顶部状态栏加入主分区"""
    self.project_win_layout.addLayout(header_layout)
    project_page.header_layout = header_layout

    """项目润色文案"""
    title_label = QLabel("📒 项目润色")
    title_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
    header_layout.addWidget(title_label)
    """弹开到两边"""
    header_layout.addStretch()
    """右侧布局"""
    header_right = QVBoxLayout()
    header_right.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
    header_layout.addLayout(header_right)
    """项目名称"""
    project_name = QLabel(project_page.project.title)
    project_name.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
    project_name.setStyleSheet(title_style_sheet())
    header_right.addWidget(project_name)
    project_page.project_name = project_name
    """项目状态"""
    project_status_box = QHBoxLayout()
    project_status_box.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
    """状态"""
    project_status = APP_STATE.get(project_id)
    if project_status is None:
        project_status = 1
        APP_STATE.setdefault(project_id, project_status)
        # 获取章节判断
        all_num = count_all_chapter_num(project_id)
        success_num = count_success_chapter_num(project_id)
        if success_num[0] >= all_num[0]:
            project_status = 3
            APP_STATE[project_id] = project_status
    """状态渲染"""
    if 1 == project_status:
        project_status_color = StatusDot("#9E9E9E")
        project_status_box.addWidget(project_status_color)
        project_page.project_status_color = project_status_color

        project_status_title = QLabel("待开始")
        project_status_box.addWidget(project_status_title)
        project_page.project_status_title = project_status_title
    elif 2 == project_status:
        project_status_color = StatusDot("#00FF00")
        project_status_box.addWidget(project_status_color)
        project_page.project_status_color = project_status_color

        project_status_title = QLabel("进行中")
        project_status_box.addWidget(project_status_title)
        project_page.project_status_title = project_status_title
    elif 3 == project_status:
        project_status_color = StatusDot("#00C853")
        project_status_box.addWidget(project_status_color)
        project_page.project_status_color = project_status_color

        project_status_title = QLabel("已完成")
        project_status_box.addWidget(project_status_title)
        project_page.project_status_title = project_status_title
    header_right.addLayout(project_status_box)


    """分割线"""
    frame = QFrame()
    frame.setFrameShape(QFrame.Shape.HLine)
    frame.setFrameShadow(QFrame.Shadow.Sunken)
    self.project_win_layout.addWidget(frame)
    project_page.frame = frame

    """中间项目"""
    center_layout = QHBoxLayout()
    center_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
    self.project_win_layout.addLayout(center_layout)
    project_page.center_layout = center_layout
    """左侧章节栏"""
    center_left_layout = QVBoxLayout()
    center_left_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    center_layout.addLayout(center_left_layout)
    """章节提示"""
    chapter_title = QLabel("章节导航")
    chapter_title.setFixedWidth(100)
    chapter_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_title.setStyleSheet(title_style_sheet())
    center_left_layout.addWidget(chapter_title)
    project_page.chapter_title = chapter_title

    """章节列表"""
    chapter_list = QListWidget()
    chapter_list.setContentsMargins(10, 10, 10, 10)
    chapter_list.setFixedSize(250, 800)
    chapter_list.setStyleSheet(list_widget_style_sheet())
    chapter_list.setItemAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
    chapter_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    # 强制设置滚动条单步和每页步长
    scrollbar = chapter_list.verticalScrollBar()
    scrollbar.setSingleStep(20)  # 滚轮每滚一格移动 20 像素
    scrollbar.setPageStep(100)
    chapter_list.itemClicked.connect(lambda item: on_item_clicked(project_page, item))
    center_left_layout.addWidget(chapter_list)
    project_page.chapter_list = chapter_list

    # 渲染列表
    NovelChapterList.novel_chapter(project_page)

    """垂直分割线"""
    frame6 = QFrame()
    frame6.setFrameShape(QFrame.Shape.VLine)
    frame6.setFrameShadow(QFrame.Shadow.Sunken)
    center_layout.addWidget(frame6)
    project_page.frame6 = frame6

    """右侧布局"""
    right_layout = QVBoxLayout()
    right_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    center_layout.addLayout(right_layout)

    # 第一行布局
    right_row1_layout = QHBoxLayout()
    right_row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    right_layout.addLayout(right_row1_layout)

    ## 第一列标题
    text_col1_layout = QVBoxLayout()
    text_col1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    right_row1_layout.addLayout(text_col1_layout, 1)

    # 文本框标题layout
    text_title_layout = QHBoxLayout()
    text_title_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    text_col1_layout.addLayout(text_title_layout)

    # 文本框标题
    text_title = QLabel("文本区域：")
    text_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    text_title.setStyleSheet(label_style_sheet(font_size=20))
    text_title_layout.addWidget(text_title)
    project_page.text_title = text_title

    # 文本选择框
    text_combo_box = QComboBox()
    text_combo_box.addItem("原文内容", 1)
    text_combo_box.addItem("关系分析", 2)
    text_combo_box.addItem("章节流程控制", 3)
    text_combo_box.addItem("场景规则", 4)
    text_combo_box.addItem("结果内容", 5)
    text_combo_box.setFixedSize(200, 30)
    text_combo_box.setStyleSheet(line_edit_style_sheet())
    text_combo_box.setCurrentIndex(-1)
    text_combo_box.setPlaceholderText("请选择...")
    text_title_layout.addWidget(text_combo_box)
    project_page.text_combo_box = text_combo_box

    # Stream标题
    stream_title = QLabel("流式输出")
    stream_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    stream_title.setStyleSheet(label_style_sheet(font_size=20))
    right_row1_layout.addWidget(stream_title, 1)
    project_page.stream_title = stream_title

    """文本框区域"""
    right_row2_layout = QHBoxLayout()
    right_row2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    right_layout.addLayout(right_row2_layout)

    # 文本框
    text_content = QPlainTextEdit()
    text_content.setFixedSize(590, 480)
    text_content.setStyleSheet(line_edit_style_sheet())
    text_content.setReadOnly(True)
    text_combo_box.textActivated.connect(lambda text : text_combo_box_connect(project_page, text))
    right_row2_layout.addWidget(text_content)
    project_page.text_context = text_content

    # Stream文本框
    stream_content = QPlainTextEdit()
    stream_content.setFixedSize(590, 480)
    stream_content.setStyleSheet(line_edit_style_sheet())
    stream_content.setReadOnly(True)
    right_row2_layout.addWidget(stream_content)
    project_page.stream_context = stream_content

    # 底部区域
    low_layout = QHBoxLayout()
    low_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    right_layout.addLayout(low_layout)

    # 日志区域
    log_layout = QVBoxLayout()
    log_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    low_layout.addLayout(log_layout, 3)

    log_title_layout = QHBoxLayout()
    log_title_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    log_layout.addLayout(log_title_layout)

    log_title = QLabel("输出日志")
    log_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    log_title.setStyleSheet(label_style_sheet(font_size=20))
    log_title_layout.addWidget(log_title)
    project_page.log_title = log_title

    log_title_layout.addStretch()

    # 日志清空
    log_clear_btn = QPushButton("清空日志")
    log_clear_btn.clicked.connect(lambda : project_page.log_context.clear())
    log_title_layout.addWidget(log_clear_btn)
    project_page.log_clear_btn = log_clear_btn

    """日志框"""
    log_context = QPlainTextEdit()
    log_context.setFixedSize(860, 240)
    log_context.setStyleSheet(line_edit_style_sheet())
    log_context.setReadOnly(True)
    log_context.setMaximumBlockCount(3000)
    log_layout.addWidget(log_context)
    project_page.log_context = log_context

    # 打开文件
    log_file_path = paths.user_data_path(f"logs/project-{project_page.project.id}.log")
    log_file = LogOut.open_file(log_file_path)
    # 读取内容
    LogOut.read_new(project_page, log_file, log_file_path)
    # 滑动快
    sb = log_context.verticalScrollBar()
    sb.valueChanged.connect(lambda sb_value: LogOut.on_scroll(project_page, sb_value))
    # 定时轮询
    log_timer = QTimer()
    log_timer.timeout.connect(lambda : LogOut.read_new(project_page, log_file, log_file_path))
    log_timer.start(100)
    project_page.log_timer = log_timer

    # 分割线
    frame1 = QFrame()
    frame1.setFrameShape(QFrame.Shape.VLine)
    frame1.setFrameShadow(QFrame.Shadow.Sunken)
    frame1.setFixedHeight(290)
    low_layout.addWidget(frame1, 1)
    project_page.frame1 = frame1

    # 配置区域
    conf_layout = QVBoxLayout()
    conf_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
    low_layout.addLayout(conf_layout, 2)

    # 提示词区域
    prompt_low_layout = QHBoxLayout()
    prompt_low_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
    conf_layout.addLayout(prompt_low_layout, 1)
    """提示词标题"""
    prompt_title = QLabel("项目提示词模版：")
    prompt_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    prompt_low_layout.addWidget(prompt_title)
    project_page.prompt_title = prompt_title
    """查询全部提示词模版"""
    all_prompt = query_all_prompt()
    """提示词选择列表"""
    prompt_combo = QComboBox()
    for prompt in all_prompt:
        prompt_combo.addItem(prompt['name'], prompt['id'])
    prompt_combo.setFixedSize(180, 25)
    prompt_combo.setStyleSheet(line_edit_style_sheet())
    if project_page.project.prompt_id:
        prompt_combo_index = prompt_combo.findData(project_page.project.prompt_id)
        prompt_combo.setCurrentIndex(prompt_combo_index)
    else:
        prompt_combo.setCurrentIndex(-1)
        prompt_combo.setPlaceholderText("请选择...")
    prompt_combo.textActivated.connect(lambda text : update_project_prompt_id(project_page))
    prompt_low_layout.addWidget(prompt_combo)
    project_page.prompt_combo_box = prompt_combo

    # 分割线
    frame3 = QFrame()
    frame3.setFrameShape(QFrame.Shape.HLine)
    frame3.setFrameShadow(QFrame.Shadow.Sunken)
    conf_layout.addWidget(frame3)
    project_page.frame3 = frame3

    # 配置第二行布局
    conf2_layout = QHBoxLayout()
    conf2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
    conf_layout.addLayout(conf2_layout, 4)

    # 统计区域
    chapter_count_layout = QVBoxLayout()
    chapter_count_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
    conf2_layout.addLayout(chapter_count_layout, 1)

    """章节统计1"""
    all_chapter = (count_all_chapter_num(project_id))[0]
    all_chapter_count = QLabel(f"项目共有 {all_chapter} 章节")
    all_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    all_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(all_chapter_count)
    project_page.all_chapter_count = all_chapter_count

    """章节统计2"""
    success_chapter = (count_success_chapter_num(project_id))[0]
    success_chapter_count = QLabel(f"项目已完成 {success_chapter} 章节")
    success_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    success_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(success_chapter_count)
    project_page.success_chapter_count = success_chapter_count

    """章节统计3"""
    fail_chapter = (count_fail_chapter_num(project_id))[0]
    fail_chapter_count = QLabel(f"项目已失败 {fail_chapter} 章节")
    fail_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    fail_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(fail_chapter_count)
    project_page.fail_chapter_count = fail_chapter_count

    """章节统计4"""
    wait_chapter = all_chapter - success_chapter - fail_chapter
    wait_chapter_count = QLabel(f"项目待完成 {wait_chapter} 章节")
    wait_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    wait_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(wait_chapter_count)
    project_page.wait_chapter_count = wait_chapter_count

    """章节统计5"""
    expansion_num = (count_extra_chapter_num(project_id))[0]
    expansion_chapter_count = QLabel(f"项目已新增 {expansion_num} 章节")
    expansion_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    expansion_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(expansion_chapter_count)
    project_page.expansion_chapter_count = expansion_chapter_count

    # 分割线
    frame4 = QFrame()
    frame4.setFrameShape(QFrame.Shape.VLine)
    frame4.setFrameShadow(QFrame.Shadow.Sunken)
    conf2_layout.addWidget(frame4)
    project_page.frame4 = frame4

    # 按钮
    btn_layout = QVBoxLayout()
    btn_layout.setAlignment(Qt.AlignmentFlag.AlignBottom)
    conf2_layout.addLayout(btn_layout)

    # 模型配置
    project_model_btn = QPushButton()
    project_model_btn.setFixedSize(80, 40)
    project_model_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
    project_model_btn.setText("模型配置")
    project_model_btn.clicked.connect(lambda : project_model_btn_clicked(project_page, self))
    btn_layout.addWidget(project_model_btn)
    project_page.project_model_btn = project_model_btn

    # 改写配置
    project_polish_btn = QPushButton()
    project_polish_btn.setFixedSize(80, 40)
    project_polish_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
    project_polish_btn.setText("改写配置")
    project_polish_btn.clicked.connect(lambda : project_polish_btn_clicked(project_page, self))
    btn_layout.addWidget(project_polish_btn)
    project_page.project_polish_btn = project_polish_btn

    # 输出配置
    project_out_btn = QPushButton()
    project_out_btn.setFixedSize(80, 40)
    project_out_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
    project_out_btn.setText("输出配置")
    project_out_btn.clicked.connect(lambda : project_out_btn_clicked(project_page, self))
    btn_layout.addWidget(project_out_btn)
    project_page.project_out_btn = project_out_btn

    # 开始/停止/导出按钮
    start_stop_btn = QPushButton()
    start_stop_btn.setFixedSize(80, 80)
    start_stop_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
    start_stop_btn.clicked.connect(lambda : start_stop_clicked(self, project_page))
    btn_layout.addWidget(start_stop_btn)
    project_page.start_stop_btn = start_stop_btn

    """开始按钮控制"""
    if 1 == project_status:
        start_stop_btn.setText("开始")
        start_stop_btn.setEnabled(True)
    elif 2 == project_status:
        start_stop_btn.setText("停止")
        start_stop_btn.setEnabled(True)
        start_stop_btn.setStyleSheet(button_style_sheet(back_color='#FF0000'))
    else:
        start_stop_btn.setText("导出")
        start_stop_btn.setEnabled(True)

    """可选框初始化"""
    disable_enable_prompt_model_conf(project_page)

def project_out_btn_clicked(project_page, self):
    dialog = ProjectOutConf.ProjectOutConfDialog(project_page.project.id, self)
    dialog.exec()

def project_polish_btn_clicked(project_page, self):
    dialog = ProjectPolishConf.PolishConfDialog(project_page.project.id, self)
    dialog.exec()

def project_model_btn_clicked(project_page, self):
    dialog = ProjectModelConf.ModelConfDialog(project_page.project.id, self)
    dialog.exec()


def start_stop_clicked(self, project_page: ProjectPageBO):
    # 获取状态
    old_project_status = APP_STATE.get(project_page.project.id)
    if 1 == old_project_status:
        APP_STATE[project_page.project.id] = 2
    elif 2 == old_project_status:
        APP_STATE[project_page.project.id] = 1
    else:
        # 导出文件
        all_num = count_all_chapter_num(project_page.project.id)
        success_num = count_success_chapter_num(project_page.project.id)
        if success_num[0] >= all_num[0]:
            project_txt = ""
            all_chapter = query_all_polish_chapter(project_page.project.id)
            for chapter in all_chapter:
                project_txt += f"\n\n\n\n{str(chapter['title']).strip()}\n\n\n"
                new_content = chapter['new_content']
                if new_content is None or len(chapter['new_content']) < 100:
                    QMessageBox.warning(self, "", f"章节：{chapter['title']} 字数小于100！！！")
                    return False
                for line in str(new_content).splitlines():
                    if len(line.strip()) < 1:
                        continue
                    project_txt += f" {line.strip()}\n\n"
            # 弹出文件夹选择对话框，让用户选择保存位置
            folder_path = QFileDialog.getExistingDirectory(self, "请选择导出文件夹")
            # 检查用户是否选择了文件夹（防止用户直接点击取消）
            if folder_path:
                # 拼接完整的文件路径
                file_path = os.path.join(folder_path, f"{project_page.project.title}_{project_page.project.author}.txt")
                # 将数据写入txt文件
                try:
                    with open(file_path, "w", encoding="utf-8") as file:
                        # indent=4 用于格式化输出，ensure_ascii=False 用于正确保存中文
                        json.dump(project_txt, file, indent=4, ensure_ascii=False)
                    QMessageBox.warning(self, "错误", f"✅ 文件导出成功")
                    return True
                except Exception as e:
                    QMessageBox.warning(self, "错误", f"❌ 导出失败")
                    print(f"导出失败: {e}")
                    return False
        else:
            edit_project_status(project_page.project.id, 2)
            APP_STATE[project_page.project.id] = 2

    # 处理操作
    if not ProjectStartPolish.start(self, project_page):
        APP_STATE[project_page.project.id] = old_project_status
        return False

    # 获取状态
    if 1 == old_project_status:
        project_page.start_stop_btn.setText("停止")
        project_page.start_stop_btn.setStyleSheet(button_style_sheet(back_color='#FF0000'))
    elif 2 == old_project_status:
        project_page.start_stop_btn.setText("开始")
        project_page.start_stop_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
        # 删除全局
        del APP_PROJECT_CHAPTER_MAP[project_page.project.id]

    # 更新按钮状态
    disable_enable_prompt_model_conf(project_page)
    return True


def disable_enable_prompt_model_conf(project_page):
    # 获取状态
    project_status = APP_STATE.get(project_page.project.id)
    if 1 == project_status:
        # 可选
        project_page.prompt_combo_box.setEnabled(True)
    else:
        # 不可选
        project_page.prompt_combo_box.setEnabled(False)