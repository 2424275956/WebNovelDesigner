import os
from pathlib import Path
from typing import Literal

from overgraph import OverGraph

from utils.paths import user_data_path


class OverGraphManager:
    _instance = None
    _db = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init_db(self, project_id):
        if self._db is None:
            # db文件地址
            db_path = user_data_path(f"resources/db/overGraph_{project_id}.db")

            # 检测文件是否存在
            db_exists = os.path.exists(db_path)
            print(str(db_path))
            # 不存在创建目录
            if not db_exists:
                # 未连接数据库时执行
                Path(db_path).parent.mkdir(parents=True, exist_ok=True)  # 创建数据库文件所需的目录结构，如果已存在则不创建

            self._db = OverGraph.open(str(db_path), edge_uniqueness=True, dense_vector_dimension=1792)

            # 判断 role_model 节点的索引状态
            self.role_model_check_index()

            # 判断 role_pronoun 节点的索引状态
            self.role_pronoun_check_index()

            # 判断 RELATION 边的索引状态
            self.relation_edge_check_index()

        return self._db

    def get_over_graph_db(self, project_id):
        if self._db is None:
            return self.init_db(project_id)
        return self._db

    def close(self):
        if self._db:
            self._db.close()
            self._db = None

    def relation_edge_check_index(self):
        """RELATION边的索引检查"""
        # 名称索引
        self.upsert_edge_index("RELATION", "equality", [{"source": "property", "key": "name"}])

    def upsert_edge_index(self, label: str, kind: Literal["equality", "range"], fields: list):
        """边的索引校验"""
        found, ready, info = self.get_edge_index_status(label, kind, fields)
        if not found:
            self._db.ensure_edge_property_index(label, {"kind": kind, "fields": fields})

    def role_pronoun_check_index(self):
        """role_pronoun索引检查"""
        # 名称索引
        self.upsert_node_index("role_pronoun", "equality", [{"source": "property", "key": "name"}])
        self.upsert_node_index("role_pronoun", "equality", [{"source": "property", "key": "real_name"}])

    def role_model_check_index(self):
        """role_model索引检查"""
        # 名称索引
        self.upsert_node_index("role_model", "equality", [{"source": "property", "key": "name"}])

    def upsert_node_index(self, label: str, kind: Literal["equality", "range"], fields: list):
        """节点的索引校验"""
        found, ready, info = self.get_node_index_status(label, kind, fields)
        if not found:
            """创建新的索引"""
            self._db.ensure_node_property_index(label, {"kind": kind, "fields": fields})

    def get_node_index_status(self, label: str, kind: str, fields: list):
        """
        在索引列表中查找匹配的声明。
        返回 (found: bool, ready: bool, info: NodePropertyIndexInfo | None)
        """
        for idx in self._db.list_node_property_indexes():
            # 1. 按 label 过滤
            if idx.label != label:
                continue
            # 2. 按 kind 过滤
            if idx.kind != kind:
                continue
            # 3. 按字段列表精确匹配（顺序敏感，因为复合索引有左前缀语义）
            if idx.fields == fields:
                return True, idx.state == "ready", idx

        return False, False, None

    def get_edge_index_status(self, label: str, kind: str, fields: list):
        """边列表查看匹配的声明"""
        for idx in self._db.list_edge_property_indexes():
            # 1. 按 label 过滤
            if idx.label != label:
                continue
            # 2. 按 kind 过滤
            if idx.kind != kind:
                continue
            # 3. 按字段列表精确匹配（顺序敏感，因为复合索引有左前缀语义）
            if idx.fields == fields:
                return True, idx.state == "ready", idx
        return False, False, None