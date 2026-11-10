import json
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QFrame, QPushButton, \
    QLineEdit, QMessageBox, QFileDialog

from config.GlobalMap import APP_STATE, APP_PROJECT_CHAPTER_MAP
from pojo.entity import ProjectEntity
from pojo.entity.ProjectEntity import Project
from resources.style.StyleSheet import line_edit_style_sheet, button_style_sheet, label_style_sheet
from sqlite.ChapterDB import count_all_chapter_num, count_success_chapter_num, query_all_polish_chapter
from sqlite.ProjectDB import edit_project_role_model_id, edit_project_relation_model_id, edit_project_process_model_id, \
    edit_project_scene_model_id, \
    edit_project_extra_scene_model_id, edit_project_framework_model_id, edit_project_extra_framework_model_id, \
    edit_project_polish_model_id, query_project_by_id, edit_project_status, edit_project_male_lead, edit_project_heroine
from sqlite.PromptDB import query_prompt_template
from utils.ClearLayoutRecursive import clear_layout
from windows.GlobalWindowsContext import GLOBAL_WIN_CONTEXT
from windows.project import ProjectReviewDomain
from windows.project import ProjectStartPolish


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

def update_project_role_id(self, combo, text):
    """更新索引"""
    role_model_id = combo.currentData()
    if role_model_id:
        edit_project_role_model_id(role_model_id, self.project_info['id'])


def update_project_relation_id(self, combo, text):
    """更新索引"""
    relation_model_id = combo.currentData()
    if relation_model_id:
        edit_project_relation_model_id(relation_model_id, self.project_info['id'])

def update_project_process_id(self, combo, text):
    """更新索引"""
    process_id = combo.currentData()
    if process_id:
        edit_project_process_model_id(process_id, self.project_info['id'])

def update_project_scene_id(self, combo, text):
    """更新索引"""
    scene_model_id = combo.currentData()
    if scene_model_id:
        edit_project_scene_model_id(scene_model_id, self.project_info['id'])

def update_project_extra_scene_id(self, combo, text):
    """更新索引"""
    extra_scene_id = combo.currentData()
    if extra_scene_id:
        edit_project_extra_scene_model_id(extra_scene_id, self.project_info['id'])

def update_project_framework_id(self, combo, text):
    """更新索引"""
    framework_model_id = combo.currentData()
    if framework_model_id:
        edit_project_framework_model_id(framework_model_id, self.project_info['id'])

def update_project_extra_framework_id(self, combo, text):
    """更新索引"""
    extra_framework_id = combo.currentData()
    if extra_framework_id:
        edit_project_extra_framework_model_id(extra_framework_id, self.project_info['id'])

def update_project_polish_id(self, combo, text):
    """更新索引"""
    polish_model_id = combo.currentData()
    if polish_model_id:
        edit_project_polish_model_id(polish_model_id, self.project_info['id'])


