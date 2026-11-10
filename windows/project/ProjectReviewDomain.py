import json

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QLabel, QHBoxLayout, QVBoxLayout, QListWidget, QAbstractItemView, QListWidgetItem, \
    QPlainTextEdit, QPushButton, QLineEdit, QComboBox

from config.GlobalMap import APP_STATE
from pojo.entity import ChapterEntity
from pojo.entity.ChapterEntity import ChapterBO
from pojo.entity.ProjectEntity import Project
from sqlite.ChapterDB import count_all_chapter_num, count_success_chapter_num, count_fail_chapter_num, \
    count_extra_chapter_num, query_chapter_by_id
from sqlite.ProjectDB import edit_project_prompt_id, edit_polish_before_num, edit_polish_after_num, edit_extra_start_num
from sqlite.PromptDB import query_all_prompt
from resources.style.StyleSheet import title_style_sheet, label_style_sheet, list_widget_style_sheet, line_edit_style_sheet
from utils import paths, LogOut
from utils.StatusDot import StatusDot
from windows.project import NovelChapterList


def project_name(win_dict: dict):
    """项目名称"""

    project: Project = win_dict['project']

    _project_name = QLabel(project.title)
    _project_name.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
    _project_name.setStyleSheet(title_style_sheet())
    return _project_name

def project_status(win_dict: dict):
    """项目状态"""

    project: Project = win_dict['project']

    # 获取状态
    _project_status = APP_STATE.get(project.id)
    if _project_status is None:
        _project_status = 1
        APP_STATE.setdefault(project.id, _project_status)
        # 获取章节判断
        all_num = count_all_chapter_num(project.id)
        success_num = count_success_chapter_num(project.id)
        if success_num[0] >= all_num[0]:
            _project_status = 3
            APP_STATE[project.id] = _project_status

    # 状态布局
    project_status_layout = QHBoxLayout()
    project_status_layout.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)

    ### 状态渲染
    if 1 == project_status:
        #### 状态颜色
        project_status_color = StatusDot("#9E9E9E")
        project_status_layout.addWidget(project_status_color)
        win_dict['project_status_color'] = project_status_color
        #### 状态字段
        project_status_title = QLabel("待开始")
        project_status_layout.addWidget(project_status_title)
        win_dict['project_status_title'] = project_status_title
    elif 2 == project_status:
        #### 状态颜色
        project_status_color = StatusDot("#00FF00")
        project_status_layout.addWidget(project_status_color)
        win_dict['project_status_color'] = project_status_color
        #### 状态字段
        project_status_title = QLabel("进行中")
        project_status_layout.addWidget(project_status_title)
        win_dict['project_status_title'] = project_status_title
    elif 3 == project_status:
        #### 状态颜色
        project_status_color = StatusDot("#00FF00")
        project_status_layout.addWidget(project_status_color)
        win_dict['project_status_color'] = project_status_color
        #### 状态字段
        project_status_title = QLabel("已完成")
        project_status_layout.addWidget(project_status_title)
        win_dict['project_status_title'] = project_status_title

    return project_status_layout

def project_chapter_count(win_dict: dict):
    """项目章节统计信息"""

    project: Project = win_dict['project']

    # 章节信息
    chapter_count_layout = QVBoxLayout()
    chapter_count_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    # 全部章节统计
    all_chapter = (count_all_chapter_num(project.id))[0]
    all_chapter_count = QLabel(f"项目共有 {all_chapter} 章节")
    all_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    all_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(all_chapter_count)
    win_dict['all_chapter_count'] = all_chapter_count

    # 完成章节统计
    success_chapter = (count_success_chapter_num(project.id))[0]
    success_chapter_count = QLabel(f"项目已完成 {success_chapter} 章节")
    success_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    success_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(success_chapter_count)
    win_dict['success_chapter_count'] = success_chapter_count

    # 失败章节统计
    fail_chapter = (count_fail_chapter_num(project.id))[0]
    fail_chapter_count = QLabel(f"项目已失败 {fail_chapter} 章节")
    fail_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    fail_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(fail_chapter_count)
    win_dict['fail_chapter_count'] = fail_chapter_count

    # 待完成章节统计
    wait_chapter = all_chapter - success_chapter - fail_chapter
    wait_chapter_count = QLabel(f"项目待完成 {wait_chapter} 章节")
    wait_chapter_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    wait_chapter_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(wait_chapter_count)
    win_dict['wait_chapter_count'] = wait_chapter_count

    # 新增章节统计
    expansion_num = (count_extra_chapter_num(project.id))[0]
    expansion_num_count = QLabel(f"项目已新增 {expansion_num} 章节")
    expansion_num_count.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    expansion_num_count.setStyleSheet(label_style_sheet(font_size=20))
    chapter_count_layout.addWidget(expansion_num_count)
    win_dict['expansion_num_count'] = expansion_num_count

    return chapter_count_layout

