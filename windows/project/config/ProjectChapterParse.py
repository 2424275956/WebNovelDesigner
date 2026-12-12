import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit, QFrame, QPushButton

from enums.ChapterClean import ChapterContentClean
from pojo.table import Chapter
from resources.style.StyleSheet import label_style_sheet, combo_box_style_sheet, line_edit_style_sheet, \
    button_style_sheet
from sqlite.SqliteDB import SqliteDB


class ChapterParseDialog(QDialog):
    """自定义章节清洗"""

    def __init__(self, project_id, parent=None):
        super().__init__(parent)

        self.setWindowTitle("章节内容清洗")
        # 窗口大小
        self.resize(500, 301)
        # 清洗处理方式
        self.parse_type = ChapterContentClean.FULL_MATCHING.value
        # 清洗文本
        self.clean_text = None
        # tips提示
        self.clean_type_tips = QLabel()
        self.clean_type_tips.setStyleSheet(label_style_sheet(color="grey", font_size=12))
        # 项目ID
        self.project_id = project_id
        # ui处理
        self.setup_ui()

    def setup_ui(self):
        """配置UI"""

        clean_layout = QVBoxLayout()
        clean_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setLayout(clean_layout)

        # 清洗方式
        self.clean_type_layout()

        # tips提示
        self.clean_type_tips.setText("tips：根据文本清洗（\n  原文：我是一只快乐的羊\n\n  清洗文本：快乐的\n\n  处理结果：我是一只羊\n）")
        self.layout().addWidget(self.clean_type_tips)

        # 清洗文本
        self.clean_text_layout()

        # 分割线
        frame1 = QFrame()
        frame1.setFrameShape(QFrame.Shape.HLine)
        frame1.setFrameShadow(QFrame.Shadow.Sunken)
        self.layout().addWidget(frame1)

        # 按钮布局
        model_btn_layout = QHBoxLayout()
        model_btn_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(model_btn_layout)

        # 取消按钮
        close_btn = QPushButton()
        close_btn.setFixedSize(80, 40)
        close_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
        close_btn.setText("取  消")
        close_btn.clicked.connect(self.close)
        model_btn_layout.addWidget(close_btn)

        # 弹开
        model_btn_layout.addStretch()

        # 保存按钮
        save_btn = QPushButton()
        save_btn.setFixedSize(80, 40)
        save_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
        save_btn.setText("保  存")
        save_btn.clicked.connect(self.context_clean_clicked)
        model_btn_layout.addWidget(save_btn)

    def context_clean_clicked(self):
        """数据清洗"""

        if self.clean_text is None or len(self.clean_text) < 1:
            self.accept()
            return

        sort = 0
        while True:
            chapter_list = SqliteDB.query_execute_batch("SELECT * FROM chapter WHERE project_id = ? and sort > ? ORDER BY sort LIMIT 1", (self.project_id, sort))
            if chapter_list is None or len(chapter_list) <= 0:
                break
            chapter_model = Chapter.sqliteToChapter(chapter_list[0])
            sort = chapter_model.sort
            # 判断
            if ChapterContentClean.FULL_MATCHING.value == self.parse_type:
                content = chapter_model.old_content.replace(self.clean_text, '')
                SqliteDB.execute("UPDATE chapter SET old_content = ? WHERE id = ?", (content, chapter_model.id))
            elif ChapterContentClean.REGEX_MATCHING.value == self.parse_type:
                pattern = re.compile(rf'{self.clean_text}', re.MULTILINE)
                content = pattern.sub('', chapter_model.old_content)
                SqliteDB.execute("UPDATE chapter SET old_content = ? WHERE id = ?", (content, chapter_model.id))
            elif ChapterContentClean.SPLIT_MATCHING.value == self.parse_type:
                if self.clean_text in chapter_model.old_content:
                    content = chapter_model.old_content.split(self.clean_text, 1)[0]
                    SqliteDB.execute("UPDATE chapter SET old_content = ? WHERE id = ?", (content, chapter_model.id))
        self.accept()


    def clean_text_line_clicked(self, line: QLineEdit):
        """文本处理"""

        self.clean_text = None
        if line.text():
            self.clean_text = line.text()

    def clean_text_layout(self):
        """清洗文本处理"""

        clean_text_layout = QHBoxLayout()
        clean_text_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(clean_text_layout)
        # 标题
        clean_text_title = QLabel("内容清洗文本：")
        clean_text_title.setStyleSheet(label_style_sheet())
        clean_text_layout.addWidget(clean_text_title)
        # 内容框
        clean_text_line = QLineEdit()
        clean_text_line.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        clean_text_line.setPlaceholderText("需要清洗的文本内容")
        clean_text_line.setStyleSheet(line_edit_style_sheet())
        clean_text_line.textChanged.connect(lambda : self.clean_text_line_clicked(clean_text_line))
        clean_text_layout.addWidget(clean_text_line)

    def clean_type_combo_clicked(self, clean_type_combo: QComboBox):
        """触发"""
        clean_type = clean_type_combo.currentData()
        self.parse_type = clean_type
        if ChapterContentClean.FULL_MATCHING.value == clean_type:
            self.clean_type_tips.setText("tips：根据文本清洗（\n  原文：我是一只快乐的羊\n\n  清洗文本：快乐的\n\n  处理结果：我是一只羊\n）")
            self.setFixedHeight(301)
        elif ChapterContentClean.REGEX_MATCHING.value == clean_type:
            self.clean_type_tips.setText("tips：根据正则表达式清洗（\n  原文：\n    我是一只快乐的羊\n    我是1只快乐的羊\n\n  清洗表达式：^我是\d只快乐的羊$\n\n  处理结果：我是一只快乐的羊\n）")
            self.setFixedHeight(331)
        elif ChapterContentClean.SPLIT_MATCHING.value == clean_type:
            self.clean_type_tips.setText("tips：根据文本切分（\n  原文：\n    我是一只快乐的羊\n    ---题外话---\n    我是灰太狼\n\n  分割文本：---\n\n  处理结果：我是一只快乐的羊\n）")
            self.setFixedHeight(346)

    def clean_type_layout(self):
        """清洗方式类型"""

        clean_type_layout = QHBoxLayout()
        clean_type_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.layout().addLayout(clean_type_layout)
        # 标题
        clean_type_title = QLabel("内容清洗方式：")
        clean_type_title.setStyleSheet(label_style_sheet())
        clean_type_layout.addWidget(clean_type_title)
        # 选择框
        clean_type_combo = QComboBox()
        clean_type_combo.addItem("全文匹配", ChapterContentClean.FULL_MATCHING.value)
        clean_type_combo.addItem("正则匹配", ChapterContentClean.REGEX_MATCHING.value)
        clean_type_combo.addItem("内容切割", ChapterContentClean.SPLIT_MATCHING.value)
        clean_type_combo.setFixedSize(200, 30)
        clean_type_combo.setStyleSheet(combo_box_style_sheet())
        tool1_model_index = clean_type_combo.findData(ChapterContentClean.FULL_MATCHING.value)
        if tool1_model_index:
            clean_type_combo.setCurrentIndex(tool1_model_index)
        else:
            clean_type_combo.setCurrentIndex(0)
        clean_type_combo.textActivated.connect(lambda text: self.clean_type_combo_clicked(clean_type_combo))
        clean_type_layout.addWidget(clean_type_combo)