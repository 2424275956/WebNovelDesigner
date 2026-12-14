from pojo.bo.polish.PolishTransmit import Transmit
from pojo.table import Chapter
from sqlite.SqliteDB import SqliteDB
from utils.PolishBridge import PolishBridge

transmit = Transmit()
transmit.project_id = 52
bridge = PolishBridge()
transmit.project_bridge = bridge

while True:
    chapter_list = SqliteDB.query_execute_batch("SELECT * FROM chapter WHERE status = 3 and project_id = ? and sort > ? ORDER BY sort LIMIT 1", (transmit.project_id, transmit.chapter_sort))
    if chapter_list is None or len(chapter_list) <= 0:
        break
    transmit.chapter_model = Chapter.sqliteToChapter(chapter_list[0])
    transmit.chapter_sort = transmit.chapter_model.sort

    if "Let" in transmit.chapter_model.new_content:
        print(transmit.chapter_model.title)
