import os
import time
import tempfile
from pathlib import Path
from typing import Optional
import pydub
from pydub import AudioSegment
from aliyunsdkcore.client import AcsClient
from aliyunsdkcore.request import CommonRequest
from aliyunsdkcore.auth.credentials import AccessKeyCredential
from aliyunsdkcore.acs_exception.exceptions import ServerException, ClientException
from loguru import logger
from app.core.config import settings
from app.core.constants import ASR_TIMEOUT, SUPPORTED_AUDIO_FORMATS, ERROR_MESSAGES, DEFAULT_AUDIO_SAMPLE_RATE, DEFAULT_AUDIO_CHANNELS


class ASRService:
    """阿里云语音识别服务"""
    
    def __init__(self):
        self.credentials = AccessKeyCredential(
            settings.aliyun_access_key_id,
            settings.aliyun_access_key_secret
        )
        self.client = AcsClient(
            region_id=settings.aliyun_region_id,
            credential=self.credentials
        )
        
    def convert_audio_format(self, audio_path: str) -> str:
        """
        转换音频格式为16kHz单声道WAV
        
        Args:
            audio_path: 原始音频文件路径
            
        Returns:
            转换后的音频文件路径
        """
        try:
            # 加载音频文件
            audio = AudioSegment.from_file(audio_path)
            
            # 转换为单声道
            audio = audio.set_channels(DEFAULT_AUDIO_CHANNELS)
            
            # 转换为16kHz采样率
            audio = audio.set_frame_rate(DEFAULT_AUDIO_SAMPLE_RATE)
            
            # 创建临时文件
            temp_file = tempfile.NamedTemporaryFile(
                suffix='.wav',
                delete=False,
                dir=settings.upload_dir
            )
            temp_file.close()
            
            # 导出为WAV格式
            audio.export(temp_file.name, format='wav')
            
            logger.info(f"音频格式转换完成: {audio_path} -> {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            logger.error(f"音频格式转换失败: {e}")
            raise Exception(f"音频格式转换失败: {e}")
    
    def audio_to_text(self, audio_path: str) -> str:
        """
        音频文件转文本
        
        Args:
            audio_path: 音频文件路径（支持WAV/MP3等格式）
            
        Returns:
            识别后的文本
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        # 检查文件格式
        file_extension = Path(audio_path).suffix.lower().lstrip('.')
        if file_extension not in SUPPORTED_AUDIO_FORMATS:
            raise ValueError(f"不支持的音频格式: {file_extension}")
        
        # 转换音频格式
        converted_path = self.convert_audio_format(audio_path)
        
        try:
            # 读取转换后的音频文件
            with open(converted_path, 'rb') as f:
                audio_data = f.read()
            
            # 创建语音识别请求
            request = CommonRequest()
            request.set_domain('nls-meta.cn-shanghai.aliyuncs.com')
            request.set_version('2019-02-28')
            request.set_action_name('CreateToken')
            
            # 获取访问token
            response = self.client.do_action_with_exception(request)
            token = json.loads(response)['Token']['Id']
            
            # 创建语音识别请求
            request = CommonRequest()
            request.set_domain('nls-gateway.cn-shanghai.aliyuncs.com')
            request.set_version('2019-02-28')
            request.set_action_name('RecognizeConversation')
            request.set_method('POST')
            
            # 设置请求参数
            request.add_query_param('appkey', 'your-app-key')  # 需要在阿里云控制台创建应用
            request.add_query_param('format', 'wav')
            request.add_query_param('sample_rate', str(DEFAULT_AUDIO_SAMPLE_RATE))
            request.add_query_param('enable_intermediate_result', 'false')
            request.add_query_param('enable_punctuation_prediction', 'true')
            request.add_query_param('enable_inverse_text_normalization', 'true')
            
            # 设置请求体
            request.set_content(audio_data)
            request.set_content_type('application/octet-stream')
            
            # 发送请求（带超时和重试）
            max_retries = 1
            for attempt in range(max_retries + 1):
                try:
                    logger.info(f"语音识别请求尝试 {attempt + 1}")
                    
                    # 设置超时
                    start_time = time.time()
                    response = self.client.do_action_with_exception(request)
                    elapsed_time = time.time() - start_time
                    
                    if elapsed_time > ASR_TIMEOUT:
                        logger.warning(f"语音识别超时: {elapsed_time:.2f}s")
                        if attempt < max_retries:
                            continue
                        else:
                            raise TimeoutError(ERROR_MESSAGES["ASR_TIMEOUT"])
                    
                    # 解析响应
                    result = json.loads(response)
                    if 'result' in result:
                        recognized_text = result['result']
                        logger.info(f"语音识别成功: {recognized_text}")
                        return recognized_text
                    else:
                        error_msg = result.get('error_message', '未知错误')
                        raise Exception(f"语音识别失败: {error_msg}")
                        
                except (ServerException, ClientException, TimeoutError) as e:
                    logger.error(f"语音识别请求失败 (尝试 {attempt + 1}): {e}")
                    if attempt < max_retries:
                        time.sleep(1)  # 重试前等待1秒
                        continue
                    else:
                        raise Exception(f"语音识别失败: {e}")
                except Exception as e:
                    logger.error(f"语音识别异常 (尝试 {attempt + 1}): {e}")
                    if attempt < max_retries:
                        time.sleep(1)
                        continue
                    else:
                        raise Exception(f"语音识别异常: {e}")
            
            raise Exception("语音识别失败: 所有重试尝试均失败")
            
        except Exception as e:
            logger.error(f"语音识别失败: {e}")
            raise Exception(f"语音识别失败: {e}")
            
        finally:
            # 清理临时文件
            if converted_path != audio_path and os.path.exists(converted_path):
                try:
                    os.remove(converted_path)
                    logger.info(f"清理临时文件: {converted_path}")
                except Exception as e:
                    logger.warning(f"清理临时文件失败: {e}")


# 创建全局ASR服务实例
asr_service = ASRService()

def audio_to_text(audio_path: str) -> str:
    """
    音频文件转文本（便捷函数）
    
    Args:
        audio_path: 音频文件路径
        
    Returns:
        识别后的文本
    """
    return asr_service.audio_to_text(audio_path)