def project_chapter_list(win_dict: dict):
    """项目章节列表"""

    project: Project = win_dict['project']
    chapter_choose_id = win_dict['chapter_list_choose_id']


    # 章节列表
    chapter_list = QListWidget()
    chapter_list.setContentsMargins(10, 10, 10, 10)
    chapter_list.setFixedSize(250, 600)
    chapter_list.setStyleSheet(list_widget_style_sheet())
    chapter_list.setItemAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
    chapter_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    # 设置按像素滑动
    chapter_list.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
    # 强制设置滚动条单步和每页步长
    scrollbar = chapter_list.verticalScrollBar()
    scrollbar.setSingleStep(20)  # 滚轮每滚一格移动 20 像素
    scrollbar.setPageStep(100)
    # 渲染列表
    NovelChapterList.novel_chapter(chapter_list, chapter_choose_id, project.id)
    chapter_list.itemClicked.connect(lambda item: chapter_on_item_clicked(win_dict, item))
    return chapter_list


def chapter_on_item_clicked(win_dict: dict, item: QListWidgetItem):
    """触发事件"""
    chapter: ChapterBO = item.data(Qt.ItemDataRole.UserRole)
    win_dict['chapter'] = chapter
    win_dict['chapter_list_choose_id'] = chapter.id

def one_text_edit(win_dict: dict):
    """1号文本框"""

    # 文本框布局
    text_layout = QVBoxLayout()
    text_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    # 第一行内容
    row1_layout = QHBoxLayout()
    row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    text_layout.addLayout(row1_layout)

    ## 文本框标题内容
    text_label = QLabel("1号文本框：")
    text_label.setStyleSheet(title_style_sheet())
    row1_layout.addWidget(text_label)
    ## 选择框
    text_edit = QComboBox()
    text_edit.addItem("原文内容", 1)
    text_edit.addItem("角色关系", 2)
    text_edit.addItem("流程控制", 3)
    text_edit.addItem("场景规则", 4)
    text_edit.addItem("改写内容", 5)
    text_edit.setFixedSize(200, 30)
    text_edit.setStyleSheet(line_edit_style_sheet())
    text_edit.setCurrentIndex(0)
    text_edit.textActivated.connect(lambda text : ont_text_choose_connect(win_dict, text))
    # 文本框
    text_content = QPlainTextEdit()
    text_content.setFixedSize(590, 450)
    text_content.setStyleSheet(line_edit_style_sheet())
    text_content.setReadOnly(True)
    text_layout.addWidget(text_content)
    win_dict['one_text'] = text_content

    return text_layout

def ont_text_choose_connect(win_dict: dict, text):
    """文本框选择"""
    chapter: ChapterBO = win_dict.get('chapter')
    if chapter is None:
        return

    # 获取最新章节信息
    chapter_item = query_chapter_by_id(chapter.id)
    chapter_model = ChapterEntity.sqliteToChapter(chapter_item)
    if "原文内容" == text:
        win_dict['one_text'].setPlainText("")
        if chapter_model.old_content:
            for line in chapter_model.old_content.split('\\n'):
                win_dict['one_text'].appendPlainText(f"        {line}")
    elif "角色关系" == text:
        win_dict['one_text'].setPlainText(text_json_formatted(chapter_model.relation_content))
    elif "流程控制" == text:
        win_dict['one_text'].setPlainText(text_json_formatted(chapter_model.process_content))
    elif "场景规则" == text:
        win_dict['one_text'].setPlainText(chapter.scene_content)
    elif "改写内容" == text:
        win_dict['one_text'].setPlainText("")
        if chapter_model.new_content:
            for line in chapter_model.new_content.split('\\n'):
                win_dict['one_text'].appendPlainText(f"        {line}")

    QTimer.singleShot(0, lambda: win_dict['one_text'].verticalScrollBar().setValue(0))


