import json as std_json
import os

from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QListWidget, \
    QListWidgetItem, QDialog, QPlainTextEdit, QScrollArea, QLineEdit, QFileDialog, QMessageBox, QButtonGroup, \
    QApplication

from config.GlobalProjectPageContext import get_prompt_page
from enums import PromptEnum
from pojo.bo.view_page.PromptPageBO import PromptSceneBO, PromptPageBO
from resources.style.StyleSheet import button_style_sheet, title_style_sheet, line_edit_style_sheet, \
    list_widget_style_sheet, choose_button_style_sheet, label_style_sheet
from sqlite.PromptDB import query_prompt_template, remove_prompt, import_prompt_template, save_prompt_info, \
    query_all_prompt
from utils.ClearLayoutRecursive import clear_layout
from windows.prompt.InsertPrompt import InsertModel


def on_item_clicked(self, item: QListWidgetItem):
    """触发事件"""

    model = item.data(Qt.ItemDataRole.UserRole)
    # 设置配置ID
    self.prompt_id = model['id']
    prompt_page_info(self, model)

def prompt_page_review_info(prompt_id, point_type):
    """提示词处理"""

    # 系统提示词
    system = query_prompt_template(prompt_id, point_type, PromptEnum.PromptPoint.SYSTEM.value)
    res_system = ""
    if system:
        res_system = system[0]['context']
    # 用户提示词
    user = query_prompt_template(prompt_id, point_type, PromptEnum.PromptPoint.USER.value)
    res_user = ""
    if user:
        res_user = user[0]['context']
    return res_system, res_user

def prompt_scene_review_info(prompt_id, point_type):
    """提示词场景规则"""

    scene_list = query_prompt_template(prompt_id, point_type, PromptEnum.PromptPoint.SCENE.value)
    res_list = []
    if scene_list and len(scene_list) > 0:
        for scene in scene_list:
            item = PromptSceneBO()
            item.scene_name = scene['scene_name']
            item.scene_identify = scene['scene_identify']
            item.scene_rule = scene['context']
            res_list.append(item)
    return res_list

"""页面信息"""
def prompt_page_info(self, model):
    prompt_id = model['id']
    prompt_page = get_prompt_page(prompt_id)
    if prompt_page.is_data_none:
        """提示词为空"""
        prompt_page.is_data_none = False
        prompt_page.name = model['name']

        # 按钮组控制
        self.prompt_btn_group = QButtonGroup(self)
        self.prompt_btn_group.addButton(self.process_prompt_btn, PromptEnum.PromptType.PROCESS.value)
        self.prompt_btn_group.addButton(self.original_scene_btn, PromptEnum.PromptType.ORIGINAL_SCENE.value)
        self.prompt_btn_group.addButton(self.original_framework_btn, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value)
        self.prompt_btn_group.addButton(self.extra_scene_btn, PromptEnum.PromptType.EXTRA_SCENE.value)
        self.prompt_btn_group.addButton(self.extra_framework_btn, PromptEnum.PromptType.EXTRA_FRAMEWORK.value)
        self.prompt_btn_group.addButton(self.repetition_btn, PromptEnum.PromptType.REPETITION.value)
        self.prompt_btn_group.addButton(self.polish_btn, PromptEnum.PromptType.POLISH.value)

        # 获取章节流程控制提示词
        prompt_page.process_system, prompt_page.process_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.PROCESS.value)
        prompt_page.original_scene_system, prompt_page.original_scene_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.ORIGINAL_SCENE.value)
        prompt_page.original_framework_system, prompt_page.original_framework_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value)
        prompt_page.extra_scene_system, prompt_page.extra_scene_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.EXTRA_SCENE.value)
        prompt_page.extra_framework_system, prompt_page.extra_framework_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.EXTRA_FRAMEWORK.value)
        prompt_page.repetition_system, prompt_page.repetition_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.REPETITION.value)
        prompt_page.polish_system, prompt_page.polish_user = prompt_page_review_info(prompt_id, PromptEnum.PromptType.POLISH.value)

        # 获取章节场景分析规则
        prompt_page.original_scene_list = prompt_scene_review_info(prompt_id, PromptEnum.PromptType.ORIGINAL_SCENE.value)
        prompt_page.extra_scene_list = prompt_scene_review_info(prompt_id, PromptEnum.PromptType.EXTRA_SCENE.value)

    # 标题
    self.conf_page_model_name.setText(prompt_page.name)

    # 提示词处理
    prompt_btn_clicked(self, prompt_page.this_point_btn)

    # 清空场景提示词
    self.scene_prompt_list.clear()
    # 渲染
    review_scene_prompt_list(self.scene_prompt_list, prompt_page.original_scene_list)
    # 清空场景提示词
    self.extra_scene_prompt_list.clear()
    # 渲染
    review_scene_prompt_list(self.extra_scene_prompt_list, prompt_page.extra_scene_list)

"""删除提示词模版"""
def delete_prompt(self):
    remove_prompt(self.prompt_id)
    # 渲染左侧列表
    self.all_prompt = review_prompt_list(self.prompt_list)
    if len(self.all_prompt) > 0:
        self.prompt_id = self.all_prompt[0]['id']
        self.prompt_list.setCurrentRow(0)
        prompt_page_info(self, self.all_prompt[0])

