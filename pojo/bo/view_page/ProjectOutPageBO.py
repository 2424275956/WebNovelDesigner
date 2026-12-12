import json

from pydantic import BaseModel, ConfigDict, Field


class ProjectOutPageBO(BaseModel):
    # 核心：允许任意类型
    model_config = ConfigDict(arbitrary_types_allowed=True)

    # 配置ID
    id: int|None = Field(default=None, description="输出配置ID")

    # 流式输出配置
    ## 重复输出内容校验
    repetition_windows_size : int = Field(default=150, description="重复内容窗口长度（向前多少行内容进行校验）")
    repetition_windows_threshold : float = Field(default=0.95, description="重复内容相似度阈值（与窗口的每行内容的相似度阈值判断）")
    repetition_max_num : int = Field(default=15, description="重复内容最大重复次数")
    repetition_check_num : int = Field(default=5, description="重复内容是否需要整理阈值判断")

    ## 拟声词验证
    onomatopoeia_threshold: float = Field(default=0.90, description="拟声词相似度阈值（判断输出内容与拟声词的相似度）")

    ## 尝试次数
    max_retries : int = Field(default=3, description="流式输出最大尝试次数")

    ## 伦理拒绝
    max_refusal : int = Field(default=5, description="流式输出最大伦理拒绝次数")
    head_refusal_size : int = Field(default=200, description="流式输出头部内容伦理检测长度")

    ## 逻辑检测1
    black_hole_check1_len_size : int = Field(default=200, description="流式输出逻辑黑洞‘检测一’行内容长度")
    black_hole_check1_check_size : int = Field(default=50, description="流式输出逻辑黑洞‘检测一’尾部检测内容长度")

    ## 逻辑检测2
    black_hole_check2_len_size : int = Field(default=400, description="流式输出逻辑黑洞‘检测二’行内容长度")
    black_hole_check2_check_size : int = Field(default=100, description="流式输出逻辑黑洞‘检测二’尾部检测内容长度")

    ## 最大输出长度
    max_stream_out_len : int = Field(default=30000, description="流式输出最长输出长度配置")

    ## 英文占比校验
    original_english_threshold: float = Field(default=0.3, description="原文剧情改写输出内容英文占比阈值判断")
    extra_english_threshold: float = Field(default=0.3, description="番外剧情撰写输出内容英文占比阈值判断")
    repetition_english_threshold: float = Field(default=0.3, description="重复内容整理输出内容英文占比阈值判断")
    polish_english_threshold: float = Field(default=0.3, description="章节内容润色输出内容英文占比阈值判断")



def sqliteToChapter(row) -> ProjectOutPageBO:
    """
    SQLite查询对象转Chapter对象
    """
    if row is None:
        return ProjectOutPageBO()

    row_dict = dict(row)
    row_json = json.dumps(row_dict)
    return ProjectOutPageBO.model_validate_json(row_json)