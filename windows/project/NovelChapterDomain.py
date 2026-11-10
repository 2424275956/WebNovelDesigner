from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QListWidgetItem, QWidget, QHBoxLayout, QFrame, QLabel

from config.GlobalMap import APP_PROJECT_CHAPTER_MAP, APP_PROJECT_STOP_CHAPTER_MAP
from pojo.entity.ChapterEntity import ChapterBO
from enums.ChapterEnum import ChapterPoint
from resources.style.StyleSheet import label_style_sheet
from utils.StatusDot import StatusDot


def create_frame():
    """创建列表卡片"""

    model_frame = QFrame()
    model_frame.setFixedSize(230, 100)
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
    return model_frame

def create_frame_layout(model_frame):
    """创建包含格式的卡片"""

    # 卡片内部布局
    frame_layout = QHBoxLayout(model_frame)
    frame_layout.setContentsMargins(10, 5, 10, 5)
    frame_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
    return frame_layout

def create_item_container():
    """创建item容器"""

    # ===== 关键：创建一个居中容器 =====
    container = QWidget()
    container.setFixedWidth(240)  # 与列表宽度一致
    return container

def set_item_container_layout(container, model_frame):
    """创建item容器布局"""

    # 容器内部使用水平布局，让卡片居中
    container_layout = QHBoxLayout(container)
    container_layout.setContentsMargins(0, 0, 0, 0)  # 上下各10px边距
    container_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

    # 将卡片添加到容器（居中）
    container_layout.addWidget(model_frame)

    return container_layout


def create_novel_item(chapter_model):
    """创建数据Item"""

    # 创建item占位
    chapter_item = QListWidgetItem()

    # 设置高度（宽度由列表控制）
    chapter_item.setSizeHint(QSize(240, 80))  # 高度比卡片稍高
    chapter_item.setData(Qt.ItemDataRole.UserRole, chapter_model)
    return chapter_item

def review_chapter_status(chapter_model: ChapterBO, is_current_running):
    """章节状态展示"""

    # 获取项目章节ID
    if chapter_model.project_id not in APP_PROJECT_CHAPTER_MAP:
        APP_PROJECT_CHAPTER_MAP[chapter_model.project_id] = []
    chapter_ids = APP_PROJECT_CHAPTER_MAP[chapter_model.project_id]

    # 状态提示
    if chapter_model.id in APP_PROJECT_STOP_CHAPTER_MAP[chapter_model.project_id]:
        chapter_status = StatusDot("#00BFFF", size=8)
    elif is_current_running and chapter_model.id in chapter_ids:
        chapter_status = StatusDot("#FFA500", size=8)
    elif 1 == chapter_model.status:
        chapter_status = StatusDot("#9E9E9E", size=8)
    elif 2 == chapter_model.status:
        chapter_status = StatusDot("white", size=8)
    elif 3 == chapter_model.status:
        chapter_status = StatusDot("#00FF00", size=8)
    else:
        chapter_status = StatusDot("#FF0000", size=8)

    chapter_status.setObjectName("wordStatus")
    chapter_status.setFixedSize(10, 10)
    chapter_status.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    return chapter_status

def review_chapter_name(chapter_model: ChapterBO):
    """章节名称展示"""

    chapter_title = QLabel(chapter_model.title)
    chapter_title.setAlignment(Qt.AlignmentFlag.AlignLeft)
    chapter_title.setStyleSheet(label_style_sheet("white", font_size=16))
    chapter_title.setToolTip(chapter_model.title)
    return chapter_title