"""导入配置校验"""
def import_prompt_check(self, rules, msg):
    if len(rules) <= 0:
        QMessageBox.warning(self, "错误", msg)
        return False
    return True

"""导入配置"""
def import_prompt(self):
    """使用文件对话框选择文件"""
    file_path, _ = QFileDialog.getOpenFileName(
        self,
        "选择文件",
        "",
        "文本文件 (*.json)"
    )
    if file_path:
        with open(file_path, "r", encoding="utf-8") as file:
            json_data = std_json.load(file)
            # 长度校验
            if len(json_data) <= 0:
                QMessageBox.warning(self, "错误", "❌ json数据解析为空")
                return False
            # 名称
            if not import_prompt_check(self, json_data.get('name', ""), "❌ 提示词模版名称为空"):
                return False
            req_bo = PromptPageBO()
            req_bo.name = json_data.get("name", "")
            req_bo.process_system = json_data.get('process_system', "")
            req_bo.process_user = json_data.get('process_user', "")
            req_bo.original_scene_system = json_data.get('original_scene_system', "")
            req_bo.original_scene_user = json_data.get('original_scene_user', "")
            original_scene_list = json_data.get('original_scene_list', [])
            if original_scene_list and len(original_scene_list) > 0:
                for item in original_scene_list:
                    req_bo.original_scene_list.append(PromptSceneBO(scene_name=item.get('scene_name', ""), scene_identify=item.get('scene_identify', ""), scene_rule=item.get('scene_rule', "")))
            req_bo.original_framework_system = json_data.get('original_framework_system', "")
            req_bo.original_framework_user = json_data.get('original_framework_user', "")
            req_bo.extra_scene_system = json_data.get('extra_scene_system', "")
            req_bo.extra_scene_user = json_data.get('extra_scene_user', "")
            extra_scene_list = json_data.get('extra_scene_list', [])
            if extra_scene_list and len(extra_scene_list) > 0:
                for item in extra_scene_list:
                    req_bo.extra_scene_list.append(PromptSceneBO(scene_name=item.get('scene_name', ""), scene_identify=item.get('scene_identify', ""), scene_rule=item.get('scene_rule', "")))
            req_bo.extra_framework_system = json_data.get('extra_framework_system', "")
            req_bo.extra_framework_user = json_data.get('extra_framework_user', "")
            req_bo.repetition_system = json_data.get('repetition_system', "")
            req_bo.repetition_user = json_data.get('repetition_user', "")
            req_bo.polish_system = json_data.get('polish_system', "")
            req_bo.polish_user = json_data.get('polish_user', "")
            # 保存
            import_prompt_template(req_bo)
            # 渲染左侧列表
            self.all_prompt = review_prompt_list(self.prompt_list)
            QMessageBox.warning(self, "错误", f"✅ 导入模版成功")
            return True
    else:
        QMessageBox.warning(self, "错误", f"❌ 未获取到文件地址")
        return False

def save_prompt_conf(self):
    """保存模版"""

    # 模版ID
    if self.prompt_id is None:
        QMessageBox.warning(self, "错误", f"❌ 未选择提示词模版")
        return False
    # 对象判断
    prompt_page = get_prompt_page(self.prompt_id)
    if prompt_page is None:
        QMessageBox.warning(self, "错误", f"❌ 未获取到提示词信息")
        return False
    save_prompt_info(prompt_page, self.prompt_id)
    # 提示词模版名称修改
    if str_exits_check(prompt_page.name):
        for index in range(self.prompt_list.count()):
            item = self.prompt_list.item(index)

            # 2. 取出绑定的数据（假设你在 addItem 时用 Qt.UserRole 存了 ID）
            item_data = item.data(Qt.ItemDataRole.UserRole)

            # 3. 进行对比
            if item_data['id'] == self.prompt_id:
                # 4. 获取该 Item 上挂载的自定义 QWidget 容器
                custom_widget = self.prompt_list.itemWidget(item)
                if custom_widget:
                    # 5. 通过 objectName 在这个容器内部寻找特定的子控件
                    status_label = custom_widget.findChild(QLabel, "prompt_name")
                    if status_label:
                        # 6. 更新控件内容
                        status_label.setText(prompt_page.name)
                break

    QMessageBox.warning(self, "错误", f"✅ 提示词模版保存成功")
    return True


def export_prompt_check(self, prompt_id, point_type, prompt_type, title, export_json, key):
    """提示词校验"""

    prompt = query_prompt_template(prompt_id, point_type, prompt_type)
    if not prompt:
        QMessageBox.warning(self, "错误", f"❌ {title}提示词信息为空")
        return False
    if len(prompt[0]['context']) <= 0:
        QMessageBox.warning(self, "错误", f"❌ {title}提示词规则为空")
        return False
    export_json[key] = prompt[0]['context']
    return True

def str_exits_check(check_str):
    """校验是否存在"""

    if check_str is None:
        return False
    if check_str and len(check_str) > 0:
        return True
    return False