def two_text_edit(win_dict: dict):
    """2号文本框内容"""

    # 文本框布局
    text_layout = QVBoxLayout()
    text_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    # 第一行内容
    row1_layout = QHBoxLayout()
    row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    text_layout.addLayout(row1_layout)

    ## 文本框标题内容
    text_label = QLabel("2号文本框：")
    text_label.setStyleSheet(title_style_sheet())
    row1_layout.addWidget(text_label)
    # 文本框
    text_content = QPlainTextEdit()
    text_content.setFixedSize(590, 450)
    text_content.setStyleSheet(line_edit_style_sheet())
    text_content.setReadOnly(True)
    text_layout.addWidget(text_content)
    win_dict['two_text'] = text_content

    return text_layout

def project_log_edit(win_dict: dict):
    """日志框"""

    project: Project = win_dict['project']

    res_layout = QVBoxLayout()
    res_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    # 第一行
    log_title_layout = QHBoxLayout()
    log_title_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    res_layout.addLayout(log_title_layout)

    log_title = QLabel("输出日志")
    log_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    log_title.setStyleSheet(label_style_sheet(font_size=20))
    log_title_layout.addWidget(log_title)

    log_title_layout.addStretch()

    # 日志清空
    log_clear_btn = QPushButton("清空日志")
    log_title_layout.addWidget(log_clear_btn)

    """日志框"""
    polish_log_content = QPlainTextEdit()
    polish_log_content.setFixedSize(590, 240)
    polish_log_content.setStyleSheet(line_edit_style_sheet())
    polish_log_content.setReadOnly(True)
    polish_log_content.setMaximumBlockCount(3000)
    res_layout.addWidget(polish_log_content)
    win_dict['log_content'] = polish_log_content
    log_clear_btn.clicked.connect(lambda : polish_log_content.clear())


    # 打开文件
    log_file_path = paths.user_data_path(f"logs/project-{project.id}.log")
    log_file = LogOut.open_file(log_file_path)
    # 读取内容
    log_pos = 0
    win_dict['log_pos'] = log_pos
    LogOut.read_new(win_dict, log_file, log_file_path)
    # 滑动快
    _auto_scroll = True
    win_dict['auto_scroll'] = _auto_scroll
    sb = polish_log_content.verticalScrollBar()
    sb.valueChanged.connect(lambda sb_value: LogOut.on_scroll(win_dict, sb_value))
    # 定时轮询
    log_timer = QTimer()
    log_timer.timeout.connect(lambda : LogOut.read_new(win_dict, log_file, log_file_path))
    log_timer.start(100)
    win_dict['log_timer'] = log_timer

    return res_layout

def text_json_formatted(content: str):
    if content is None or len(content) < 1:
        return content
    try:
        json_obj = json.loads(content)

        formatted_json = json.dumps(json_obj, indent=4, ensure_ascii=False)

        return formatted_json
    except Exception as e:
        print(f"转换失败：{e}")
        return content

def project_choose_prompt(win_dict: dict):
    """提示词模版配置"""

    project: Project = win_dict['project']

    # 布局
    res_layout = QHBoxLayout()
    res_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    # 标题
    prompt_title = QLabel("项目提示词模版：")
    prompt_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    res_layout.addWidget(prompt_title)
    # 选择框
    ## 查询可选模版
    all_prompt = query_all_prompt()
    ## 选择框
    prompt_combo = QComboBox()
    for prompt in all_prompt:
        prompt_combo.addItem(prompt['name'], prompt['id'])
    prompt_combo.setFixedSize(180, 25)
    prompt_combo.setStyleSheet(line_edit_style_sheet())
    if project.prompt_id:
        prompt_combo_index = prompt_combo.findData(project.prompt_id)
        prompt_combo.setCurrentIndex(prompt_combo_index)
    else:
        prompt_combo.setCurrentIndex(-1)
        prompt_combo.setPlaceholderText("请选择...")
    prompt_combo.textActivated.connect(lambda text : update_project_prompt_id(win_dict, text))
    res_layout.addWidget(prompt_combo)
    win_dict['prompt_combo'] = prompt_combo

    return res_layout

def update_project_prompt_id(win_dict: dict, text):
    """更新索引"""
    prompt_id = win_dict['prompt_combo'].currentData()
    if prompt_id:
        project: Project = win_dict['project']
        edit_project_prompt_id(prompt_id, project.id)