def review_chapter_word_count(chapter_model: ChapterBO, is_current_running):
    """章节字数状态展示"""

    # 字数
    word_count = chapter_model.old_len
    new_word_count = chapter_model.new_len

    # 获取项目章节ID
    if chapter_model.project_id not in APP_PROJECT_CHAPTER_MAP:
        APP_PROJECT_CHAPTER_MAP[chapter_model.project_id] = []
    chapter_ids = APP_PROJECT_CHAPTER_MAP[chapter_model.project_id]

    # 字数label
    word_label = QLabel(f"{word_count}字")
    if is_current_running and chapter_model.id in chapter_ids:
        if chapter_model.id in APP_PROJECT_STOP_CHAPTER_MAP[chapter_model.project_id]:
            word_label.setText(f"冻结等待中···")
        elif ChapterPoint.ROLE_ANALYSIS.value == chapter_model.point:
            word_label.setText(f"场景角色分析中···")
        elif ChapterPoint.PROCESS_CHOOSES.value == chapter_model.point:
            word_label.setText(f"流程控制判断中···")
        elif ChapterPoint.ORIGINAL_SCENE.value ==  chapter_model.point:
            word_label.setText(f"原文场景匹配中···")
        elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_model.point:
            word_label.setText(f"原文脉络改写中···")
        elif ChapterPoint.EXTRA_SCENE.value == chapter_model.point:
            word_label.setText(f"番外场景筛选中···")
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_model.point:
            word_label.setText(f"番外脉络撰写中···")
        elif ChapterPoint.POLISH_CONTENT.value == chapter_model.point:
            word_label.setText(f"脉络内容润色中···")
        elif ChapterPoint.RELATION_ANALYSIS.value == chapter_model.point:
            word_label.setText(f"更新角色档案中···")
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_model.point:
            word_label.setText(f"改写内容检测处理中...")
        else:
            word_label.setText(f"{word_count}字 -> {new_word_count}字")
    else:
        if chapter_model.id in APP_PROJECT_STOP_CHAPTER_MAP[chapter_model.project_id]:
            word_label.setText(f"冻结等待中···")
        elif chapter_model.point in [ChapterPoint.SUCCESS.value, ChapterPoint.RELATION_ANALYSIS.value]:
            word_label.setText(f"{word_count}字 -> {new_word_count}字")
    word_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
    word_label.setStyleSheet(label_style_sheet("white", font_size=12))
    word_label.setObjectName('wordObj')
    return word_label

def review_chapter_running_status(custom_widget, is_stop, chapter_model: ChapterBO):
    """重新渲染章节运行状态"""

    # 获取项目章节ID
    if chapter_model.project_id not in APP_PROJECT_CHAPTER_MAP:
        APP_PROJECT_CHAPTER_MAP[chapter_model.project_id] = []
    chapter_ids = APP_PROJECT_CHAPTER_MAP[chapter_model.project_id]
    # 判断是否存在当前章节
    if chapter_model.id not in chapter_ids:
        chapter_ids.append(chapter_model.id)
        APP_PROJECT_CHAPTER_MAP[chapter_model.project_id] = chapter_ids

    # 获取状态
    word_label = custom_widget.findChild(QLabel, "wordObj")
    # 描述展示
    word_count = chapter_model.old_len
    new_word_count = chapter_model.new_len
    if is_stop:
        word_label.setText(f"冻结等待中···")
    elif ChapterPoint.ROLE_ANALYSIS.value == chapter_model.point:
        word_label.setText(f"场景角色分析中···")
    elif ChapterPoint.PROCESS_CHOOSES.value == chapter_model.point:
        word_label.setText(f"流程控制判断中···")
    elif ChapterPoint.ORIGINAL_SCENE.value ==  chapter_model.point:
        word_label.setText(f"原文场景匹配中···")
    elif ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_model.point:
        word_label.setText(f"原文脉络改写中···")
    elif ChapterPoint.EXTRA_SCENE.value == chapter_model.point:
        word_label.setText(f"番外场景筛选中···")
    elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_model.point:
        word_label.setText(f"番外脉络撰写中···")
    elif ChapterPoint.POLISH_CONTENT.value == chapter_model.point:
        word_label.setText(f"脉络内容润色中···")
    elif ChapterPoint.RELATION_ANALYSIS.value == chapter_model.point:
        word_label.setText(f"更新角色档案中···")
    elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_model.point:
        word_label.setText(f"改写内容检测处理中...")
    else:
        word_label.setText(f"{word_count}字 -> {new_word_count}字")

        chapter_ids.remove(chapter_model.id)
        APP_PROJECT_CHAPTER_MAP[chapter_model.project_id] = chapter_ids

def review_chapter_running_word_count(custom_widget, is_stop, chapter_model: ChapterBO):
    """重新渲染章节状态展示"""

    # 状态展示
    word_status = custom_widget.findChild(StatusDot, "wordStatus")
    if is_stop:
        word_status.set_color("#00BFFF")
    elif 2 == chapter_model.status:
        word_status.set_color("#FFA500")
    elif 3 == chapter_model.status:
        word_status.set_color("#00FF00")
    elif 4 == chapter_model.status:
        word_status.set_color("#FF0000")