"""导出模版"""
def export_prompt(self):
    if self.prompt_id is None:
        QMessageBox.warning(self, "错误", f"❌ 提示词模版ID获取失败")
        return False
    # 对象判断
    prompt_page = get_prompt_page(self.prompt_id)
    if prompt_page is None:
        QMessageBox.warning(self, "错误", f"❌ 未获取到提示词信息")
        return False
    # export
    export_json = {}
    if str_exits_check(prompt_page.name):
        export_json['name'] = prompt_page.name
    if str_exits_check(prompt_page.process_system):
        export_json['process_system'] = prompt_page.process_system
    if str_exits_check(prompt_page.process_user):
        export_json['process_user'] = prompt_page.process_user
    if str_exits_check(prompt_page.original_scene_system):
        export_json['original_scene_system'] = prompt_page.original_scene_system
    if str_exits_check(prompt_page.original_scene_user):
        export_json['original_scene_user'] = prompt_page.original_scene_user
    if len(prompt_page.original_scene_list) > 0:
        data_list = []
        for item in prompt_page.original_scene_list:
            data_list.append({
                "scene_name": item.scene_name,
                "scene_identify": item.scene_identify,
                "scene_rule": item.scene_rule
            })
        export_json['original_scene_list'] = data_list
    if str_exits_check(prompt_page.original_framework_system):
        export_json['original_framework_system'] = prompt_page.original_framework_system
    if str_exits_check(prompt_page.original_framework_user):
        export_json['original_framework_user'] = prompt_page.original_framework_user
    if str_exits_check(prompt_page.extra_scene_system):
        export_json['extra_scene_system'] = prompt_page.extra_scene_system
    if str_exits_check(prompt_page.extra_scene_user):
        export_json['extra_scene_user'] = prompt_page.extra_scene_user
    if len(prompt_page.extra_scene_list) > 0:
        data_list = []
        for item in prompt_page.extra_scene_list:
            data_list.append({
                "scene_name": item.scene_name,
                "scene_identify": item.scene_identify,
                "scene_rule": item.scene_rule
            })
        export_json['extra_scene_list'] = data_list
    if str_exits_check(prompt_page.extra_framework_system):
        export_json['extra_framework_system'] = prompt_page.extra_framework_system
    if str_exits_check(prompt_page.extra_framework_user):
        export_json['extra_framework_user'] = prompt_page.extra_framework_user
    if str_exits_check(prompt_page.repetition_system):
        export_json['repetition_system'] = prompt_page.repetition_system
    if str_exits_check(prompt_page.repetition_user):
        export_json['repetition_user'] = prompt_page.repetition_user
    if str_exits_check(prompt_page.polish_system):
        export_json['polish_system'] = prompt_page.polish_system
    if str_exits_check(prompt_page.polish_user):
        export_json['polish_user'] = prompt_page.polish_user
    # 弹出文件夹选择对话框，让用户选择保存位置
    folder_path = QFileDialog.getExistingDirectory(self, "请选择导出文件夹")
    # 4. 检查用户是否选择了文件夹（防止用户直接点击取消）
    if folder_path:
        # 拼接完整的文件路径
        file_path = os.path.join(folder_path, f"{prompt_page.name}.json")

        # 5. 将数据写入 JSON 文件
        try:
            with open(file_path, "w", encoding="utf-8") as file:
                # indent=4 用于格式化输出，ensure_ascii=False 用于正确保存中文
                std_json.dump(export_json, file, indent=4, ensure_ascii=False)
            QMessageBox.warning(self, "错误", f"✅ 文件导出成功")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"❌ 导出失败")
            print(f"导出失败: {e}")
            return False
    return True


"""提示词窗口"""
def prompt_open_windows(self):
    # 中心部件
    central_widget = QWidget()

    # 垂直布局
    self.prompt_win_layout = QVBoxLayout(central_widget)
    self.prompt_win_layout.setContentsMargins(20, 20, 20, 20)
    self.prompt_win_layout.setSpacing(5)
    # 默认值定义
    self.prompt_id = None

    # 页面渲染
    review_page(self)

    return central_widget

def show_insert_dialog(self):
    dialog = InsertModel(self)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        review_prompt_list(self.prompt_list)

def button_group_parse(prompt_btn_group, prompt_type: int):
    """按钮组处理"""

    """遍历组内所有按钮，取消非当前按钮的选中状态"""
    for btn in prompt_btn_group.buttons():
        if prompt_btn_group.id(btn) != prompt_type:
            btn.setChecked(False)

    # 设置当前按钮为选中状态
    current_btn = prompt_btn_group.button(prompt_type)
    current_btn.setChecked(True)