def slide_before_num(self, win_dict: dict):
    """滑动窗口前几章"""

    project: Project = win_dict['project']

    # 附带当前章节前数量
    chapter_before_num_layout = QHBoxLayout()
    chapter_before_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    ## 标题1-1
    chapter_before1_num_title = QLabel("改写（撰写）附带前述")
    chapter_before1_num_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_before1_num_title.setStyleSheet(label_style_sheet())
    chapter_before_num_layout.addWidget(chapter_before1_num_title)
    ## 编辑框
    chapter_before_num = QLineEdit()
    chapter_before_num.setText("5")
    if project.polish_before_num:
        chapter_before_num.setText(str(project.polish_before_num))
    chapter_before_num.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_before_num.setStyleSheet(line_edit_style_sheet())
    chapter_before_num.setValidator(QIntValidator(0, 9999, self))
    chapter_before_num.textChanged.connect(lambda : update_polish_before_num(win_dict, chapter_before_num))
    chapter_before_num_layout.addWidget(chapter_before_num)
    ## 标题1-2
    chapter_before2_num_title = QLabel("章节剧情")
    chapter_before2_num_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_before2_num_title.setStyleSheet(label_style_sheet())
    chapter_before_num_layout.addWidget(chapter_before2_num_title)

    return chapter_before_num_layout

def update_polish_before_num(win_dict: dict, chapter_before_num):
    """更新附带章节"""
    project: Project = win_dict['project']

    num = 0
    if len(chapter_before_num.text()) > 0:
        num = int(chapter_before_num.text())
    edit_polish_before_num(num, project.id)

def slide_after_num(self, win_dict: dict):
    """滑动窗口后几章"""

    project: Project = win_dict['project']

    # 附带当前章节后数量
    chapter_after_num_layout = QHBoxLayout()
    chapter_after_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    ## 标题2-1
    chapter_after1_num_title = QLabel("改写（撰写）附带后续")
    chapter_after1_num_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_after1_num_title.setStyleSheet(label_style_sheet())
    chapter_after_num_layout.addWidget(chapter_after1_num_title)
    ## 编辑框
    chapter_after_num = QLineEdit()
    chapter_after_num.setText("1")
    if project.polish_after_num:
        chapter_after_num.setText(str(project.polish_after_num))
    chapter_after_num.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_after_num.setStyleSheet(line_edit_style_sheet())
    chapter_after_num.setValidator(QIntValidator(0, 9999, self))
    chapter_after_num.textChanged.connect(lambda : update_polish_after_num(win_dict, chapter_after_num))
    chapter_after_num_layout.addWidget(chapter_after_num)
    ## 标题2-2
    chapter_after2_num_title = QLabel("章节剧情")
    chapter_after2_num_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    chapter_after2_num_title.setStyleSheet(label_style_sheet())
    chapter_after_num_layout.addWidget(chapter_after2_num_title)

    return chapter_after_num_layout

def update_polish_after_num(win_dict: dict, chapter_after_num):
    """更新附带章节"""
    project: Project = win_dict['project']

    num = 0
    if len(chapter_after_num.text()) > 0:
        num = int(chapter_after_num.text())
    edit_polish_after_num(num, project.id)

def extra_insert_num(self, win_dict: dict):

    project: Project = win_dict['project']

    # 番外插入开始章节
    extra_insert_num_layout = QHBoxLayout()
    extra_insert_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    ## 标题2-1
    extra_insert1_num_title = QLabel("番外剧情插入从")
    extra_insert1_num_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    extra_insert1_num_title.setStyleSheet(label_style_sheet())
    extra_insert_num_layout.addWidget(extra_insert1_num_title)
    ## 编辑框
    extra_insert_num = QLineEdit()
    extra_insert_num.setText("5")
    if project.extra_start_num:
        extra_insert_num.setText(str(project.extra_start_num))
    extra_insert_num.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    extra_insert_num.setStyleSheet(line_edit_style_sheet())
    extra_insert_num.setValidator(QIntValidator(0, 9999, self))
    extra_insert_num.textChanged.connect(lambda : update_extra_start_num(win_dict, extra_insert_num))
    extra_insert_num_layout.addWidget(extra_insert_num)
    ## 标题2-2
    extra_insert2_num_title = QLabel("章节开始")
    extra_insert2_num_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    extra_insert2_num_title.setStyleSheet(label_style_sheet())
    extra_insert_num_layout.addWidget(extra_insert2_num_title)

    return extra_insert_num_layout

def update_extra_start_num(win_dict: dict, extra_start_num):
    """更新番外插入开始章节数"""
    project: Project = win_dict['project']

    num = 5
    if len(extra_start_num.text()) > 0:
        num = int(extra_start_num.text())
    edit_extra_start_num(num, project.id)