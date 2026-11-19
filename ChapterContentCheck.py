import re

from pojo.bo.polish.PolishTransmit import Transmit
from pojo.table import Chapter
from sqlite.SqliteDB import SqliteDB
from utils.ChapterContextParseUtil import chapter_last_check, chapter_before_check, chapter_after_check
from utils.PolishBridge import PolishBridge
from windows.polish.NovelPolish import get_before_novel, get_after_novel

transmit = Transmit()
transmit.project_id = 35
transmit.polish_before_num = 3
transmit.polish_after_num = 1
bridge = PolishBridge()
transmit.project_bridge = bridge

while True:
    chapter_list = SqliteDB.query_execute_batch("SELECT * FROM chapter WHERE status = 2 and point = 310 and project_id = ? and sort > ? ORDER BY sort LIMIT 1", (transmit.project_id, transmit.chapter_sort))
    if chapter_list is None or len(chapter_list) <= 0:
        break
    transmit.chapter_model = Chapter.sqliteToChapter(chapter_list[0])
    transmit.chapter_sort = transmit.chapter_model.sort

    # 前述剧情
    get_before_novel(transmit)
    # 后续剧情
    get_after_novel(transmit)

    # 对结果进行处理
    res_str = transmit.chapter_model.new_content
    if len(res_str) > 0:
        pattern = re.compile(r'^(?:\[S\d+\]|<S\d+>|"S\d+"|\'S\d+\')\s*', re.MULTILINE)
        res_str = pattern.sub('', res_str)
    # 判断是否丢失尾部内容与包含前文
    if not chapter_last_check(res_str, transmit.chapter_model.old_content, transmit):
        print(f"last_check：{transmit.chapter_model.id}")
        # SqliteDB.execute("UPDATE chapter SET status = 2, point = 310 WHERE id = ?", (transmit.chapter_model.id,))
        continue
    # 判断结果内容是否越界到前述内容
    if chapter_before_check(res_str, transmit.chapter_model.before_content, transmit):
        print(f"before_check：{transmit.chapter_model.id}")
        # SqliteDB.execute("UPDATE chapter SET status = 2, point = 310 WHERE id = ?", (transmit.chapter_model.id,))
        continue
    # 是否越界到后续内容
    if chapter_after_check(res_str, transmit.chapter_model.after_content, transmit):
        print(f"after_check：{transmit.chapter_model.id}")
        # SqliteDB.execute("UPDATE chapter SET status = 2, point = 310 WHERE id = ?", (transmit.chapter_model.id,))
        continue
    # SqliteDB.execute("UPDATE chapter SET new_content = ?, new_len = ? WHERE id = ?", (res_str, len(res_str), transmit.chapter_model.id))