def prompt_btn_clicked(self, prompt_type: int):
    """章节流程控制按钮触发"""
    prompt_page = get_prompt_page(self.prompt_id)
    prompt_page.this_point_btn = prompt_type
    # 提示词处理
    if PromptEnum.PromptType.PROCESS.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.process_system)
        self.global_user_prompt.setPlainText(prompt_page.process_user)
        self.original_scene_container.hide()
        self.extra_scene_container.hide()
    elif PromptEnum.PromptType.ORIGINAL_SCENE.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.original_scene_system)
        self.global_user_prompt.setPlainText(prompt_page.original_scene_user)
        self.original_scene_container.show()
        self.extra_scene_container.hide()
    elif PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.original_framework_system)
        self.global_user_prompt.setPlainText(prompt_page.original_framework_user)
        self.original_scene_container.hide()
        self.extra_scene_container.hide()
    elif PromptEnum.PromptType.EXTRA_SCENE.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.extra_scene_system)
        self.global_user_prompt.setPlainText(prompt_page.extra_scene_user)
        self.original_scene_container.hide()
        self.extra_scene_container.show()
    elif PromptEnum.PromptType.EXTRA_FRAMEWORK.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.extra_framework_system)
        self.global_user_prompt.setPlainText(prompt_page.extra_framework_user)
        self.original_scene_container.hide()
        self.extra_scene_container.hide()
    elif PromptEnum.PromptType.REPETITION.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.repetition_system)
        self.global_user_prompt.setPlainText(prompt_page.repetition_user)
        self.original_scene_container.hide()
        self.extra_scene_container.hide()
    elif PromptEnum.PromptType.POLISH.value == prompt_type:
        self.global_system_prompt.setPlainText(prompt_page.polish_system)
        self.global_user_prompt.setPlainText(prompt_page.polish_user)
        self.original_scene_container.hide()
        self.extra_scene_container.hide()
    # 文本框扩容
    auto_plain_size(self.global_system_prompt, self.global_system_prompt.document().documentLayout().documentSize(), get_visual_line_count(self.global_system_prompt))
    auto_plain_size(self.global_user_prompt, self.global_user_prompt.document().documentLayout().documentSize(), get_visual_line_count(self.global_user_prompt))
    # 按钮组处理
    button_group_parse(self.prompt_btn_group, prompt_type)
    # 回到顶部
    self.scroll_area.verticalScrollBar().setValue(0)

def prompt_name_clicked(prompt_id, scene_name: QLineEdit):
    """更新提示词名称"""

    prompt_page = get_prompt_page(prompt_id)
    if prompt_page:
        prompt_page.name = scene_name.text()

