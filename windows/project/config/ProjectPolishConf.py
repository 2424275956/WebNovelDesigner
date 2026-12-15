from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout, QLineEdit, QFrame, QPushButton, QComboBox

from enums.ChapterEnum import ChapterPoint
from enums.ModelInfoEnum import ModelIsEnableEnum
from pojo.bo.view_page import ProjectPolishPageBO
from resources.style.StyleSheet import label_style_sheet, line_edit_style_sheet, button_style_sheet, \
    combo_box_style_sheet
from sqlite.ProjectPolishConfDB import query_polish_conf_by_project_id, insert_polish_conf, update_polish_conf


class PolishConfDialog(QDialog):
    """自定义模型配置框"""

    def __init__(self, project_id, parent=None):
        super().__init__(parent)

        self.setWindowTitle("改写配置")
        # 窗口大小
        self.resize(1000, 800)

        # 验证对象
        self.int_validator = QIntValidator(0, 9999, self)

        # 查询数据
        polish_conf = query_polish_conf_by_project_id(project_id)
        self.polish_conf = ProjectPolishPageBO.sqliteToChapter(polish_conf)

        self.project_id = project_id

        # 总体布局
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setLayout(layout)

        # ui处理
        self.setup_ui()


    def setup_ui(self):
        """配置UI"""

        # 滑动窗口内容
        self.slide_layout()

        # 分割线
        frame1 = QFrame()
        frame1.setFrameShape(QFrame.Shape.HLine)
        frame1.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame1)

        # 番外内容撰写开始
        self.extra_start_layout()

        # 分割线
        frame2 = QFrame()
        frame2.setFrameShape(QFrame.Shape.HLine)
        frame2.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame2)

        # 主角团队
        self.protagonist_team_layout()

        # 分割线
        frame3 = QFrame()
        frame3.setFrameShape(QFrame.Shape.HLine)
        frame3.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame3)

        # 重试尝试次数
        self.re_attempt_layout()

        # 分割线
        frame4 = QFrame()
        frame4.setFrameShape(QFrame.Shape.HLine)
        frame4.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame4)

        # 输出长度阈值
        self.min_out_layout()

        # 分割线
        frame5 = QFrame()
        frame5.setFrameShape(QFrame.Shape.HLine)
        frame5.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame5)

        # 角色档案处理
        self.role_react_layout()

        # 分割线
        frame6 = QFrame()
        frame6.setFrameShape(QFrame.Shape.HLine)
        frame6.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame6)

        # 按钮
        polish_btn_layout = QHBoxLayout()
        polish_btn_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(polish_btn_layout)

        # 取消按钮
        close_btn = QPushButton()
        close_btn.setFixedSize(80, 40)
        close_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
        close_btn.setText("取  消")
        close_btn.clicked.connect(self.close)
        polish_btn_layout.addWidget(close_btn)

        # 弹开
        polish_btn_layout.addStretch()

        # 保存按钮
        save_btn = QPushButton()
        save_btn.setFixedSize(80, 40)
        save_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
        save_btn.setText("保  存")
        save_btn.clicked.connect(self.save_polish_conf)
        polish_btn_layout.addWidget(save_btn)


    def save_polish_conf(self):
        """保存改写配置"""
        if self.polish_conf.id is None:
            insert_polish_conf(self.project_id, self.polish_conf)
        else:
            update_polish_conf(self.polish_conf)

        self.accept()

    def role_peer_clicked(self, role_combo: QComboBox):
        is_enable = ModelIsEnableEnum.NO_ENABLE.value
        if ModelIsEnableEnum.IS_ENABLE.value == role_combo.currentData():
            is_enable = ModelIsEnableEnum.IS_ENABLE.value
        self.polish_conf.role_peer_is_enable = is_enable

    def role_area_clicked(self, role_combo: QComboBox):
        is_enable = ModelIsEnableEnum.NO_ENABLE.value
        if ModelIsEnableEnum.IS_ENABLE.value == role_combo.currentData():
            is_enable = ModelIsEnableEnum.IS_ENABLE.value
        self.polish_conf.role_area_is_enable = is_enable

    def role_react_layout(self):
        """角色档案配置"""

        # 标题
        role_conf_title = QLabel("角色档案管理")
        role_conf_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(role_conf_title)

        # tips说明
        role_tips_title = QLabel("同行角色与区域角色配置是用于查询可选的角色来参与剧情使用的（如：同行角色在剧情中未体现说明，可以启用同行角色来使其尽可能出现在改写/撰写剧情中）")
        role_tips_title.setStyleSheet(label_style_sheet())
        self.layout().addWidget(role_tips_title)

        # 配置布局
        role_row1_layout = QHBoxLayout()
        role_row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(role_row1_layout)

        # 同行角色配置
        ## 标题
        role_peer_label = QLabel("是否启用同行角色：")
        role_peer_label.setStyleSheet(label_style_sheet())
        role_row1_layout.addWidget(role_peer_label)
        ## 选择框
        role_peer_combo = QComboBox()
        role_peer_combo.addItem("启用同行角色", ModelIsEnableEnum.IS_ENABLE.value)
        role_peer_combo.addItem("禁用同行角色", ModelIsEnableEnum.NO_ENABLE.value)
        role_peer_combo.setFixedSize(200, 30)
        role_peer_combo.setStyleSheet(combo_box_style_sheet())
        if self.polish_conf.role_peer_is_enable:
            tool1_model_index = role_peer_combo.findData(self.polish_conf.role_peer_is_enable)
            role_peer_combo.setCurrentIndex(tool1_model_index)
        role_peer_combo.textActivated.connect(lambda text : self.role_peer_clicked(role_peer_combo))
        role_row1_layout.addWidget(role_peer_combo)
        role_row1_layout.addStretch()

        # 区域角色配置
        ## 标题
        role_area_label = QLabel("是否启用区域角色：")
        role_area_label.setStyleSheet(label_style_sheet())
        role_row1_layout.addWidget(role_area_label)
        ## 选择框
        role_area_combo = QComboBox()
        role_area_combo.addItem("启用区域角色", ModelIsEnableEnum.IS_ENABLE.value)
        role_area_combo.addItem("禁用区域角色", ModelIsEnableEnum.NO_ENABLE.value)
        role_area_combo.setFixedSize(200, 30)
        role_area_combo.setStyleSheet(combo_box_style_sheet())
        if self.polish_conf.role_area_is_enable:
            tool2_model_index = role_area_combo.findData(self.polish_conf.role_area_is_enable)
            role_area_combo.setCurrentIndex(tool2_model_index)
        role_area_combo.textActivated.connect(lambda text : self.role_area_clicked(role_area_combo))
        role_row1_layout.addWidget(role_area_combo)


    def min_out_clicked(self, line: QLineEdit, chapter_point):
        """最低输出长度"""

        min_len = 3500
        if line.text():
            min_len = int(line.text())

        if ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.polish_conf.original_framework_threshold_len = min_len
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.polish_conf.extra_framework_threshold_len = min_len
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.polish_conf.repetition_threshold_len = min_len
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.polish_conf.polish_threshold_len = min_len

    def min_out_layout(self):
        """最低输出长度"""

        # 标题
        min_title = QLabel("最低内容长度")
        min_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(min_title)

        # 配置布局
        min_row1_layout = QHBoxLayout()
        min_row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(min_row1_layout)

        # 原文剧情改写
        original_label = QLabel("原文剧情改写：")
        original_label.setStyleSheet(label_style_sheet())
        min_row1_layout.addWidget(original_label)

        original_line = QLineEdit()
        original_line.setFixedSize(220, 40)
        original_line.setPlaceholderText("默认3500字符长度")
        original_line.setStyleSheet(line_edit_style_sheet())
        original_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        original_line.setValidator(self.int_validator)
        if self.polish_conf.original_framework_threshold_len:
            original_line.setText(str(self.polish_conf.original_framework_threshold_len))
        original_line.textChanged.connect(lambda text: self.min_out_clicked(original_line, ChapterPoint.ORIGINAL_FRAMEWORK.value))
        min_row1_layout.addWidget(original_line)

        # 番外剧情撰写
        extra_label = QLabel("番外剧情撰写：")
        extra_label.setStyleSheet(label_style_sheet())
        min_row1_layout.addWidget(extra_label)

        extra_line = QLineEdit()
        extra_line.setFixedSize(220, 40)
        extra_line.setPlaceholderText("默认3500字符长度")
        extra_line.setStyleSheet(line_edit_style_sheet())
        extra_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        extra_line.setValidator(self.int_validator)
        if self.polish_conf.extra_framework_threshold_len:
            extra_line.setText(str(self.polish_conf.extra_framework_threshold_len))
        extra_line.textChanged.connect(lambda text: self.min_out_clicked(extra_line, ChapterPoint.EXTRA_FRAMEWORK.value))
        min_row1_layout.addWidget(extra_line)

        # 重复内容整理
        repetition_label = QLabel("重复内容整理：")
        repetition_label.setStyleSheet(label_style_sheet())
        min_row1_layout.addWidget(repetition_label)

        repetition_line = QLineEdit()
        repetition_line.setFixedSize(220, 40)
        repetition_line.setPlaceholderText("默认3500字符长度")
        repetition_line.setStyleSheet(line_edit_style_sheet())
        repetition_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        repetition_line.setValidator(self.int_validator)
        if self.polish_conf.repetition_threshold_len:
            repetition_line.setText(str(self.polish_conf.repetition_threshold_len))
        repetition_line.textChanged.connect(lambda text: self.min_out_clicked(repetition_line, ChapterPoint.REPETITION_ORGANIZE.value))
        min_row1_layout.addWidget(repetition_line)

        # 章节内容润色
        polish_label = QLabel("章节内容润色：")
        polish_label.setStyleSheet(label_style_sheet())
        min_row1_layout.addWidget(polish_label)

        polish_line = QLineEdit()
        polish_line.setFixedSize(220, 40)
        polish_line.setPlaceholderText("默认3500字符长度")
        polish_line.setStyleSheet(line_edit_style_sheet())
        polish_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        polish_line.setValidator(self.int_validator)
        if self.polish_conf.polish_threshold_len:
            polish_line.setText(str(self.polish_conf.polish_threshold_len))
        polish_line.textChanged.connect(lambda text: self.min_out_clicked(polish_line, ChapterPoint.POLISH_CONTENT.value))
        min_row1_layout.addWidget(polish_line)

    def re_attempt_clicked(self, line: QLineEdit, chapter_point):
        """重试次数"""

        attempt_num = 3
        if line.text():
            attempt_num = int(line.text())

        if ChapterPoint.ROLE_ANALYSIS.value == chapter_point:
            self.polish_conf.role_attempt_num = attempt_num
        elif ChapterPoint.PROCESS_CHOOSES.value == chapter_point:
            self.polish_conf.process_attempt_num = attempt_num
        elif ChapterPoint.ORIGINAL_SCENE.value == chapter_point:
            self.polish_conf.original_scene_attempt_num = attempt_num
        elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.polish_conf.original_framework_attempt_num = attempt_num
        elif ChapterPoint.EXTRA_SCENE.value == chapter_point:
            self.polish_conf.extra_scene_attempt_num = attempt_num
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.polish_conf.extra_framework_attempt_num = attempt_num
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.polish_conf.repetition_attempt_num = attempt_num
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.polish_conf.polish_attempt_num = attempt_num

    def re_attempt_layout(self):
        """重试次数内容"""

        # 标题
        attempt_title = QLabel("失败重试（异常或输出未达标）")
        attempt_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(attempt_title)

        # 配置布局
        attempt_row1_layout = QHBoxLayout()
        attempt_row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(attempt_row1_layout)

        ## 角色档案分析
        role_attempt_title = QLabel("角色档案分析：")
        role_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row1_layout.addWidget(role_attempt_title)

        role_attempt_line = QLineEdit()
        role_attempt_line.setFixedSize(220, 40)
        role_attempt_line.setPlaceholderText("默认3次重试")
        role_attempt_line.setStyleSheet(line_edit_style_sheet())
        role_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        role_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.role_attempt_num:
            role_attempt_line.setText(str(self.polish_conf.role_attempt_num))
        role_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(role_attempt_line, ChapterPoint.ROLE_ANALYSIS.value))
        attempt_row1_layout.addWidget(role_attempt_line)

        ## 章节流程控制
        process_attempt_title = QLabel("章节流程控制：")
        process_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row1_layout.addWidget(process_attempt_title)

        process_attempt_line = QLineEdit()
        process_attempt_line.setFixedSize(220, 40)
        process_attempt_line.setPlaceholderText("默认3次重试")
        process_attempt_line.setStyleSheet(line_edit_style_sheet())
        process_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        process_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.process_attempt_num:
            process_attempt_line.setText(str(self.polish_conf.process_attempt_num))
        process_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(process_attempt_line, ChapterPoint.PROCESS_CHOOSES.value))
        attempt_row1_layout.addWidget(process_attempt_line)

        ## 原文场景分析
        original_scene_attempt_title = QLabel("原文场景分析：")
        original_scene_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row1_layout.addWidget(original_scene_attempt_title)

        original_scene_attempt_line = QLineEdit()
        original_scene_attempt_line.setFixedSize(220, 40)
        original_scene_attempt_line.setPlaceholderText("默认3次重试")
        original_scene_attempt_line.setStyleSheet(line_edit_style_sheet())
        original_scene_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        original_scene_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.original_scene_attempt_num:
            original_scene_attempt_line.setText(str(self.polish_conf.original_scene_attempt_num))
        original_scene_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(original_scene_attempt_line, ChapterPoint.ORIGINAL_SCENE.value))
        attempt_row1_layout.addWidget(original_scene_attempt_line)

        ## 原文剧情改写
        original_framework_attempt_title = QLabel("原文剧情改写：")
        original_framework_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row1_layout.addWidget(original_framework_attempt_title)

        original_framework_attempt_line = QLineEdit()
        original_framework_attempt_line.setFixedSize(220, 40)
        original_framework_attempt_line.setPlaceholderText("默认3次重试")
        original_framework_attempt_line.setStyleSheet(line_edit_style_sheet())
        original_framework_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        original_framework_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.original_framework_attempt_num:
            original_framework_attempt_line.setText(str(self.polish_conf.original_framework_attempt_num))
        original_framework_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(original_framework_attempt_line, ChapterPoint.ORIGINAL_FRAMEWORK.value))
        attempt_row1_layout.addWidget(original_framework_attempt_line)

        # 配置布局2
        attempt_row2_layout = QHBoxLayout()
        attempt_row2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(attempt_row2_layout)

        ## 番外场景分析
        extra_scene_attempt_title = QLabel("番外场景分析：")
        extra_scene_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row2_layout.addWidget(extra_scene_attempt_title)

        extra_scene_attempt_line = QLineEdit()
        extra_scene_attempt_line.setFixedSize(220, 40)
        extra_scene_attempt_line.setPlaceholderText("默认3次重试")
        extra_scene_attempt_line.setStyleSheet(line_edit_style_sheet())
        extra_scene_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        extra_scene_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.extra_scene_attempt_num:
            extra_scene_attempt_line.setText(str(self.polish_conf.extra_scene_attempt_num))
        extra_scene_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(extra_scene_attempt_line, ChapterPoint.EXTRA_SCENE.value))
        attempt_row2_layout.addWidget(extra_scene_attempt_line)

        ## 番外剧情撰写
        extra_framework_attempt_title = QLabel("番外剧情撰写：")
        extra_framework_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row2_layout.addWidget(extra_framework_attempt_title)

        extra_framework_attempt_line = QLineEdit()
        extra_framework_attempt_line.setFixedSize(220, 40)
        extra_framework_attempt_line.setPlaceholderText("默认3次重试")
        extra_framework_attempt_line.setStyleSheet(line_edit_style_sheet())
        extra_framework_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        extra_framework_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.extra_framework_attempt_num:
            extra_framework_attempt_line.setText(str(self.polish_conf.extra_framework_attempt_num))
        extra_framework_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(extra_framework_attempt_line, ChapterPoint.EXTRA_FRAMEWORK.value))
        attempt_row2_layout.addWidget(extra_framework_attempt_line)

        ## 重复内容整理
        repetition_attempt_title = QLabel("重复内容整理：")
        repetition_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row2_layout.addWidget(repetition_attempt_title)

        repetition_attempt_line = QLineEdit()
        repetition_attempt_line.setFixedSize(220, 40)
        repetition_attempt_line.setPlaceholderText("默认3次重试")
        repetition_attempt_line.setStyleSheet(line_edit_style_sheet())
        repetition_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        repetition_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.repetition_attempt_num:
            repetition_attempt_line.setText(str(self.polish_conf.repetition_attempt_num))
        repetition_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(repetition_attempt_line, ChapterPoint.REPETITION_ORGANIZE.value))
        attempt_row2_layout.addWidget(repetition_attempt_line)

        ## 章节内容润色
        polish_attempt_title = QLabel("章节内容润色：")
        polish_attempt_title.setStyleSheet(label_style_sheet())
        attempt_row2_layout.addWidget(polish_attempt_title)

        polish_attempt_line = QLineEdit()
        polish_attempt_line.setFixedSize(220, 40)
        polish_attempt_line.setPlaceholderText("默认3次重试")
        polish_attempt_line.setStyleSheet(line_edit_style_sheet())
        polish_attempt_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        polish_attempt_line.setValidator(self.int_validator)
        if self.polish_conf.polish_attempt_num:
            polish_attempt_line.setText(str(self.polish_conf.polish_attempt_num))
        polish_attempt_line.textChanged.connect(lambda : self.re_attempt_clicked(polish_attempt_line, ChapterPoint.POLISH_CONTENT.value))
        attempt_row2_layout.addWidget(polish_attempt_line)



    def male_lead_clicked(self, line: QLineEdit):
        """男主角"""
        if line.text():
            self.polish_conf.male_lead = line.text()

    def heroine_clicked(self, line: QLineEdit):
        """女主角"""
        if line.text():
            self.polish_conf.heroine = line.text()

    def protagonist_team_layout(self):
        """主角团队内容"""

        # 标题
        team_title = QLabel("主角团队")
        team_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(team_title)
        # 配置布局
        team_layout = QHBoxLayout()
        team_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(team_layout)
        # 男主角
        ## 标题
        male_lead_title = QLabel("男主角：")
        male_lead_title.setStyleSheet(label_style_sheet())
        team_layout.addWidget(male_lead_title)
        ## 内容框
        male_lead_line = QLineEdit()
        male_lead_line.setFixedSize(220, 40)
        male_lead_line.setStyleSheet(line_edit_style_sheet())
        male_lead_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        if self.polish_conf.male_lead:
            male_lead_line.setText(self.polish_conf.male_lead)
        male_lead_line.textChanged.connect(lambda : self.male_lead_clicked(male_lead_line))
        team_layout.addWidget(male_lead_line)
        # 弹开
        team_layout.addStretch()
        # 女主角
        ## 标题
        heroine_title = QLabel("女主角：")
        heroine_title.setStyleSheet(label_style_sheet())
        team_layout.addWidget(heroine_title)
        ## 内容框
        heroine_line = QLineEdit()
        heroine_line.setFixedSize(220, 40)
        heroine_line.setStyleSheet(line_edit_style_sheet())
        heroine_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        if self.polish_conf.heroine:
            heroine_line.setText(self.polish_conf.heroine)
        heroine_line.textChanged.connect(lambda : self.heroine_clicked(heroine_line))
        team_layout.addWidget(heroine_line)

    def extra_start_clicked(self, extra_conf_line: QLineEdit):
        """开始撰写数"""

        if extra_conf_line.text() and len(extra_conf_line.text()) > 0:
            self.polish_conf.extra_start_num = int(extra_conf_line.text())
        else:
            self.polish_conf.extra_start_num = 10

    def extra_start_layout(self):
        """番外剧情撰写内容"""

        # 标题
        extra_title = QLabel("番外撰写")
        extra_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(extra_title)
        # 配置布局
        extra_layout = QHBoxLayout()
        extra_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(extra_layout)
        ## 标题1
        extra_conf_title1 = QLabel("番外撰写从")
        extra_conf_title1.setStyleSheet(label_style_sheet())
        extra_layout.addWidget(extra_conf_title1)
        ## 内容框
        extra_conf_line = QLineEdit()
        extra_conf_line.setFixedWidth(100)
        extra_conf_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        extra_conf_line.setPlaceholderText("默认10章后开始")
        extra_conf_line.setStyleSheet(line_edit_style_sheet())
        extra_conf_line.setValidator(self.int_validator)
        if self.polish_conf.extra_start_num:
            extra_conf_line.setText(str(self.polish_conf.extra_start_num))
        extra_conf_line.textChanged.connect(lambda : self.extra_start_clicked(extra_conf_line))
        extra_layout.addWidget(extra_conf_line)
        ## 标题2
        extra_conf_title2 = QLabel("章节后开始（如：配置10的话会从第11章开始进行章节流程控制，判断是否插入番外章节）")
        extra_conf_title2.setStyleSheet(label_style_sheet())
        extra_layout.addWidget(extra_conf_title2)
        extra_layout.addStretch()

    def slide_before_clicked(self, slide_before_line: QLineEdit):
        """前述章节数"""
        if slide_before_line.text() and len(slide_before_line.text()) > 0:
            self.polish_conf.polish_before_num = int(slide_before_line.text())
        else:
            self.polish_conf.polish_before_num = 3

    def slide_after_clicked(self, slide_after_line: QLineEdit):
        """后续章节数"""
        if slide_after_line.text() and len(slide_after_line.text()) > 0:
            self.polish_conf.polish_after_num = int(slide_after_line.text())
        else:
            self.polish_conf.polish_after_num = 1

    def slide_layout(self):
        """滑动窗口内容"""

        ## 标题
        slide_title = QLabel("滑动窗口")
        slide_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(slide_title)
        ## 配置布局
        slide_layout = QVBoxLayout()
        slide_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(slide_layout)

        ### 前述章节
        #### 配置框
        slide_before_conf_layout = QHBoxLayout()
        slide_before_conf_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        slide_layout.addLayout(slide_before_conf_layout)
        ##### 标题1
        slide_before_title1 = QLabel("原文剧情改写或番外剧情撰写时会附带前述")
        slide_before_title1.setStyleSheet(label_style_sheet())
        slide_before_conf_layout.addWidget(slide_before_title1)
        ##### 内容框
        slide_before_line = QLineEdit()
        slide_before_line.setFixedWidth(100)
        slide_before_line.setAlignment(Qt.AlignmentFlag.AlignLeft)
        slide_before_line.setPlaceholderText("默认3章内容")
        slide_before_line.setStyleSheet(line_edit_style_sheet())
        slide_before_line.setValidator(self.int_validator)
        if self.polish_conf.polish_before_num:
            slide_before_line.setText(str(self.polish_conf.polish_before_num))
        slide_before_line.textChanged.connect(lambda : self.slide_before_clicked(slide_before_line))
        slide_before_conf_layout.addWidget(slide_before_line)
        ##### 标题2
        slide_before_title2 = QLabel("章节内容用于改写或撰写使用（如：当前为第20章，会携带第19章、18章...）")
        slide_before_title2.setStyleSheet(label_style_sheet())
        slide_before_conf_layout.addWidget(slide_before_title2)
        slide_before_conf_layout.addStretch()

        ### 后续章节
        #### 配置框
        slide_after_conf_layout = QHBoxLayout()
        slide_after_conf_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        slide_layout.addLayout(slide_after_conf_layout)
        ##### 标题1
        slide_after_title1 = QLabel("番外剧情撰写会附带后续 ")
        slide_after_title1.setStyleSheet(label_style_sheet())
        slide_after_conf_layout.addWidget(slide_after_title1)
        ##### 内容框
        slide_after_line = QLineEdit()
        slide_after_line.setFixedWidth(100)
        slide_after_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        slide_after_line.setPlaceholderText("默认1章内容")
        slide_after_line.setStyleSheet(line_edit_style_sheet())
        slide_after_line.setValidator(self.int_validator)
        if self.polish_conf.polish_after_num:
            slide_after_line.setText(str(self.polish_conf.polish_after_num))
        slide_after_line.textChanged.connect(lambda : self.slide_after_clicked(slide_after_line))
        slide_after_conf_layout.addWidget(slide_after_line)
        ##### 标题2
        slide_after_title2 = QLabel("章节内容用于撰写参考，用于前后内容通畅使用")
        slide_after_title2.setStyleSheet(label_style_sheet())
        slide_after_conf_layout.addWidget(slide_after_title2)
        slide_after_conf_layout.addStretch()