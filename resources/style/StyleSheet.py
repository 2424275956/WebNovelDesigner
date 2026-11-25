
"""按钮样式"""
def button_style_sheet(color='white', back_color='#3498db'):
    return f"""
                QPushButton {{
                    background-color: {back_color}; 
                    color: {color}; 
                    border-radius: 6px; 
                    border: none; 
                    font-weight: bold;
                }}
                QPushButton:hover {{ 
                    background-color: #2980b9; 
                }}
            """

def choose_button_style_sheet():
    return f"""
         QPushButton {{
            border: none;
            background-color: transparent;
            font-size: 14px;
            color: #666;
            font-weight: bold;
            padding: 10px;
        }}
        QPushButton:checked {{
            color: #3498db;
            background-color: #f0f8ff;
            border-top: 3px solid #3498db;
        }}
        QPushButton:hover {{
            background-color: #f9f9f9;
            border-radius: 10px;
        }}
        QToolTip {{
            color: #000000;              /* 字体颜色：黑色 */
            background-color: #FFFFE0;   /* 背景颜色：浅黄色 */
            border: 1px solid #CCCCCC;   /* 边框 */
            border-radius: 4px;          /* 圆角 */
            font-size: 12px;
            font-weight: normal;
            padding: 4px 8px;
            opacity: 200;                /* 透明度 (100-255) */
        }}
    """

"""标题样式"""
def title_style_sheet(color='black', font_size = 16):
    return f"font-size: {font_size}px; font-weight: bold; color: {color};"

"""QLabel样式"""
def label_style_sheet(color="black", font_size=16):
    return f"""
        QLabel {{
            background: transparent;
            border: none;   
            padding: 2px;              /* 增加内边距让效果更明显 */
            font-size: {font_size}px;
            color: {color};
        }}
    """

"""输入框样式"""
def line_edit_style_sheet(font_size= 18, color = '#2c3e50', back_color='white'):
    return f"""
                QLineEdit {{
                        font-size: {font_size}px;
                        font-weight: bold;
                        color: {color};
                        border: 2px solid #bdc3c7;
                        border-radius: 5px;
                        padding: 5px;
                        background-color: {back_color};
                    }}
                QLineEdit:focus {{
                    border: 2px solid #3498db;
                }}
                QPlainTextEdit {{
                    color: {color};                /* 文字颜色 */
                    background-color: {back_color};     /* 深色背景，避免纯黑刺眼 */
                    border: 1px solid #444;        /* 边框可选 */
                    padding: 8px;                  /* 内边距提升可读性 */
                    font-size: 14px;               /* 字体大小 */
                }}
                QPlainTextEdit:focus {{
                    border-color: #007acc;         /* 聚焦时边框高亮 */
                }}
            """

def list_widget_style_sheet():
    return """
            /* 1. 【关键】去除 QListWidget 自身的边框和内边距 */
            /* 如果不加这个，控件外围会有一圈默认的灰/黑线，导致红线无法贴合 */
            QListWidget {
                border: none; 
                background-color: #2B2B2B; /* 与你的黑色背景保持一致 */
                outline: 0px;              /* 去除点击时的外层焦点框 */
                padding: 0px;              /* 确保内容填满容器 */
            }
        
            /* 2. 默认状态：列表项样式 */
            QListWidget::item {
                padding: 8px 10px;         /* 增加上下内边距，让文字不拥挤 */
                border-bottom: 1px solid #444; /* 分隔线颜色调暗，适应深色背景 */
                color: #FFFFFF;            /* 默认文字颜色 */
                border: none;              /* 确保项本身没有边框 */
            }
        
            /* 3. 鼠标悬停状态（可选） */
            QListWidget::item:hover {
                background-color: #3A3A3A; /* 悬停时稍微变亮 */
            }
        
            /* 4. 【关键】选中且获得焦点时（艳红背景） */
            /* active 表示窗口当前是激活状态 */
            QListWidget::item:selected:active {
                background-color: #FF0000; 
                color: white;
                border: none;              /* 再次强调去除边框 */
            }
        
            /* 5. 【关键】选中但失去焦点时（深红色背景） */
            /* !active 表示用户点击了窗口外部，窗口变灰时的状态 */
            QListWidget::item:selected:!active {
                background-color: #CC0000; 
                color: white;
                border: none;
            }
        
            /* 6. 【关键】去除选中项周围的虚线框 */
            /* 这行代码对于深色 UI 非常重要，否则会有个难看的点状框 */
            QListWidget::item:focus {
                outline: 0px;
                border: 0px;
            }
        """

def combo_box_style_sheet():
    return """
            /* ================= 1. 下拉框主体 ================= */
            QComboBox {
                background-color: #2D3436;     /* 深色背景 */
                color: #FFFFFF;                /* 白色文字 */
                border: 1px solid #3D4447;     /* 默认边框 */
                border-radius: 4px;            /* 圆角 */
                padding: 4px 10px;             /* 内边距 */
                min-width: 150px;              /* 最小宽度 */
            }

            /* 鼠标悬浮、聚焦、展开时的状态 */
            QComboBox:hover, QComboBox:focus, QComboBox:on {
                border: 1px solid #3498DB;     /* 悬浮/展开时边框变蓝 */
                background-color: #353D3F;     /* 背景稍微提亮 */
            }

            /* 禁用状态 */
            QComboBox:disabled {
                background-color: #1A1E1F;
                color: #7F8C8D;
                border: 1px solid #2D3436;
            }

            /* ================= 2. 下拉按钮 ================= */
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 25px;                   /* 按钮区域宽度 */
                border-left: 1px solid #3D4447;/* 左侧分割线 */
                border-top-right-radius: 4px;  /* 适配主体圆角 */
                border-bottom-right-radius: 4px;
            }

            QComboBox::drop-down:hover {
                background-color: #3D4447;     /* 鼠标悬浮在按钮上时提亮 */
            }

            /* 下拉箭头（使用 CSS 绘制纯白色倒三角） */
            QComboBox::down-arrow {
                /* 如果你没有图片，这里使用 CSS 技巧画一个白色小三角形 */
                width: 0;
                height: 0;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 5px solid #FFFFFF;
                margin-right: 8px;
            }
            QComboBox::down-arrow:disabled {
                border-top-color: #7F8C8D;
            }

            /* ================= 3. 下拉列表（弹出框） ================= */
            /* 这是最容易变白的部分，必须强制设置深色 */
            QComboBox QAbstractItemView {
                background-color: #2D3436;
                color: #FFFFFF;
                border: 1px solid #3498DB;     /* 弹出层边框变蓝，提升辨识度 */
                border-radius: 4px;
                outline: none;                 /* 去除虚线框 */
            
                /* 重要：设置下拉列表的选中状态颜色 */
                selection-background-color: #3498DB;
                selection-color: #FFFFFF;
            }

            /* 下拉列表里的每一项 */
            QComboBox QAbstractItemView::item {
                min-height: 30px;
                padding-left: 10px;
                border: none;
            }

            /* 鼠标悬浮在列表项上时 */
            QComboBox QAbstractItemView::item:hover {
                background-color: #3D4447;
            }

            /* 已经被选中的项（如果要区分 hover 和 selected） */
            QComboBox QAbstractItemView::item:selected {
                background-color: #3498DB;
                color: #FFFFFF;
            }
    """