"""页面渲染"""
def review_page(self):
    # 存在数据则销毁
    if self.prompt_win_layout:
        clear_layout(self.prompt_win_layout)

    # 顶部标题栏
    header_layout = QHBoxLayout()
    header_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    # 文案
    title_label = QLabel("提示词配置")
    title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
    header_layout.addWidget(title_label)

    # 弹到另一端
    header_layout.addStretch()

    # 新模型按钮
    insert_model_btn = QPushButton("+ 新建模版")
    # 按钮大小
    insert_model_btn.setFixedSize(120, 40)
    # 按钮样式
    insert_model_btn.setStyleSheet(button_style_sheet())
    # 按钮触发函数
    insert_model_btn.clicked.connect(lambda: show_insert_dialog(self))
    header_layout.addWidget(insert_model_btn)

    # 新增导入按钮
    import_model_btn = QPushButton("⏫导入模版")
    # 按钮大小
    import_model_btn.setFixedSize(120, 40)
    # 按钮样式
    import_model_btn.setStyleSheet(button_style_sheet())
    # 按钮触发函数
    import_model_btn.clicked.connect(lambda: import_prompt(self))
    header_layout.addWidget(import_model_btn)

    # 加入主架构
    self.prompt_win_layout.addLayout(header_layout)

    # 插入水平分割线
    hqf = QFrame()
    hqf.setFrameShape(QFrame.Shape.HLine)
    hqf.setFrameShadow(QFrame.Shadow.Sunken)
    self.prompt_win_layout.addWidget(hqf)

    # 下部分内容
    self.model_lower_layout = QHBoxLayout()
    self.model_lower_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    # 左侧列表创建
    self.prompt_list = QListWidget()
    self.prompt_list.setContentsMargins(10, 10, 10, 10)
    # 设置大小
    self.prompt_list.setFixedWidth(200)
    self.prompt_list.setItemAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
    self.prompt_list.setStyleSheet(list_widget_style_sheet())
    self.prompt_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    # 渲染列表
    self.all_prompt = review_prompt_list(self.prompt_list)
    self.prompt_list.itemClicked.connect(lambda item: on_item_clicked(self, item))
    # 设置prompt_id
    if self.all_prompt and len(self.all_prompt) > 0:
        model = self.all_prompt[0]
        self.prompt_id = model['id']
    # 配置不为空
    if self.prompt_list.count() > 0:
        self.prompt_list.setCurrentRow(0)
    self.model_lower_layout.addWidget(self.prompt_list)

    # 垂直分割线
    vqf = QFrame()
    vqf.setFrameShape(QFrame.Shape.VLine)
    vqf.setFrameShadow(QFrame.Shadow.Sunken)
    self.model_lower_layout.addWidget(vqf)

    # 配置页面
    self.conf_page = QVBoxLayout()
    self.conf_page.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

    # 菜单栏
    conf_page_row1 = QHBoxLayout()
    conf_page_row1.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    # 第一列
    self.conf_page_model_name = QLineEdit("-")
    self.conf_page_model_name.setAlignment(Qt.AlignmentFlag.AlignLeft)
    self.conf_page_model_name.setStyleSheet(line_edit_style_sheet())
    self.conf_page_model_name.textChanged.connect(lambda : prompt_name_clicked(self.prompt_id, self.conf_page_model_name))
    conf_page_row1.addWidget(self.conf_page_model_name)
    # 弹开
    conf_page_row1.addStretch()
    # 导出模版
    conf_page_row1_col2 = QPushButton("⏬导出模版")
    conf_page_row1_col2.setStyleSheet(button_style_sheet())
    conf_page_row1_col2.setFixedSize(100, 30)
    conf_page_row1_col2.clicked.connect(lambda : export_prompt(self))
    conf_page_row1.addWidget(conf_page_row1_col2)
    # 编辑
    conf_page_row1_col3 = QPushButton("🖊保存")
    conf_page_row1_col3.setStyleSheet(button_style_sheet())
    conf_page_row1_col3.setFixedSize(80, 30)
    conf_page_row1_col3.clicked.connect(lambda : save_prompt_conf(self))
    conf_page_row1.addWidget(conf_page_row1_col3)
    # 删除
    conf_page_row1_col4 = QPushButton("🗑️删除")
    conf_page_row1_col4.setStyleSheet(button_style_sheet())
    conf_page_row1_col4.setFixedSize(80, 30)
    conf_page_row1_col4.clicked.connect(lambda : delete_prompt(self))
    conf_page_row1.addWidget(conf_page_row1_col4)
    self.conf_page.addLayout(conf_page_row1)
    # 插入分割线
    conf_page_fream1 = QFrame()
    conf_page_fream1.setFrameShape(QFrame.Shape.HLine)
    conf_page_fream1.setFrameShadow(QFrame.Shadow.Sunken)
    self.conf_page.addWidget(conf_page_fream1)

    # 插入按钮
    self.point_prompt_btn_layout = QHBoxLayout()
    self.point_prompt_btn_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    self.conf_page.addLayout(self.point_prompt_btn_layout)

    ## 章节流程控制按钮
    self.process_prompt_btn = QPushButton("章节流程控制")
    self.process_prompt_btn.setStyleSheet(choose_button_style_sheet())
    self.process_prompt_btn.setFixedSize(200, 40)
    self.process_prompt_btn.setCheckable(True)
    self.process_prompt_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.PROCESS.value))
    self.point_prompt_btn_layout.addWidget(self.process_prompt_btn)

    ## 原文场景分析
    self.original_scene_btn = QPushButton("原文场景分析")
    self.original_scene_btn.setStyleSheet(choose_button_style_sheet())
    self.original_scene_btn.setFixedSize(200, 40)
    self.original_scene_btn.setCheckable(True)
    self.original_scene_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.ORIGINAL_SCENE.value))
    self.point_prompt_btn_layout.addWidget(self.original_scene_btn)

    ## 原文剧情改写
    self.original_framework_btn = QPushButton("原文剧情改写")
    self.original_framework_btn.setStyleSheet(choose_button_style_sheet())
    self.original_framework_btn.setFixedSize(200, 40)
    self.original_framework_btn.setCheckable(True)
    self.original_framework_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value))
    self.point_prompt_btn_layout.addWidget(self.original_framework_btn)

    ## 番外场景分析
    self.extra_scene_btn = QPushButton("番外场景分析")
    self.extra_scene_btn.setStyleSheet(choose_button_style_sheet())
    self.extra_scene_btn.setFixedSize(200, 40)
    self.extra_scene_btn.setCheckable(True)
    self.extra_scene_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.EXTRA_SCENE.value))
    self.point_prompt_btn_layout.addWidget(self.extra_scene_btn)

    ## 番外剧情撰写
    self.extra_framework_btn = QPushButton("番外剧情撰写")
    self.extra_framework_btn.setStyleSheet(choose_button_style_sheet())
    self.extra_framework_btn.setFixedSize(200, 40)
    self.extra_framework_btn.setCheckable(True)
    self.extra_framework_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.EXTRA_FRAMEWORK.value))
    self.point_prompt_btn_layout.addWidget(self.extra_framework_btn)

    ## 重复内容整理
    self.repetition_btn = QPushButton("重复内容整理")
    self.repetition_btn.setStyleSheet(choose_button_style_sheet())
    self.repetition_btn.setFixedSize(200, 40)
    self.repetition_btn.setCheckable(True)
    self.repetition_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.REPETITION.value))
    self.point_prompt_btn_layout.addWidget(self.repetition_btn)

    ## 章节内容润色
    self.polish_btn = QPushButton("章节内容润色")
    self.polish_btn.setStyleSheet(choose_button_style_sheet())
    self.polish_btn.setFixedSize(200, 40)
    self.polish_btn.setCheckable(True)
    self.polish_btn.clicked.connect(lambda : prompt_btn_clicked(self, PromptEnum.PromptType.POLISH.value))
    self.point_prompt_btn_layout.addWidget(self.polish_btn)

    # 创建滚动区域
    self.scroll_area = QScrollArea(self)
    # 【关键】允许内容自适应宽度
    self.scroll_area.setWidgetResizable(True)
    # 隐藏水平滚动条
    self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

    # 创建内容容器
    prompt_widget = QWidget()
    self.scroll_area.setWidget(prompt_widget)
    self.conf_page.addWidget(self.scroll_area)

    # 创建水平内部布局
    prompt_inner_layout = QVBoxLayout(prompt_widget)
    prompt_inner_layout.setSpacing(10)

    # 系统提示词
    self.global_system_prompt = QPlainTextEdit()
    self.global_system_prompt.setObjectName("global_system_prompt")
    prompt_text_slide(self, self.global_system_prompt, "系统提示词", prompt_inner_layout, 400)

    # 用户提示词
    self.global_user_prompt = QPlainTextEdit()
    self.global_user_prompt.setObjectName("global_user_prompt")
    prompt_text_slide(self, self.global_user_prompt, "用户提示词", prompt_inner_layout, 400)

    # 原文场景分析容器
    self.original_scene_container = QWidget()
    self.original_scene_container.hide()
    prompt_inner_layout.addWidget(self.original_scene_container)
    # 原文场景布局
    original_scene_layout = QVBoxLayout(self.original_scene_container)
    original_scene_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    # 场景提示词顶部
    original_scene_top_layout = QHBoxLayout(self.original_scene_container)
    original_scene_top_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    original_scene_layout.addLayout(original_scene_top_layout)
    # 场景提示词内容
    scene_prompt_title = QLabel("原文场景分析提示词")
    scene_prompt_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    scene_prompt_title.setStyleSheet(title_style_sheet())
    original_scene_top_layout.addWidget(scene_prompt_title)
    # 弹开
    original_scene_top_layout.addStretch()
    # 增加场景规则
    insert_scene_prompt_btn = QPushButton("+ 新增场景规则")
    insert_scene_prompt_btn.setFixedSize(120, 30)
    insert_scene_prompt_btn.setStyleSheet(button_style_sheet())
    original_scene_top_layout.addWidget(insert_scene_prompt_btn)
    # 场景提示词列表
    self.scene_prompt_list = QListWidget()
    self.scene_prompt_list.setContentsMargins(10, 10, 10, 10)
    # 设置大小
    self.scene_prompt_list.setFixedHeight(500)
    self.scene_prompt_list.setItemAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
    self.scene_prompt_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    self.scene_prompt_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    insert_scene_prompt_btn.clicked.connect(lambda : create_original_scene_prompt(self, self.scene_prompt_list))
    # 渲染列表
    original_scene_layout.addWidget(self.scene_prompt_list)

    # 番外场景分析容器
    self.extra_scene_container = QWidget()
    self.extra_scene_container.hide()
    prompt_inner_layout.addWidget(self.extra_scene_container)
    # 番外场景分析布局
    extra_scene_layout = QVBoxLayout(self.extra_scene_container)
    extra_scene_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    # 场景提示词顶部
    extra_scene_top_layout = QHBoxLayout()
    extra_scene_top_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    extra_scene_layout.addLayout(extra_scene_top_layout)
    # 场景提示词内容
    extra_scene_prompt_title = QLabel("番外场景分析提示词")
    extra_scene_prompt_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    extra_scene_prompt_title.setStyleSheet(title_style_sheet())
    extra_scene_top_layout.addWidget(extra_scene_prompt_title)
    # 弹开
    extra_scene_top_layout.addStretch()
    # 增加场景规则
    extra_insert_scene_prompt_btn = QPushButton("+ 新增场景规则")
    extra_insert_scene_prompt_btn.setFixedSize(120, 30)
    extra_insert_scene_prompt_btn.setStyleSheet(button_style_sheet())
    extra_scene_top_layout.addWidget(extra_insert_scene_prompt_btn)

    # 场景提示词列表
    self.extra_scene_prompt_list = QListWidget()
    self.extra_scene_prompt_list.setContentsMargins(10, 10, 10, 10)
    # 设置大小
    self.extra_scene_prompt_list.setFixedHeight(500)
    self.extra_scene_prompt_list.setItemAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
    self.extra_scene_prompt_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    self.extra_scene_prompt_list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    extra_insert_scene_prompt_btn.clicked.connect(lambda : create_extra_scene_prompt(self, self.extra_scene_prompt_list))
    extra_scene_layout.addWidget(self.extra_scene_prompt_list)

    # 渲染默认页面
    if self.all_prompt:
        prompt_page_info(self, self.all_prompt[0])

    # 尾部插入配置页面
    self.model_lower_layout.addLayout(self.conf_page)
    # 尾部插入
    self.prompt_win_layout.addLayout(self.model_lower_layout)

