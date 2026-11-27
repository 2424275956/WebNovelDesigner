import re

from pojo.bo.polish.PolishTransmit import Transmit
from pojo.table import Chapter
from pojo.table.Chapter import ChapterType
from sqlite.SqliteDB import SqliteDB
from utils.PolishBridge import PolishBridge

transmit = Transmit()
transmit.project_id = 39
bridge = PolishBridge()
transmit.project_bridge = bridge

while True:
    chapter_list = SqliteDB.query_execute_batch("SELECT * FROM chapter WHERE project_id = ? and sort > ? ORDER BY sort LIMIT 1", (transmit.project_id, transmit.chapter_sort))
    if chapter_list is None or len(chapter_list) <= 0:
        break
    transmit.chapter_model = Chapter.sqliteToChapter(chapter_list[0])
    transmit.chapter_sort = transmit.chapter_model.sort

    if ChapterType.ORIGINAL_POLISH.value == transmit.chapter_model.type:
        transmit.chapter_model.old_content = transmit.chapter_model.old_content.replace("你是天才，一秒记住：红甘泉:", "").replace(".bqkan8..bqkan8.", "")
        # 对结果进行处理
        SqliteDB.execute("UPDATE chapter SET old_content = ? WHERE id = ?", (transmit.chapter_model.old_content, transmit.chapter_model.id))