def polist_page(self, project_id):
    """
    项目润色页面
    """

    # 存在数据则销毁
    if self.project_win_layout:
        clear_layout(self.project_win_layout)

    win_dict = {}
    if project_id in GLOBAL_WIN_CONTEXT:
        win_dict = GLOBAL_WIN_CONTEXT[project_id]
    else:
        # 项目查询
        project_info = query_project_by_id(project_id)
        if project_info is None:
            # 查询为空
            project_none = QLabel("无项目信息")
            self.project_win_layout.addWidget(project_none)
            return

        GLOBAL_WIN_CONTEXT[project_id] = win_dict
        win_dict['chapter_info'] = None
        win_dict['chapter_list_choose_id'] = None
        win_dict['project'] = ProjectEntity.sqliteToChapter(project_info)

    """项目页面布局"""
    project_layout = QHBoxLayout()
    project_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    self.project_win_layout.addLayout(project_layout)
    win_dict['project_layout'] = project_layout

    """最左侧布局"""
    col1_layout = QVBoxLayout()
    col1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    project_layout.addLayout(col1_layout)

    # 项目标题
    col1_layout.addWidget(ProjectReviewDomain.project_name(win_dict))
    # 项目状态
    col1_layout.addLayout(ProjectReviewDomain.project_status(win_dict))
    # 分割线
    frame1 = QFrame()
    frame1.setFrameShape(QFrame.Shape.HLine)
    frame1.setFrameShadow(QFrame.Shadow.Sunken)
    project_layout.addWidget(frame1)
    # 章节统计信息
    col1_layout.addLayout(ProjectReviewDomain.project_chapter_count(win_dict))
    # 章节列表
    col1_layout.addWidget(ProjectReviewDomain.project_chapter_list(win_dict))

    """插入分割线"""
    frame2 = QFrame()
    frame2.setFrameShape(QFrame.Shape.VLine)
    frame2.setFrameShadow(QFrame.Shadow.Sunken)
    project_layout.addWidget(frame2)

    """右侧布局"""
    col2_layout = QVBoxLayout()
    col2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    project_layout.addLayout(col2_layout)

    """右侧第一行"""
    right_row1_layout = QHBoxLayout()
    right_row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    col2_layout.addLayout(right_row1_layout)

    # 第一个文本框内容
    right_row1_layout.addLayout(ProjectReviewDomain.one_text_edit(win_dict))
    # 第二个文本框内容
    right_row1_layout.addLayout(ProjectReviewDomain.two_text_edit(win_dict))

    """插入分割线"""
    frame3 = QFrame()
    frame3.setFrameShape(QFrame.Shape.HLine)
    frame3.setFrameShadow(QFrame.Shadow.Sunken)
    col2_layout.addWidget(frame3)

    """右侧第二行"""
    right_row2_layout = QHBoxLayout()
    right_row2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    col2_layout.addLayout(right_row2_layout)

    # 日志内容
    right_row2_layout.addLayout(ProjectReviewDomain.project_log_edit(win_dict))
    # 分割线
    frame4 = QFrame()
    frame4.setFrameShape(QFrame.Shape.VLine)
    frame4.setFrameShadow(QFrame.Shadow.Sunken)
    right_row2_layout.addWidget(frame4)
    # 配置区域
    conf_layout = QVBoxLayout()
    conf_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    right_row2_layout.addLayout(conf_layout)
    ## 提示词选择
    conf_layout.addLayout(ProjectReviewDomain.project_choose_prompt(win_dict))
    ## 滑动窗口before
    conf_layout.addLayout(ProjectReviewDomain.slide_before_num(self, win_dict))
    ## 滑动窗口after
    conf_layout.addLayout(ProjectReviewDomain.slide_after_num(self, win_dict))
    ## 番外插入
    conf_layout.addLayout(ProjectReviewDomain.extra_insert_num(self, win_dict))

    # 分割线
    frame5 = QFrame()
    frame5.setFrameShape(QFrame.Shape.HLine)
    frame5.setFrameShadow(QFrame.Shadow.Sunken)
    conf_layout.addWidget(frame5)

    """底部区域"""
    start_stop_layout = QHBoxLayout()
    start_stop_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    conf_layout.addLayout(start_stop_layout)

    project: Project = win_dict['project']
    """男主角团队"""
    man_layout = QVBoxLayout()
    man_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    start_stop_layout.addLayout(man_layout)
    # 男主角团队-标题
    man_title = QLabel("男主角团队")
    man_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    man_title.setStyleSheet(label_style_sheet())
    man_layout.addWidget(man_title)
    # 男主角团队-输入框
    man_edit = QLineEdit()
    man_edit.setText(project.male_lead)
    man_edit.setFixedSize(220, 40)
    man_edit.setStyleSheet(line_edit_style_sheet())
    man_edit.setAlignment(Qt.AlignmentFlag.AlignLeft)
    man_edit.textChanged.connect(lambda : update_project_male_lead(self, man_edit))
    man_layout.addWidget(man_edit)

    """女主角团队"""
    women_layout = QVBoxLayout()
    women_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    start_stop_layout.addLayout(women_layout)
    # 女主角团队-标题
    women_title = QLabel("女主角团队")
    women_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    women_title.setStyleSheet(label_style_sheet())
    women_layout.addWidget(women_title)
    # 女主角团队-输入框
    women_edit = QLineEdit()
    women_edit.setText(project.heroine)
    women_edit.setFixedSize(220, 40)
    women_edit.setStyleSheet(line_edit_style_sheet())
    women_edit.setAlignment(Qt.AlignmentFlag.AlignLeft)
    women_edit.textChanged.connect(lambda : update_project_heroine(self, women_edit))
    women_layout.addWidget(women_edit)

    # 弹开
    start_stop_layout.addStretch()
    # 按钮
    self.start_stop_btn = QPushButton()
    self.start_stop_btn.setFixedSize(80, 80)
    self.start_stop_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
    self.start_stop_btn.clicked.connect(lambda : start_stop_clicked(self,
                                                                    man_edit,
                                                                    women_edit))
    start_stop_layout.addWidget(self.start_stop_btn)
    """开始按钮控制"""
    project_status = APP_STATE.get(project_id)
    if 1 == project_status:
        self.start_stop_btn.setText("开始")
        self.start_stop_btn.setEnabled(True)
    elif 2 == project_status:
        self.start_stop_btn.setText("停止")
        self.start_stop_btn.setEnabled(True)
        self.start_stop_btn.setStyleSheet(button_style_sheet(back_color='#FF0000'))
    else:
        self.start_stop_btn.setText("导出")
        self.start_stop_btn.setEnabled(True)

    """可选框初始化"""
    disable_enable_prompt_model_conf(project.id,
                                     self.prompt_combo,
                                     man_edit,
                                     women_edit)