def get_visual_line_count(plain_text_edit):
    doc = plain_text_edit.document()
    total_visual_lines = 0

    # 从第一个段落开始遍历
    block = doc.firstBlock()
    while block.isValid():
        layout = block.layout()
        if layout is not None:
            # layout.lineCount() 就是该段落在屏幕上占据的行数（包含自动折行）
            total_visual_lines += max(layout.lineCount(), 1)
        else:
            total_visual_lines += 1 # 如果布局还没生成，默认算1行
        block = block.next()
    return total_visual_lines

def auto_plain_size(plain: QPlainTextEdit, new_size, row_count):
    """更新文本框高度"""
    if not new_size.isValid():
        return
    font_metrics = plain.fontMetrics()
    content_h = (font_metrics.lineSpacing() * row_count) + 100
    target = max(300, content_h)
    if abs(plain.height() - target) > 1:
        plain.setFixedHeight(target)


def prompt_text_slide(self, plain: QPlainTextEdit, title, layout, height):
    """系统提示词滑动窗口"""

    label = QLabel(f"{title},已输入：0 字符")
    label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    label.setStyleSheet(title_style_sheet())
    layout.addWidget(label)
    # 系统提示词框
    plain.setStyleSheet(line_edit_style_sheet())
    # 去除滑动条
    plain.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    plain.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    # 高度
    plain.setFixedHeight(height)
    # 自动高度
    plain.document().documentLayout().documentSizeChanged.connect(lambda : auto_plain_size(plain, plain.document().documentLayout().documentSize(), get_visual_line_count(plain)))
    plain.textChanged.connect(lambda checked=False : system_prompt_count(self.prompt_id, title, label, plain))
    layout.addWidget(plain)
    # 分割线
    fream = QFrame()
    fream.setFrameShape(QFrame.Shape.HLine)
    fream.setFrameShadow(QFrame.Shadow.Sunken)
    layout.addWidget(fream)

