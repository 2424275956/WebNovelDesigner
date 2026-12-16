import re
import unicodedata
from typing import Callable, Optional

from config.GlobalMap import APP_STATE
from enums.ChapterEnum import ChapterType, ChapterPoint
from enums.ProjectEnum import ProjectStatus
from pojo.bo.polish.PolishTransmit import Transmit
from pojo.bo.stream.LlmStreamResult import LlmStreamResult
from stream.LlmRejectTemplate import is_refusal
from stream.LlmStreamValidator import StreamingValidator
from utils.ChapterContextParseUtil import chapter_after_check, chapter_last_check, chapter_before_check
from utils.ChineseValid import is_valid_chinese_text


class RetryableStreamChain:
    """
    可重试的流式 LangChain 封装。
    内部处理 astream + 重复校验 + 自动重试。
    """

    def __init__(
            self,
            chain,
            validator_factory: Callable[[], StreamingValidator],
            transmit : Transmit,
            chapter_point: int,
            inputs: dict,
            on_chunk: Optional[Callable[[str, bool], None]] = None,  # 实时回调（如更新 UI）
            on_retry: Optional[Callable[[str], None]] = None  # 重试通知
    ):
        self.chain = chain
        self.validator_factory = validator_factory
        self.on_chunk = on_chunk
        self.on_retry = on_retry
        self.transmit = transmit
        if ChapterPoint.ORIGINAL_FRAMEWORK.value == chapter_point:
            self.max_english_ratio = transmit.out_conf.original_english_threshold
            self.point_old_len = max(transmit.polish_conf.original_framework_threshold_len, len(transmit.chapter_model.old_content))
        elif ChapterPoint.EXTRA_FRAMEWORK.value == chapter_point:
            self.max_english_ratio = transmit.out_conf.extra_english_threshold
            self.point_old_len = transmit.polish_conf.extra_framework_threshold_len
        elif ChapterPoint.REPETITION_ORGANIZE.value == chapter_point:
            self.max_english_ratio = transmit.out_conf.repetition_english_threshold
            if ChapterType.ORIGINAL_POLISH.value == transmit.chapter_model.type:
                self.point_old_len = max(transmit.polish_conf.repetition_threshold_len, len(transmit.chapter_model.old_content))
            else:
                self.point_old_len = transmit.polish_conf.repetition_threshold_len
        elif ChapterPoint.POLISH_CONTENT.value == chapter_point:
            self.max_english_ratio = transmit.out_conf.polish_english_threshold
            if ChapterType.ORIGINAL_POLISH.value == transmit.chapter_model.type:
                self.point_old_len = max(transmit.polish_conf.polish_threshold_len, len(transmit.chapter_model.old_content))
            else:
                self.point_old_len = transmit.polish_conf.polish_threshold_len
        # 请求参数
        self.inputs = inputs
        # 原始用户提示词
        self.original_user_prompt = inputs['user_prompt']
        self.chapter_point = chapter_point

    async def async_invoke_with_retry(self) -> LlmStreamResult:
        """
        带重试的流式调用。
        返回最终有效文本。
        """
        last_error = ""
        # 循环次数
        attempt = 1
        # 拒绝次数,超过5次循环次数+1
        refusal_num = 1
        while True:
            # 超过限制
            if attempt > self.transmit.out_conf.max_retries:
                return LlmStreamResult()
            one_out = True
            self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出开始，模型伦理拒绝次数：{refusal_num - 1}/{self.transmit.out_conf.max_refusal}")

            # 是否首次续写检测
            before_refusal_check = True

            # 重复次数（允许重复次数，后续会进行处理去重）
            # 减少重复请求次数，节省token消耗。次数限制可以保证不会无限循环推理。
            repetition_num = 0

            # 校验对象
            validator = self.validator_factory()

            # 流式对象
            a_stream = self.chain.astream(self.inputs)
            try:
                # 循环处理
                async for chunk in a_stream:
                    if ProjectStatus.WAIT.value == APP_STATE.get(self.transmit.project_id):
                        return LlmStreamResult(repetition_num=repetition_num)

                    text = chunk if isinstance(chunk, str) else str(chunk)

                    # 实时校验
                    repeat_streak, result = validator.feed(text)

                    # 判断是否重复
                    if repeat_streak > 0:
                        repetition_num += repeat_streak
                        self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，重复次数：{repetition_num}/{self.transmit.out_conf.repetition_max_num}")

                        # 若重复超过阈值，重新生成
                        if repetition_num >= self.transmit.out_conf.repetition_max_num:
                            self.user_prompt_re_create_append(f"输出内容重复次数超过阈值：{self.transmit.out_conf.repetition_max_num}次")
                            # 循环次数+1
                            attempt += 1
                            # 跳出 for chunk，进入下一次重试
                            break

                    # 模型拒绝判断
                    if before_refusal_check:
                        # 本次输出chunk内容大于0
                        if text is not None and len(text) > 0:
                            # 已输出内容大于30
                            if len(validator.total_valid_text) > self.transmit.out_conf.head_refusal_size:
                                # 是否拒绝
                                refusal, reason_str = is_refusal(validator.total_valid_text)
                                # 拒绝执行
                                if refusal:
                                    self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，模型伦理拒绝次数：{refusal_num - 1}/{self.transmit.out_conf.max_refusal}")
                                    # 拒绝次数超过阈值
                                    if refusal_num > self.transmit.out_conf.max_refusal:
                                        # 循环次数+1
                                        attempt += 1
                                        # 拒绝次数重置
                                        refusal_num = 1
                                        break
                                    else:
                                        refusal_num += 1

                                # 英文校验
                                is_valid, english_ratio = is_valid_chinese_text(validator.total_valid_text, max_english_ratio=self.max_english_ratio)
                                if not is_valid:
                                    attempt += 1
                                    self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，头部英文校验失败，英文占比：{english_ratio * 100}%")
                                    break

                                # 一次循环只校验一次
                                before_refusal_check = False


                    if result and self.on_chunk and len(result) > 0:
                        # 若内容长度超过后进行校验
                        if len(validator.buffer) > self.transmit.out_conf.black_hole_check1_len_size:
                            # 取最后字符进行校验
                            temp_result = validator.buffer[-self.transmit.out_conf.black_hole_check1_check_size:]
                            dict_temp = ''.join(dict.fromkeys(temp_result))
                            if len(dict_temp) < 10:
                                attempt += 1
                                self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，内容无限重复生成，重新生成。")
                                break

                            # 行内容超过500后进行校验是否存在标点符号
                            if len(validator.buffer) > self.transmit.out_conf.black_hole_check2_len_size:
                                # 取最后300字符
                                temp_result = validator.buffer[-self.transmit.out_conf.black_hole_check2_check_size:]
                                if not any(unicodedata.category(ch).startswith('P') for ch in temp_result):
                                    attempt += 1
                                    self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，尾部300字符不存在标点符号，疑似进入‘逻辑黑洞’，重新生成。")
                                    break

                        # 若生成长度超过3w字节，默认定义为当前处理失败
                        if (len(validator.total_valid_text) + len(validator.buffer)) > self.transmit.out_conf.max_stream_out_len:
                            attempt += 1
                            self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，内容达到3万字节长度，疑似进入‘逻辑黑洞’，重新生成。")
                            break

                        self.on_chunk(result, one_out)
                        if one_out:
                            one_out = False

                else:
                    # 正常结束，获取全部内容
                    res_str = self.get_this_text(validator)
                    # 判断文本长度是否满足
                    if len(res_str) < self.point_old_len:
                        # 是否需要拼接提示次
                        self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，阈值未达标，输出内容长度为：{len(res_str)}/{self.point_old_len}")
                        # 拼接
                        self.user_prompt_re_create_append(f"输出长度为{len(res_str)}低于阈值{self.point_old_len}")
                        attempt += 1
                        continue
                    # 对结果进行处理
                    if len(res_str) > 0:
                        pattern = re.compile(r'^(?:\[S\d+\]|<S\d+>|"S\d+"|\'S\d+\')\s*', re.MULTILINE)
                        res_str = pattern.sub('', res_str)
                    # 非润色校验
                    if not ChapterPoint.POLISH_CONTENT.value == self.chapter_point:
                        # 判断是否丢失尾部内容与包含前文
                        if ChapterType.ORIGINAL_POLISH.value == self.transmit.chapter_model.type and not chapter_last_check(res_str, self.transmit.chapter_model.old_content, self.transmit):
                            self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，输出结果丢失原文内容")
                            self.user_prompt_re_create_append("输出结果丢失原文末尾剧情内容")
                            attempt += 1
                            continue
                        # 判断结果内容是否越界到前述内容
                        if chapter_before_check(res_str, self.transmit.chapter_model.before_content, self.transmit):
                            self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，输出结果越界到前述内容")
                            self.user_prompt_re_create_append("输出结果越界到`<reference-before-text>`前述剧情内容")
                            attempt += 1
                            continue
                        # 是否越界到后续内容
                        if ChapterType.EXTRA_GENERATE.value == self.transmit.chapter_model.type and chapter_after_check(res_str, self.transmit.chapter_model.after_content, self.transmit):
                            self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，输出结果越界到后续内容")
                            self.user_prompt_re_create_append("输出结果越界到`<reference-after-text>`后续剧情内容")
                            attempt += 1
                            continue
                    # 正常完成（没有 break）
                    result = LlmStreamResult(context=res_str, repetition_num=repetition_num)
                    result.is_repetition(self.transmit.out_conf.repetition_check_num)
                    return result

            except Exception as e:
                last_error = str(e)
                if self.on_retry:
                    self.on_retry(f"第{attempt}/{self.transmit.out_conf.max_retries}次输出，异常：{e}")
                attempt += 1
                continue
            finally:
                if a_stream is not None:
                    try:
                        await a_stream.aclose()
                    except Exception as e:
                        print(f"Stream流关闭失败:{e}")

        # 重试耗尽
        raise RuntimeError(f"流式生成失败，已重试 {self.transmit.out_conf.max_retries} 次。最后错误: {last_error}")

    def get_this_text(self, validator):
        """
        获取已经生成好的内容
        """
        tail = validator.flush()
        if tail and self.on_chunk:
            self.on_chunk(tail, False)
        return validator.get_valid_text()

    def user_prompt_re_create_append(self, prompt):
        """提示词处理"""
        self.inputs['user_prompt'] = f"{self.original_user_prompt}\n\n上次输出由于 {prompt} 原因需要重新生成。"
