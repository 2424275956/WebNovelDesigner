from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QFrame, QHBoxLayout, QComboBox, QPushButton

from enums.ChapterEnum import ChapterPoint
from enums.ModelInfoEnum import ModelIsThinkingEnum, ModelThinkingEffortEnum, ModelIsEnableEnum
from pojo.bo.view_page import ProjectModelPageBO
from resources.style.StyleSheet import label_style_sheet, line_edit_style_sheet, combo_box_style_sheet, \
    button_style_sheet
from sqlite.ModelDB import query_all_model
from sqlite.ProjectModelConfDB import query_model_conf_by_project_id, insert_model_conf, update_model_conf
from utils.DoubleLineEdit import DoubleLineEdit


class ModelConfDialog(QDialog):
    """自定义模型配置框"""

    def __init__(self, project_id, parent=None):
        super().__init__(parent)

        self.setWindowTitle("模型配置")
        # 窗口大小
        self.resize(1000, 800)
        # 查询全部模型配置
        self.all_model = query_all_model()
        # 查询配置
        model_conf = query_model_conf_by_project_id(project_id)
        self.model_conf = ProjectModelPageBO.sqliteToChapter(model_conf)
        # 项目ID
        self.project_id = project_id
        # ui处理
        self.setup_ui()


    def setup_ui(self):
        """配置UI"""

        model = self.model_conf

        # 整体布局
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setLayout(layout)

        # 角色档案分析
        role_label = QLabel("角色档案分析")
        role_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(role_label)
        # 模型布局
        role_layout = self.common_point_layout(model.role_model_id, model.role_is_thinking, model.role_thinking_effort, model.role_thinking_budget, ChapterPoint.ROLE_ANALYSIS.value)
        layout.addLayout(role_layout)
        # 分割线
        frame1 = QFrame()
        frame1.setFrameShape(QFrame.Shape.HLine)
        frame1.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame1)

        # 章节流程控制
        process_label = QLabel("章节流程控制")
        process_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(process_label)
        # 模型布局
        process_layout = self.common_point_layout(model.process_model_id, model.process_is_thinking, model.process_thinking_effort, model.process_thinking_budget, ChapterPoint.PROCESS_CHOOSES.value)
        layout.addLayout(process_layout)
        # 分割线
        frame2 = QFrame()
        frame2.setFrameShape(QFrame.Shape.HLine)
        frame2.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame2)

        # 原文场景分析
        original_scene_label = QLabel("原文场景分析")
        original_scene_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(original_scene_label)
        # 模型布局
        original_scene_layout = self.common_point_layout(model.original_scene_model_id, model.original_scene_is_thinking, model.original_scene_thinking_effort, model.original_scene_thinking_budget, ChapterPoint.ORIGINAL_SCENE.value)
        layout.addLayout(original_scene_layout)
        # 分割线
        frame3 = QFrame()
        frame3.setFrameShape(QFrame.Shape.HLine)
        frame3.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame3)

        # 原文剧情改写
        original_framework_label = QLabel("原文剧情改写")
        original_framework_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(original_framework_label)
        # 模型布局
        original_framework_layout = self.common_point_layout(model.original_framework_model_id, model.original_framework_is_thinking, model.original_framework_thinking_effort, model.original_framework_thinking_budget, ChapterPoint.ORIGINAL_FRAMEWORK.value)
        layout.addLayout(original_framework_layout)
        # 分割线
        frame4 = QFrame()
        frame4.setFrameShape(QFrame.Shape.HLine)
        frame4.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame4)

        # 番外场景分析
        extra_scene_label = QLabel("番外场景分析")
        extra_scene_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(extra_scene_label)
        # 模型布局
        extra_scene_layout = self.common_point_layout(model.extra_scene_model_id, model.extra_scene_is_thinking, model.extra_scene_thinking_effort, model.extra_scene_thinking_budget, ChapterPoint.EXTRA_SCENE.value)
        layout.addLayout(extra_scene_layout)
        # 分割线
        frame5 = QFrame()
        frame5.setFrameShape(QFrame.Shape.HLine)
        frame5.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame5)

        # 番外剧情撰写
        extra_framework_label = QLabel("番外剧情撰写")
        extra_framework_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(extra_framework_label)
        # 模型布局
        extra_framework_layout = self.common_point_layout(model.extra_framework_model_id, model.extra_framework_is_thinking, model.extra_framework_thinking_effort, model.extra_framework_thinking_budget, ChapterPoint.EXTRA_FRAMEWORK.value)
        layout.addLayout(extra_framework_layout)
        # 分割线
        frame6 = QFrame()
        frame6.setFrameShape(QFrame.Shape.HLine)
        frame6.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame6)

        # 重复内容整理
        repetition_label = QLabel("重复内容整理")
        repetition_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(repetition_label)
        # 模型布局
        repetition_layout = self.common_point_layout(model.repetition_model_id, model.repetition_is_thinking, model.repetition_thinking_effort, model.repetition_thinking_budget, ChapterPoint.REPETITION_ORGANIZE.value)
        layout.addLayout(repetition_layout)
        # 分割线
        frame7 = QFrame()
        frame7.setFrameShape(QFrame.Shape.HLine)
        frame7.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame7)

        # 章节内容润色
        polish_label = QLabel("章节内容润色")
        polish_label.setStyleSheet(label_style_sheet(color="#1F618D", font_size=24))
        layout.addWidget(polish_label)
        # 模型布局
        polish_layout = self.common_point_layout(model.polish_model_id, model.polish_is_thinking, model.polish_thinking_effort, model.polish_thinking_budget, ChapterPoint.POLISH_CONTENT.value)
        layout.addLayout(polish_layout)
        # 是否启用章节内容润色
        polish_enable_layout = QHBoxLayout()
        polish_enable_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        layout.addLayout(polish_enable_layout)
        ## 标题
        polish_enable_title = QLabel("是否启用：")
        polish_enable_title.setStyleSheet(label_style_sheet())
        polish_enable_layout.addWidget(polish_enable_title)
        ## 选择框
        polish_enable_combo = QComboBox()
        polish_enable_combo.addItem("开启润色", ModelIsEnableEnum.IS_ENABLE.value)
        polish_enable_combo.addItem("关闭润色", ModelIsEnableEnum.NO_ENABLE.value)
        polish_enable_combo.setStyleSheet(combo_box_style_sheet())
        if self.model_conf.polish_is_enable:
            index = polish_enable_combo.findData(self.model_conf.polish_is_enable)
            polish_enable_combo.setCurrentIndex(index)
        else:
            polish_enable_combo.setCurrentIndex(-1)
            polish_enable_combo.setPlaceholderText("请选择...")
        polish_enable_combo.textActivated.connect(lambda text: self.is_enable_combo_clicked(polish_enable_combo))
        polish_enable_layout.addWidget(polish_enable_combo)
        # 分割线
        frame8 = QFrame()
        frame8.setFrameShape(QFrame.Shape.HLine)
        frame8.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(frame8)

        # 按钮布局
        model_btn_layout = QHBoxLayout()
        model_btn_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        layout.addLayout(model_btn_layout)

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
        save_btn.clicked.connect(self.save_model_conf)
        model_btn_layout.addWidget(save_btn)



    def save_model_conf(self):
        """保存最新配置"""
        # 判断是否存在配置ID
        if self.model_conf.id is None:
            insert_model_conf(self.project_id, self.model_conf)
        else:
            update_model_conf(self.model_conf)
        self.accept()

    def model_combo_clicked(self, model_combo: QComboBox, chapter_point):
        """模型选择触发"""

        if ChapterPoint.ROLE_ANALYSIS.value == chapter_point:
            self.model_conf.role_model_id = model_combo.currentData()
        elif ChapterPoint.PROCESS_CHOOSES.value == chapter_point:
            self.model_conf.process_model_id = model_combo.currentData()
        elif ChapterPoint.ORIGINAL_SCENE.value == chapter_point:
            self.model_conf.original_scene_model_id = model_combo.currentData()
        elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.model_conf.original_framework_model_id = model_combo.currentData()
        elif ChapterPoint.EXTRA_SCENE.value == chapter_point:
            self.model_conf.extra_scene_model_id = model_combo.currentData()
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.model_conf.extra_framework_model_id = model_combo.currentData()
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.model_conf.repetition_model_id = model_combo.currentData()
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.model_conf.polish_model_id = model_combo.currentData()

    def is_enable_combo_clicked(self, is_enable_combo: QComboBox):
        """是否开启章节内容润色"""

        enable_data = is_enable_combo.currentData()
        if ModelIsEnableEnum.IS_ENABLE.value == enable_data:
            self.model_conf.polish_is_enable = enable_data
        elif ModelIsEnableEnum.NO_ENABLE.value == enable_data:
            self.model_conf.polish_is_enable = enable_data

    def is_thinking_combo_clicked(self, is_thinking_combo: QComboBox, chapter_point):
        """是否思考触发"""

        if ChapterPoint.ROLE_ANALYSIS.value == chapter_point:
            self.model_conf.role_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.PROCESS_CHOOSES.value == chapter_point:
            self.model_conf.process_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.ORIGINAL_SCENE.value == chapter_point:
            self.model_conf.original_scene_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.model_conf.original_framework_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.EXTRA_SCENE.value == chapter_point:
            self.model_conf.extra_scene_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.model_conf.extra_framework_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.model_conf.repetition_is_thinking = is_thinking_combo.currentData()
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.model_conf.polish_is_thinking = is_thinking_combo.currentData()

    def thinking_effort_combo_clicked(self, thinking_effort_combo: QComboBox, chapter_point):
        """思考强度触发"""

        if ChapterPoint.ROLE_ANALYSIS.value == chapter_point:
            self.model_conf.role_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.PROCESS_CHOOSES.value == chapter_point:
            self.model_conf.process_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.ORIGINAL_SCENE.value == chapter_point:
            self.model_conf.original_scene_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.model_conf.original_framework_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.EXTRA_SCENE.value == chapter_point:
            self.model_conf.extra_scene_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.model_conf.extra_framework_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.model_conf.repetition_thinking_effort = thinking_effort_combo.currentData()
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.model_conf.polish_thinking_effort = thinking_effort_combo.currentData()

    def thinking_budget_line_clicked(self, thinking_budget_line: DoubleLineEdit, chapter_point):
        """思考预算触发"""
        budget = 4001
        if thinking_budget_line.text():
            budget = int(thinking_budget_line.text())

        # 设置预算
        if ChapterPoint.ROLE_ANALYSIS.value == chapter_point:
            self.model_conf.role_thinking_budget = budget
        elif ChapterPoint.PROCESS_CHOOSES.value == chapter_point:
            self.model_conf.process_thinking_budget = budget
        elif ChapterPoint.ORIGINAL_SCENE.value == chapter_point:
            self.model_conf.original_scene_thinking_budget = budget
        elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.model_conf.original_framework_thinking_budget = budget
        elif ChapterPoint.EXTRA_SCENE.value == chapter_point:
            self.model_conf.extra_scene_thinking_budget = budget
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.model_conf.extra_framework_thinking_budget = budget
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.model_conf.repetition_thinking_budget = budget
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.model_conf.polish_thinking_budget = budget


    def common_point_layout(self, model_id, is_thinking, thinking_effort, thinking_budget, chapter_point):
        # 模型配置布局1
        conf_layout = QHBoxLayout()
        conf_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        ## 模型选择
        ### 标题
        model_title = QLabel("模型选择：")
        model_title.setStyleSheet(label_style_sheet())
        conf_layout.addWidget(model_title)
        ### 选择框
        model_combo = QComboBox()
        for model in self.all_model:
            model_combo.addItem(model['name'], model['id'])
        model_combo.setFixedSize(200, 30)
        model_combo.setStyleSheet(combo_box_style_sheet())
        if model_id:
            tool1_model_index = model_combo.findData(model_id)
            model_combo.setCurrentIndex(tool1_model_index)
        else:
            model_combo.setCurrentIndex(-1)
            model_combo.setPlaceholderText("请选择...")
        model_combo.textActivated.connect(lambda text : self.model_combo_clicked(model_combo, chapter_point))
        conf_layout.addWidget(model_combo)
        ## 是否开启思考
        ### 标题
        is_thinking_title = QLabel("是否思考：")
        is_thinking_title.setStyleSheet(label_style_sheet())
        conf_layout.addWidget(is_thinking_title)
        ### 选择框
        is_thinking_combo = QComboBox()
        is_thinking_combo.addItem("开启思考", ModelIsThinkingEnum.IS_THINKING.value)
        is_thinking_combo.addItem("关闭思考", ModelIsThinkingEnum.NO_THINKING.value)
        is_thinking_combo.setStyleSheet(combo_box_style_sheet())
        if is_thinking:
            index = is_thinking_combo.findData(is_thinking)
            is_thinking_combo.setCurrentIndex(index)
        else:
            is_thinking_combo.setCurrentIndex(-1)
            is_thinking_combo.setPlaceholderText("请选择...")
        is_thinking_combo.textActivated.connect(lambda text: self.is_thinking_combo_clicked(is_thinking_combo, chapter_point))
        conf_layout.addWidget(is_thinking_combo)

        ## 思考级别
        ### 标题
        thinking_effort_title = QLabel("思考强度：")
        thinking_effort_title.setStyleSheet(label_style_sheet())
        conf_layout.addWidget(thinking_effort_title)
        ### 选择框
        thinking_effort_combo = QComboBox()
        thinking_effort_combo.addItem("最低强度(Low)", ModelThinkingEffortEnum.LOW.value)
        thinking_effort_combo.addItem("中等强度(Medium)", ModelThinkingEffortEnum.MEDIUM.value)
        thinking_effort_combo.addItem("高等强度(High)", ModelThinkingEffortEnum.HIGH.value)
        thinking_effort_combo.addItem("较高强度(xHigh)", ModelThinkingEffortEnum.XHIGH.value)
        thinking_effort_combo.addItem("最高强度(Max)", ModelThinkingEffortEnum.MAX.value)
        thinking_effort_combo.setStyleSheet(combo_box_style_sheet())
        if thinking_effort:
            index = thinking_effort_combo.findData(thinking_effort)
            thinking_effort_combo.setCurrentIndex(index)
        else:
            thinking_effort_combo.setCurrentIndex(-1)
            thinking_effort_combo.setPlaceholderText("请选择...")
        thinking_effort_combo.textActivated.connect(lambda text: self.thinking_effort_combo_clicked(thinking_effort_combo, chapter_point))
        conf_layout.addWidget(thinking_effort_combo)
        ## 思考预算
        ### 标题
        thinking_budget_title = QLabel("思考预算：")
        thinking_budget_title.setStyleSheet(label_style_sheet())
        conf_layout.addWidget(thinking_budget_title)
        ### 编辑框
        thinking_budget_line = DoubleLineEdit(0, 50001, 0)
        thinking_budget_line.setStyleSheet(line_edit_style_sheet())
        thinking_budget_line.setPlaceholderText("思考深度预算：0～50001")
        thinking_budget_line.setFixedSize(220, 40)
        if thinking_budget is not None:
            thinking_budget_line.setText(str(thinking_budget))
        thinking_budget_line.textChanged.connect(lambda text: self.thinking_budget_line_clicked(thinking_budget_line, chapter_point))
        conf_layout.addWidget(thinking_budget_line)

        return conf_layout