def create_original_scene_prompt(self, scene_prompt_list):
    """增加原文场景规则"""

    prompt_page = get_prompt_page(self.prompt_id)
    prompt_page.original_scene_list.insert(0, PromptSceneBO())
    # 清空场景提示词
    scene_prompt_list.clear()
    # 渲染
    review_scene_prompt_list(scene_prompt_list, prompt_page.original_scene_list)


"""增加场景规则"""
def create_extra_scene_prompt(self, scene_prompt_list):
    """增加番外场景规则"""

    prompt_page = get_prompt_page(self.prompt_id)
    prompt_page.extra_scene_list.insert(0, PromptSceneBO())
    # 清空场景提示词
    scene_prompt_list.clear()
    # 渲染
    review_scene_prompt_list(scene_prompt_list, prompt_page.extra_scene_list)

"""用户提示词计数"""
def system_prompt_count(prompt_id, title, prompt_title, prompt):
    # 获取文字
    text = prompt.toPlainText()
    char_count = len(text)
    prompt_title.setText(f"{title},已输入：{char_count} 字符")
    # 获取page
    prompt_page = get_prompt_page(prompt_id)
    is_system = "global_system_prompt" == prompt.objectName()
    if prompt_page.this_point_btn == PromptEnum.PromptType.PROCESS.value:
        if is_system:
            prompt_page.process_system = text
        else:
            prompt_page.process_user = text
    elif prompt_page.this_point_btn == PromptEnum.PromptType.ORIGINAL_SCENE.value:
        if is_system:
            prompt_page.original_scene_system = text
        else:
            prompt_page.original_scene_user = text
    elif prompt_page.this_point_btn == PromptEnum.PromptType.ORIGINAL_FRAMEWORK.value:
        if is_system:
            prompt_page.original_framework_system = text
        else:
            prompt_page.original_framework_user = text
    elif prompt_page.this_point_btn == PromptEnum.PromptType.EXTRA_SCENE.value:
        if is_system:
            prompt_page.extra_scene_system = text
        else:
            prompt_page.extra_scene_user = text
    elif prompt_page.this_point_btn == PromptEnum.PromptType.EXTRA_FRAMEWORK.value:
        if is_system:
            prompt_page.extra_framework_system = text
        else:
            prompt_page.extra_framework_user = text
    elif prompt_page.this_point_btn == PromptEnum.PromptType.REPETITION.value:
        if is_system:
            prompt_page.repetition_system = text
        else:
            prompt_page.repetition_user = text
    elif prompt_page.this_point_btn == PromptEnum.PromptType.POLISH.value:
        if is_system:
            prompt_page.polish_system = text
        else:
            prompt_page.polish_user = text

"""用户提示词计数"""
def user_prompt_count(self):
    # 获取文字
    text = self.user_prompt.toPlainText()
    char_count = len(text)
    self.user_prompt_title.setText(f"用户提示词（主要为改写规则）,已输入：{char_count} 字符")


"""删除卡片"""
def remove_scene_prompt(scene_prompt_list, scene_list, row_index):
    # 剔除列表对象
    scene_list.pop(row_index)

    # 清除焦点来去除卡顿
    QApplication.instance().focusWidget().clearFocus()
    # 清除已有内容
    scene_prompt_list.clear()
    # 重建
    review_scene_prompt_list(scene_prompt_list, scene_list)


def scene_name_clicked(prompt: PromptSceneBO, scene_name: QLineEdit):
    """场景名称触发"""
    prompt.scene_name = scene_name.text()

def scene_identify_clicked(prompt: PromptSceneBO, scene_identify: QPlainTextEdit):
    """场景匹配规则触发"""
    prompt.scene_identify = scene_identify.toPlainText()

def scene_rule_clicked(prompt: PromptSceneBO, rules_text: QPlainTextEdit):
    """场景改写规则触发"""
    prompt.scene_rule = rules_text.toPlainText()

