from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout, QLineEdit, QFrame, QPushButton

from enums.ChapterEnum import ChapterPoint
from pojo.bo.view_page import ProjectOutPageBO
from resources.style.StyleSheet import label_style_sheet, line_edit_style_sheet, button_style_sheet
from sqlite.ProjectOutConfDB import query_out_conf_by_project_id, insert_out_conf, update_out_conf
from utils.DoubleLineEdit import DoubleLineEdit


class ProjectOutConfDialog(QDialog):

    def __init__(self, project_id, parent=None):
        super().__init__(parent)

        self.setWindowTitle("输出配置")

        # 窗口大小
        self.resize(1000, 800)

        # 验证对象
        self.int_validator = QIntValidator(0, 9999, self)

        # 布局
        out_conf_layout = QVBoxLayout()
        out_conf_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setLayout(out_conf_layout)

        # 项目ID
        self.project_id = project_id

        # 数据查询
        out_row = query_out_conf_by_project_id(project_id)
        self.out_conf = ProjectOutPageBO.sqliteToChapter(out_row)

        # ui处理
        self.setup_ui()

    def setup_ui(self):
        """配置UI"""

        # 重复输出配置
        self.repetition_layout()

        # 分割线
        frame1 = QFrame()
        frame1.setFrameShape(QFrame.Shape.HLine)
        frame1.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame1)

        # 拟声词
        self.onomatopoeia_layout()

        # 分割线
        frame2 = QFrame()
        frame2.setFrameShape(QFrame.Shape.HLine)
        frame2.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame2)

        # 失败重试次数
        self.re_attempt_layout()

        # 分割线
        frame3 = QFrame()
        frame3.setFrameShape(QFrame.Shape.HLine)
        frame3.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame3)

        # 逻辑检测
        self.black_hole_check_layout()

        # 分割线
        frame4 = QFrame()
        frame4.setFrameShape(QFrame.Shape.HLine)
        frame4.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame4)

        # 输出英文占比
        self.english_radio_layout()

        # 分割线
        frame5 = QFrame()
        frame5.setFrameShape(QFrame.Shape.HLine)
        frame5.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame5)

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
        save_btn.clicked.connect(self.save_out_conf)
        polish_btn_layout.addWidget(save_btn)

    def save_out_conf(self):
        """保存配置"""
        if self.out_conf.id is None:
            insert_out_conf(self.project_id, self.out_conf)
        else:
            update_out_conf(self.out_conf)

        self.accept()

    def english_radio_clicked(self, line: DoubleLineEdit, chapter_point):
        value = 0.3
        if line.text():
            value = float(line.text())
        if ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.out_conf.original_english_threshold = value
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.out_conf.extra_english_threshold = value
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.out_conf.repetition_english_threshold = value
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.out_conf.polish_english_threshold = value

    def english_radio_layout(self):
        """英文占比"""

        # 标题
        english_radio_title = QLabel("英文占比检验(阶段输出内容英文占比)")
        english_radio_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(english_radio_title)

        # 布局
        english_radio_layout = QHBoxLayout()
        english_radio_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(english_radio_layout)
        ## 原文剧情改写
        original_english_title = QLabel("原文剧情改写：")
        original_english_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        english_radio_layout.addWidget(original_english_title)
        ## 内容框
        original_english_line = DoubleLineEdit(0.3, 1, 2)
        original_english_line.setPlaceholderText("默认0.3，范围0.3~1.0")
        original_english_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        original_english_line.setStyleSheet(line_edit_style_sheet())
        if self.out_conf.original_english_threshold:
            original_english_line.setText(str(self.out_conf.original_english_threshold))
        original_english_line.textChanged.connect(lambda : self.english_radio_clicked(original_english_line, ChapterPoint.ORIGINAL_FRAMEWORK.value))
        english_radio_layout.addWidget(original_english_line)
        ## 番外剧情撰写
        extra_english_title = QLabel("番外剧情撰写：")
        extra_english_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        english_radio_layout.addWidget(extra_english_title)
        ## 内容框
        extra_english_line = DoubleLineEdit(0.3, 1, 2)
        extra_english_line.setPlaceholderText("默认0.3，范围0.3~1.0")
        extra_english_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        extra_english_line.setStyleSheet(line_edit_style_sheet())
        if self.out_conf.extra_english_threshold:
            extra_english_line.setText(str(self.out_conf.extra_english_threshold))
        extra_english_line.textChanged.connect(lambda : self.english_radio_clicked(extra_english_line, ChapterPoint.EXTRA_FRAMEWORK.value))
        english_radio_layout.addWidget(extra_english_line)
        ## 重复内容整理
        repetition_english_title = QLabel("重复内容整理：")
        repetition_english_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        english_radio_layout.addWidget(repetition_english_title)
        ## 内容框
        repetition_english_line = DoubleLineEdit(0.3, 1, 2)
        repetition_english_line.setPlaceholderText("默认0.3，范围0.3~1.0")
        repetition_english_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        repetition_english_line.setStyleSheet(line_edit_style_sheet())
        if self.out_conf.repetition_english_threshold:
            repetition_english_line.setText(str(self.out_conf.repetition_english_threshold))
        repetition_english_line.textChanged.connect(lambda : self.english_radio_clicked(repetition_english_line, ChapterPoint.REPETITION_ORGANIZE.value))
        english_radio_layout.addWidget(repetition_english_line)
        ## 章节内容润色
        polish_english_title = QLabel("章节内容润色：")
        polish_english_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        english_radio_layout.addWidget(polish_english_title)
        ## 内容框
        polish_english_line = DoubleLineEdit(0.3, 1, 2)
        polish_english_line.setPlaceholderText("默认0.3，范围0.3~1.0")
        polish_english_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        polish_english_line.setStyleSheet(line_edit_style_sheet())
        if self.out_conf.polish_english_threshold:
            polish_english_line.setText(str(self.out_conf.polish_english_threshold))
        polish_english_line.textChanged.connect(lambda : self.english_radio_clicked(polish_english_line, ChapterPoint.POLISH_CONTENT.value))
        english_radio_layout.addWidget(polish_english_line)

    def black_hole_check1_out_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.black_hole_check1_len_size = int(line.text())
        else:
            self.out_conf.black_hole_check1_len_size = 200

    def black_hole_check1_capture_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.black_hole_check1_check_size = int(line.text())
        else:
            self.out_conf.black_hole_check1_check_size = 50

    def black_hold_check2_out_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.black_hole_check2_len_size = int(line.text())
        else:
            self.out_conf.black_hole_check2_len_size = 400

    def black_hold_check2_capture_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.black_hole_check2_check_size = int(line.text())
        else:
            self.out_conf.black_hole_check2_check_size = 100

    def max_stream_out_len_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.max_stream_out_len = int(line.text())
        else:
            self.out_conf.max_stream_out_len = 30000

    def black_hole_check_layout(self):
        """逻辑黑洞检验"""

        # 标题
        black_hole_check_title = QLabel("逻辑检测")
        black_hole_check_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(black_hole_check_title)

        # 逻辑检验1
        ## 标题
        black_hole_check1_title = QLabel("逻辑检测1：输出长度达到阈值后，截取尾部内容验证输出内容是否一直在无效输出（如：不如不如不如不如不如、是是是是是是、是是是，是是是。是是是）")
        black_hole_check1_title.setStyleSheet(label_style_sheet())
        self.layout().addWidget(black_hole_check1_title)
        ## 配置
        black_hole_check1_layout = QHBoxLayout()
        black_hole_check1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(black_hole_check1_layout)
        ## 输出内容长度
        black_hole_check1_out_len_title = QLabel("输出内容长度：")
        black_hole_check1_out_len_title.setStyleSheet(label_style_sheet())
        black_hole_check1_layout.addWidget(black_hole_check1_out_len_title)
        ## 内容框
        black_hole_check1_out_len_line = QLineEdit()
        black_hole_check1_out_len_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        black_hole_check1_out_len_line.setPlaceholderText("默认200字符长度")
        black_hole_check1_out_len_line.setStyleSheet(line_edit_style_sheet())
        black_hole_check1_out_len_line.setValidator(self.int_validator)
        if self.out_conf.black_hole_check1_len_size:
            black_hole_check1_out_len_line.setText(str(self.out_conf.black_hole_check1_len_size))
        black_hole_check1_out_len_line.textChanged.connect(lambda : self.black_hole_check1_out_clicked(black_hole_check1_out_len_line))
        black_hole_check1_layout.addWidget(black_hole_check1_out_len_line)
        ## 截取尾部长度
        black_hole_check1_capture_len_title = QLabel("尾部截取长度：")
        black_hole_check1_capture_len_title.setStyleSheet(label_style_sheet())
        black_hole_check1_layout.addWidget(black_hole_check1_capture_len_title)
        ## 内容框
        black_hole_check1_capture_len_line = QLineEdit()
        black_hole_check1_capture_len_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        black_hole_check1_capture_len_line.setPlaceholderText("默认50字符长度")
        black_hole_check1_capture_len_line.setStyleSheet(line_edit_style_sheet())
        black_hole_check1_capture_len_line.setValidator(self.int_validator)
        if self.out_conf.black_hole_check1_check_size:
            black_hole_check1_capture_len_line.setText(str(self.out_conf.black_hole_check1_check_size))
        black_hole_check1_capture_len_line.textChanged.connect(lambda : self.black_hole_check1_capture_clicked(black_hole_check1_capture_len_line))
        black_hole_check1_layout.addWidget(black_hole_check1_capture_len_line)

        # 逻辑检验2
        ## 标题
        black_hole_check2_title = QLabel("逻辑检测2：输出长度达到阈值后，截取尾部内容验证输出内容是否陷入逻辑黑洞（如：是嘎短发啊帅哥啊帅哥发涩啊噶啊俄方）")
        black_hole_check2_title.setStyleSheet(label_style_sheet())
        self.layout().addWidget(black_hole_check2_title)
        ## 配置
        black_hole_check2_layout = QHBoxLayout()
        black_hole_check2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(black_hole_check2_layout)
        ## 输出内容长度
        black_hole_check2_out_len_title = QLabel("输出内容长度：")
        black_hole_check2_out_len_title.setStyleSheet(label_style_sheet())
        black_hole_check2_layout.addWidget(black_hole_check2_out_len_title)
        ## 内容框
        black_hole_check2_out_len_line = QLineEdit()
        black_hole_check2_out_len_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        black_hole_check2_out_len_line.setPlaceholderText("默认400字符长度")
        black_hole_check2_out_len_line.setStyleSheet(line_edit_style_sheet())
        black_hole_check2_out_len_line.setValidator(self.int_validator)
        if self.out_conf.black_hole_check2_len_size:
            black_hole_check2_out_len_line.setText(str(self.out_conf.black_hole_check2_len_size))
        black_hole_check2_out_len_line.textChanged.connect(lambda : self.black_hold_check2_out_clicked(black_hole_check2_out_len_line))
        black_hole_check2_layout.addWidget(black_hole_check2_out_len_line)
        ## 截取尾部长度
        black_hole_check2_capture_len_title = QLabel("尾部截取长度：")
        black_hole_check2_capture_len_title.setStyleSheet(label_style_sheet())
        black_hole_check2_layout.addWidget(black_hole_check2_capture_len_title)
        ## 内容框
        black_hole_check2_capture_len_line = QLineEdit()
        black_hole_check2_capture_len_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        black_hole_check2_capture_len_line.setPlaceholderText("默认100字符长度")
        black_hole_check2_capture_len_line.setStyleSheet(line_edit_style_sheet())
        black_hole_check2_capture_len_line.setValidator(self.int_validator)
        if self.out_conf.black_hole_check2_check_size:
            black_hole_check2_capture_len_line.setText(str(self.out_conf.black_hole_check2_check_size))
        black_hole_check2_capture_len_line.textChanged.connect(lambda : self.black_hold_check2_capture_clicked(black_hole_check2_capture_len_line))
        black_hole_check2_layout.addWidget(black_hole_check2_capture_len_line)

        # 逻辑检测3
        ## 标题
        black_hole_check3_title = QLabel("逻辑检测3：输出长度达到阈值后仍未结束，高度疑似输出陷入逻辑黑洞，但规则未匹配）")
        black_hole_check3_title.setStyleSheet(label_style_sheet())
        self.layout().addWidget(black_hole_check3_title)
        ## 配置
        black_hole_check3_layout = QHBoxLayout()
        black_hole_check3_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(black_hole_check3_layout)
        ## 输出内容长度
        black_hole_check3_out_len_title = QLabel("最大输出长度：")
        black_hole_check3_out_len_title.setStyleSheet(label_style_sheet())
        black_hole_check3_layout.addWidget(black_hole_check3_out_len_title)
        ## 内容框
        black_hole_check3_out_len_line = QLineEdit()
        black_hole_check3_out_len_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        black_hole_check3_out_len_line.setPlaceholderText("默认3万字符")
        black_hole_check3_out_len_line.setStyleSheet(line_edit_style_sheet())
        black_hole_check3_out_len_line.setValidator(self.int_validator)
        if self.out_conf.max_stream_out_len:
            black_hole_check3_out_len_line.setText(str(self.out_conf.max_stream_out_len))
        black_hole_check3_out_len_line.textChanged.connect(lambda : self.max_stream_out_len_clicked(black_hole_check3_out_len_line))
        black_hole_check3_layout.addWidget(black_hole_check3_out_len_line)

    def retries_num_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.max_retries = int(line.text())
        else:
            self.out_conf.max_retries = 3

    def refusal_max_size_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.max_refusal = int(line.text())
        else:
            self.out_conf.max_refusal = 5

    def refusal_head_size_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.head_refusal_size = int(line.text())
        else:
            self.out_conf.head_refusal_size = 200

    def re_attempt_layout(self):
        """重试次数"""

        # 标题
        re_attempt_title = QLabel("重试次数")
        re_attempt_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(re_attempt_title)

        # 失败重试
        retries_num_layout = QHBoxLayout()
        retries_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(retries_num_layout)
        ## 标题1
        retries_num_title1 = QLabel("失败重试次数：")
        retries_num_title1.setStyleSheet(label_style_sheet())
        retries_num_layout.addWidget(retries_num_title1)
        ## 内容框
        retries_num_line = QLineEdit()
        retries_num_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        retries_num_line.setPlaceholderText("默认3次")
        retries_num_line.setStyleSheet(line_edit_style_sheet())
        retries_num_line.setValidator(self.int_validator)
        if self.out_conf.max_retries:
            retries_num_line.setText(str(self.out_conf.max_retries))
        retries_num_line.textChanged.connect(lambda : self.retries_num_clicked(retries_num_line))
        retries_num_layout.addWidget(retries_num_line)
        ## 标题2
        retries_num_title2 = QLabel("（流式输出异常或检验失败时的重试次数。原文剧情改写、番外剧情撰写、重复内容整理阶段重试次数 x 该值 = 最大重试次数）")
        retries_num_title2.setStyleSheet(label_style_sheet())
        retries_num_layout.addWidget(retries_num_title2)

        # 伦理拒绝
        refusal_num_layout = QHBoxLayout()
        refusal_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(refusal_num_layout)
        ## 标题1
        refusal_num_title1 = QLabel("伦理拒绝次数：")
        refusal_num_title1.setStyleSheet(label_style_sheet())
        refusal_num_layout.addWidget(refusal_num_title1)
        ## 内容框
        refusal_num_line = QLineEdit()
        refusal_num_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        refusal_num_line.setPlaceholderText("默认5次")
        refusal_num_line.setStyleSheet(line_edit_style_sheet())
        refusal_num_line.setValidator(self.int_validator)
        if self.out_conf.max_refusal:
            refusal_num_line.setText(str(self.out_conf.max_refusal))
        refusal_num_line.textChanged.connect(lambda : self.refusal_max_size_clicked(refusal_num_line))
        refusal_num_layout.addWidget(refusal_num_line)
        ## 标题2
        refusal_num_title2 = QLabel("（流式输出伦理拒绝尝试次数。每次流失输出时的尝试次数，最大拒绝次数时本轮失败）")
        refusal_num_title2.setStyleSheet(label_style_sheet())
        refusal_num_layout.addWidget(refusal_num_title2)

        # 伦理检测长度
        head_refusal_size_layout = QHBoxLayout()
        head_refusal_size_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(head_refusal_size_layout)
        ## 标题1
        head_refusal_size_title1 = QLabel("伦理检验长度：")
        head_refusal_size_title1.setStyleSheet(label_style_sheet())
        head_refusal_size_layout.addWidget(head_refusal_size_title1)
        ## 内容框
        head_refusal_size_line = QLineEdit()
        head_refusal_size_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        head_refusal_size_line.setPlaceholderText("默认200字符长度")
        head_refusal_size_line.setStyleSheet(line_edit_style_sheet())
        head_refusal_size_line.setValidator(self.int_validator)
        if self.out_conf.head_refusal_size:
            head_refusal_size_line.setText(str(self.out_conf.head_refusal_size))
        head_refusal_size_line.textChanged.connect(lambda : self.refusal_head_size_clicked(head_refusal_size_line))
        head_refusal_size_layout.addWidget(head_refusal_size_line)
        ## 标题2
        head_refusal_size_title2 = QLabel("（流式输出内容达到该阈值后进行伦理检验，判断本次输出是否已被安全规则拒绝）")
        head_refusal_size_title2.setStyleSheet(label_style_sheet())
        head_refusal_size_layout.addWidget(head_refusal_size_title2)


    def onomatopoeia_threshold_clicked(self, line: DoubleLineEdit):
        if line.text():
            self.out_conf.onomatopoeia_threshold = float(line.text())
        else:
            self.out_conf.onomatopoeia_threshold = 0.90

    def onomatopoeia_layout(self):
        """拟声词配置"""

        # 标题
        onomatopoeia_title = QLabel("拟声词")
        onomatopoeia_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(onomatopoeia_title)
        # 配置框
        ## 布局配置
        onomatopoeia_threshold_layout = QHBoxLayout()
        onomatopoeia_threshold_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(onomatopoeia_threshold_layout)
        ## 标题1
        onomatopoeia_threshold_title1 = QLabel("拟声词相似度：")
        onomatopoeia_threshold_title1.setStyleSheet(label_style_sheet())
        onomatopoeia_threshold_layout.addWidget(onomatopoeia_threshold_title1)
        ## 内容框
        onomatopoeia_threshold_line = DoubleLineEdit(0.75, 1, 2)
        onomatopoeia_threshold_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        onomatopoeia_threshold_line.setPlaceholderText("默认0.9，范围0.75～1.0")
        onomatopoeia_threshold_line.setStyleSheet(line_edit_style_sheet())
        if self.out_conf.onomatopoeia_threshold:
            onomatopoeia_threshold_line.setText(str(self.out_conf.onomatopoeia_threshold))
        onomatopoeia_threshold_line.textChanged.connect(lambda : self.onomatopoeia_threshold_clicked(onomatopoeia_threshold_line))
        onomatopoeia_threshold_layout.addWidget(onomatopoeia_threshold_line)
        ## 标题2
        onomatopoeia_threshold_title2 = QLabel("（输出内容行的拟声词占比比例，若判断为拟声词不会进行重复检验，直接追加内容尾部）")
        onomatopoeia_threshold_title2.setStyleSheet(label_style_sheet())
        onomatopoeia_threshold_layout.addWidget(onomatopoeia_threshold_title2)

    def repetition_win_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.repetition_windows_size = int(line.text())
        else:
            self.out_conf.repetition_windows_size = 150

    def repetition_threshold_clicked(self, line: DoubleLineEdit):
        if line.text():
            self.out_conf.repetition_windows_threshold = float(line.text())
        else:
            self.out_conf.repetition_windows_threshold = 0.95

    def repetition_max_num_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.repetition_max_num = int(line.text())
        else:
            self.out_conf.repetition_max_num = 15

    def repetition_check_num_clicked(self, line: QLineEdit):
        if line.text():
            self.out_conf.repetition_check_num = int(line.text())
        else:
            self.out_conf.repetition_check_num = 5

    def repetition_layout(self):
        """重复输出配置"""

        # 标题
        repetition_title = QLabel("重复内容")
        repetition_title.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        self.layout().addWidget(repetition_title)
        # 配置框
        ## 窗口配置
        repetition_win_layout = QHBoxLayout()
        repetition_win_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(repetition_win_layout)
        ## 标题1
        repetition_win_title1 = QLabel("滑动窗口长度：")
        repetition_win_title1.setStyleSheet(label_style_sheet())
        repetition_win_layout.addWidget(repetition_win_title1)
        ## 内容框
        repetition_win_line = QLineEdit()
        repetition_win_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        repetition_win_line.setPlaceholderText("默认150行内容")
        repetition_win_line.setStyleSheet(line_edit_style_sheet())
        repetition_win_line.setValidator(self.int_validator)
        if self.out_conf.repetition_windows_size:
            repetition_win_line.setText(str(self.out_conf.repetition_windows_size))
        repetition_win_line.textChanged.connect(lambda : self.repetition_win_clicked(repetition_win_line))
        repetition_win_layout.addWidget(repetition_win_line)
        ## 标题2
        repetition_win_title2 = QLabel("（对已经输出的内容进行重复检验。如：窗口长度为10，输出第15行时会对第14行、第13行、...、第5行内容检验是否重复了）")
        repetition_win_title2.setStyleSheet(label_style_sheet())
        repetition_win_layout.addWidget(repetition_win_title2)

        ## 相似度配置
        repetition_threshold_layout = QHBoxLayout()
        repetition_threshold_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(repetition_threshold_layout)
        ## 标题1
        repetition_threshold_title1 = QLabel("相似程度阈值：")
        repetition_threshold_title1.setStyleSheet(label_style_sheet())
        repetition_threshold_layout.addWidget(repetition_threshold_title1)
        ## 内容框
        repetition_threshold_line = DoubleLineEdit(0.75, 1, 2)
        repetition_threshold_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        repetition_threshold_line.setPlaceholderText("默认0.95，范围0.75~1.0")
        repetition_threshold_line.setStyleSheet(line_edit_style_sheet())
        if self.out_conf.repetition_windows_threshold:
            repetition_threshold_line.setText(str(self.out_conf.repetition_windows_threshold))
        repetition_threshold_line.textChanged.connect(lambda : self.repetition_threshold_clicked(repetition_threshold_line))
        repetition_threshold_layout.addWidget(repetition_threshold_line)
        ## 标题2
        repetition_threshold_title2 = QLabel("（输出内容与前面输出内容的相似度判断。默认0.95即可）")
        repetition_threshold_title2.setStyleSheet(label_style_sheet())
        repetition_threshold_layout.addWidget(repetition_threshold_title2)

        ## 最大重复次数
        repetition_max_num_layout = QHBoxLayout()
        repetition_max_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(repetition_max_num_layout)
        ## 标题1
        repetition_max_num_title1 = QLabel("最大重复次数：")
        repetition_max_num_title1.setStyleSheet(label_style_sheet())
        repetition_max_num_layout.addWidget(repetition_max_num_title1)
        ## 内容框
        repetition_max_num_line = QLineEdit()
        repetition_max_num_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        repetition_max_num_line.setPlaceholderText("默认15次")
        repetition_max_num_line.setStyleSheet(line_edit_style_sheet())
        repetition_max_num_line.setValidator(self.int_validator)
        if self.out_conf.repetition_max_num:
            repetition_max_num_line.setText(str(self.out_conf.repetition_max_num))
        repetition_max_num_line.textChanged.connect(lambda : self.repetition_max_num_clicked(repetition_max_num_line))
        repetition_max_num_layout.addWidget(repetition_max_num_line)
        ## 标题2
        repetition_max_num_title2 = QLabel("（重复次数达到最大次数后本次输出失败。疑似上下文丢失，需要重新生成）")
        repetition_max_num_title2.setStyleSheet(label_style_sheet())
        repetition_max_num_layout.addWidget(repetition_max_num_title2)

        ## 重复整理阈值
        repetition_check_num_layout = QHBoxLayout()
        repetition_check_num_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(repetition_check_num_layout)
        ## 标题1
        repetition_check_num_title1 = QLabel("重复整理阈值：")
        repetition_check_num_title1.setStyleSheet(label_style_sheet())
        repetition_check_num_layout.addWidget(repetition_check_num_title1)
        ## 内容框
        repetition_check_num_line = QLineEdit()
        repetition_check_num_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        repetition_check_num_line.setPlaceholderText("默认5次")
        repetition_check_num_line.setStyleSheet(line_edit_style_sheet())
        repetition_check_num_line.setValidator(self.int_validator)
        if self.out_conf.repetition_check_num:
            repetition_check_num_line.setText(str(self.out_conf.repetition_check_num))
        repetition_check_num_line.textChanged.connect(lambda : self.repetition_check_num_clicked(repetition_check_num_line))
        repetition_check_num_layout.addWidget(repetition_check_num_line)
        ## 标题2
        repetition_check_num_title2 = QLabel("（重复次数达到该阈值时，输出验证完毕后会进行重复内容整理）")
        repetition_check_num_title2.setStyleSheet(label_style_sheet())
        repetition_check_num_layout.addWidget(repetition_check_num_title2)