def start_stop_clicked(self,
                       man_edit,
                       women_edit):
    # 获取状态
    old_project_status = APP_STATE.get(self.project_info['id'])
    if 1 == old_project_status:
        APP_STATE[self.project_info['id']] = 2
    elif 2 == old_project_status:
        APP_STATE[self.project_info['id']] = 1
    else:
        # 导出文件
        all_num = count_all_chapter_num(self.project_info['id'])
        success_num = count_success_chapter_num(self.project_info['id'])
        if success_num[0] >= all_num[0]:
            project_txt = ""
            all_chapter = query_all_polish_chapter(self.project_info['id'])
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
                file_path = os.path.join(folder_path, f"{self.project_info['title']}_{self.project_info['author']}.txt")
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
            edit_project_status(self.project_info['id'], 2)
            APP_STATE[self.project_info['id']] = 2

    # 处理操作
    if not ProjectStartPolish.start(self):
        APP_STATE[self.project_info['id']] = old_project_status
        return False

    # 获取状态
    if 1 == old_project_status:
        self.start_stop_btn.setText("停止")
        self.start_stop_btn.setStyleSheet(button_style_sheet(back_color='#FF0000'))
    elif 2 == old_project_status:
        self.start_stop_btn.setText("开始")
        self.start_stop_btn.setStyleSheet(button_style_sheet(back_color='#00C853'))
        # 删除全局
        del APP_PROJECT_CHAPTER_MAP[self.project_info['id']]

    # 更新按钮状态
    disable_enable_prompt_model_conf(self.project_info['id'],
                                     self.prompt_combo,
                                     man_edit,
                                     women_edit)
    return True



def disable_enable_prompt_model_conf(project_id,
                                     prompt_combo,
                                     man_edit,
                                     women_edit):
    # 获取状态
    project_status = APP_STATE.get(project_id)
    if 1 == project_status:
        # 可选
        prompt_combo.setEnabled(True)
        man_edit.setEnabled(True)
        women_edit.setEnabled(True)
    else:
        # 不可选
        prompt_combo.setEnabled(False)
        man_edit.setEnabled(False)
        women_edit.setEnabled(False)