def review_scene_prompt_list(model_list, scene_list: list[PromptSceneBO]):
    """场景规则渲染列表"""

    # 场景规则处理
    for row, prompt in enumerate(scene_list):
        # 创建item占位
        model_item = QListWidgetItem()
        # 设置高度（宽度由列表控制）
        model_item.setSizeHint(QSize(1190, 200))
        model_list.addItem(model_item)

        # 创建卡片
        model_frame = QFrame()
        model_frame.setFixedHeight(200)
        model_frame.setStyleSheet("""
                QFrame {
                    background-color: #2D3436;
                    border-radius: 12px;
                    border: 1px solid #3D4447;
                }
                QFrame:hover {
                    border: 1px solid #4A90D9;
                    background-color: #353D3F;
                }
            """)

        # 卡片内部布局
        frame_layout = QHBoxLayout(model_frame)
        frame_layout.setContentsMargins(10, 5, 10, 5)
        frame_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        ## 左部分
        frame_left_you = QVBoxLayout()
        frame_left_you.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        frame_layout.addLayout(frame_left_you)
        ## 左部分-第一行
        frame_left_row1_layout = QHBoxLayout()
        frame_left_row1_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        frame_left_you.addLayout(frame_left_row1_layout)
        ### 场景名称
        scene_name_title = QLabel("场景名称：")
        scene_name_title.setFixedSize(80, 30)
        scene_name_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        scene_name_title.setStyleSheet(label_style_sheet(color='white'))
        frame_left_row1_layout.addWidget(scene_name_title)
        ### 场景名称修改
        scene_name = QLineEdit()
        scene_name.setObjectName("scene_name")
        scene_name.setText(prompt.scene_name)
        scene_name.setFixedSize(300, 30)
        scene_name.setAlignment(Qt.AlignmentFlag.AlignLeft)
        scene_name.setStyleSheet(line_edit_style_sheet(15))
        scene_name.textChanged.connect(lambda checked=False, prompt_item=prompt, item=scene_name: scene_name_clicked(prompt_item, item))
        frame_left_row1_layout.addWidget(scene_name)

        ## 左部分-第二行
        frame_left_row2_layout = QHBoxLayout()
        frame_left_row2_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        frame_left_you.addLayout(frame_left_row2_layout)
        ### 识别框标题
        identify_title = QLabel("<br>".join("场景识别匹配规则"))
        identify_title.setFixedHeight(80)
        identify_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        identify_title.setStyleSheet(label_style_sheet(color='white'))
        frame_left_row2_layout.addWidget(identify_title, alignment=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        ### 识别框
        identify_text = QPlainTextEdit()
        identify_text.setObjectName("identify_text")
        identify_text.setPlainText(prompt.scene_identify)
        identify_text.setFixedSize(350, 140)
        identify_text.setStyleSheet(line_edit_style_sheet())
        identify_text.textChanged.connect(lambda checked=False, prompt_item=prompt, item=identify_text: scene_identify_clicked(prompt_item, item))
        frame_left_row2_layout.addWidget(identify_text)

        # 规则框标题
        rules_title = QLabel("<br>".join("场景改写规则"))
        rules_title.setFixedHeight(80)
        rules_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        rules_title.setStyleSheet(label_style_sheet(color='white'))
        frame_layout.addWidget(rules_title)
        # 规则框
        rules_text = QPlainTextEdit()
        rules_text.setObjectName("rules_text")
        rules_text.setPlainText(prompt.scene_rule)
        rules_text.setFixedSize(640, 180)
        rules_text.setStyleSheet(line_edit_style_sheet())
        rules_text.textChanged.connect(lambda checked=False, prompt_item=prompt, item=rules_text: scene_rule_clicked(prompt_item, item))
        frame_layout.addWidget(rules_text, alignment=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        # 右部分
        frame_right_layout = QVBoxLayout()
        frame_right_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        frame_layout.addLayout(frame_right_layout)
        # 按钮
        scene_delete = QPushButton("🗑️删除")
        scene_delete.setFixedSize(80, 30)
        scene_delete.setStyleSheet(button_style_sheet())
        scene_delete.clicked.connect(lambda checked=False, row_index=row: remove_scene_prompt(model_list, scene_list, row_index))
        frame_right_layout.addWidget(scene_delete)
        # 序号
        sort = QLabel(f"序号：{row + 1}")
        sort.setObjectName("sort")
        sort.setStyleSheet(label_style_sheet(color='white'))
        frame_right_layout.addWidget(sort)
        ## 弹开
        frame_right_layout.addStretch()

        # 将容器设置为列表项
        model_list.setItemWidget(model_item, model_frame)

    # 更新高度
    model_list.setFixedHeight(max(500, len(scene_list) * 200))


"""更新模型列表"""
def review_prompt_list(model_list):
    # 清空item
    model_list.clear()

    # 模型配置查询
    all_prompt = query_all_prompt()
    # 模型配置非空
    if all_prompt is not None:
        for index, prompt in enumerate(all_prompt):

            # 创建item占位
            model_item = QListWidgetItem()
            # 设置高度（宽度由列表控制）
            model_item.setSizeHint(QSize(200, 80))  # 高度比卡片稍高
            model_item.setData(Qt.ItemDataRole.UserRole, prompt)
            model_list.addItem(model_item)

            # 创建卡片
            model_frame = QFrame()
            model_frame.setFixedSize(200, 80)
            model_frame.setStyleSheet("""
                QFrame {
                    background-color: #000000; /* 背景改为纯黑 */
                    color: #FFFFFF;            /* 字体颜色改为白色 */
                    border: 1px solid #333333; /* 边框改为深灰，避免在黑色背景下太突兀 */
                }
                QFrame:hover {
                    background-color: #1A1A1A; /* 悬停时变为深灰色，提供视觉反馈 */
                    border: 1px solid #4A90D9; /* 保持悬停时的蓝色高亮边框 */
                }
            """)

            # 卡片内部布局
            frame_layout = QVBoxLayout(model_frame)
            frame_layout.setContentsMargins(10, 5, 10, 5)
            frame_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

            # 模型名称
            label = QLabel(prompt['name'])
            label.setObjectName("prompt_name")
            label.setStyleSheet("color: white;border: none; padding: 0; margin: 0; background: transparent;")
            frame_layout.addWidget(label)

            # 将容器设置为列表项
            model_list.setItemWidget(model_item, model_frame)

    return all_prompt
