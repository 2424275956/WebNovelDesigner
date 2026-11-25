from PySide6.QtWidgets import QApplication

from config.GlobalProjectPageContext import get_project_page


def clear_layout(layout):
    """递归清除布局中的所有控件"""
    if layout is None:
        return

    """先清除子布局"""
    while True:
        item = layout.takeAt(0)

        if item is None:
            break

        """如果是子布局，递归清除"""
        sub_layout = item.layout()
        if sub_layout:
            clear_layout(sub_layout)
            """销毁子布局本身"""
            sub_layout.deleteLater()
        elif item.widget():
            widget = item.widget()
            """解除父子关系，防止隐藏残留"""
            widget.setParent(None)
            """安排异步销毁，释放内存"""
            widget.deleteLater()
        else:
            del item

    """立即生效"""
    QApplication.processEvents()

def remove_all_from_layout(layout, project_id):
    """仅把元素从布局中剥离，不删除控件"""
    if layout is not None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                # 断开与布局的父子关系，控件会变成游离的独立窗口隐藏起来
                widget.setParent(None)
            elif item.layout() is not None:
                pass

    if project_id is not None:
        project_page = get_project_page(project_id)
        project_page.frame.hide()
        project_page.frame1.hide()
        project_page.frame3.hide()
        project_page.frame4.hide()
        project_page.frame6.hide()
        project_page.chapter_title.hide()
        project_page.chapter_list.hide()
        project_page.project_name.hide()
        project_page.project_status_color.hide()
        project_page.project_status_title.hide()
        project_page.all_chapter_count.hide()
        project_page.success_chapter_count.hide()
        project_page.fail_chapter_count.hide()
        project_page.wait_chapter_count.hide()
        project_page.expansion_chapter_count.hide()
        project_page.text_title.hide()
        project_page.stream_title.hide()
        project_page.text_combo_box.hide()
        project_page.text_context.hide()
        project_page.stream_context.hide()
        project_page.log_context.hide()
        project_page.log_title.hide()
        project_page.log_clear_btn.hide()
        project_page.prompt_title.hide()
        project_page.prompt_combo_box.hide()
        project_page.project_polish_btn.hide()
        project_page.project_out_btn.hide()
        project_page.start_stop_btn.hide()
        project_page.project_model_btn.hide()