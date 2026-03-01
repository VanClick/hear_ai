import os
import time
import tempfile
import uuid
from pathlib import Path
from typing import Optional
from aliyunsdkcore.client import AcsClient
from aliyunsdkcore.request import CommonRequest
from aliyunsdkcore.auth.credentials import AccessKeyCredential
from aliyunsdkcore.acs_exception.exceptions import ServerException, ClientException
from loguru import logger
from app.core.config import settings
from app.core.constants import TTS_TIMEOUT, ERROR_MESSAGES, DEFAULT_AUDIO_SAMPLE_RATE, DEFAULT_AUDIO_CHANNELS


class TTSService:
    """阿里云语音合成服务"""
    
    def __init__(self):
        self.credentials = AccessKeyCredential(
            settings.aliyun_access_key_id,
            settings.aliyun_access_key_secret
        )
        self.client = AcsClient(
            region_id=settings.aliyun_region_id,
            credential=self.credentials
        )
        
    def text_to_audio(self, text: str, voice_type: str = "xiaoyun", volume: int = 50, speech_rate: int = 0) -> str:
        """
        文本转语音
        
        Args:
            text: 要合成的文本
            voice_type: 声音类型，默认女声"xiaoyun"
            volume: 音量，范围0-100，默认50
            speech_rate: 语速，范围-500到500，默认0（正常语速）
            
        Returns:
            生成的音频文件路径（WAV格式）
        """
        if not text or not text.strip():
            raise ValueError("输入文本不能为空")
            
        try:
            # 创建语音合成请求
            request = CommonRequest()
            request.set_domain('nls-gateway.cn-shanghai.aliyuncs.com')
            request.set_version('2019-02-28')
            request.set_action_name('CreateToken')
            
            # 获取访问token
            response = self.client.do_action_with_exception(request)
            token = json.loads(response)['Token']['Id']
            
            # 创建语音合成请求
            request = CommonRequest()
            request.set_domain('nls-gateway.cn-shanghai.aliyuncs.com')
            request.set_version('2019-02-28')
            request.set_action_name('SynthesizeSpeech')
            request.set_method('POST')
            
            # 设置请求参数
            request.add_query_param('appkey', 'your-app-key')  # 需要在阿里云控制台创建应用
            request.add_query_param('text', text)
            request.add_query_param('format', 'wav')
            request.add_query_param('sample_rate', str(DEFAULT_AUDIO_SAMPLE_RATE))
            request.add_query_param('voice', voice_type)
            request.add_query_param('volume', str(volume))
            request.add_query_param('speech_rate', str(speech_rate))
            request.add_query_param('pitch_rate', '0')
            request.add_query_param('enable_subtitle', 'false')
            
            # 设置请求头
            request.add_header('Content-Type', 'application/json')
            request.add_header('X-NLS-Token', token)
            
            # 发送请求（带超时和重试）
            max_retries = 1
            
            for attempt in range(max_retries + 1):
                try:
                    logger.info(f"语音合成请求尝试 {attempt + 1}")
                    
                    # 记录开始时间
                    start_time = time.time()
                    
                    # 发送请求
                    response = self.client.do_action_with_exception(request)
                    
                    # 检查超时
                    elapsed_time = time.time() - start_time
                    if elapsed_time > TTS_TIMEOUT:
                        logger.warning(f"语音合成超时: {elapsed_time:.2f}s")
                        if attempt < max_retries:
                            continue
                        else:
                            raise TimeoutError(ERROR_MESSAGES["TTS_TIMEOUT"])
                    
                    # 生成临时文件名
                    audio_filename = f"tts_{uuid.uuid4().hex}.wav"
                    audio_path = os.path.join(settings.upload_dir, audio_filename)
                    
                    # 确保上传目录存在
                    os.makedirs(settings.upload_dir, exist_ok=True)
                    
                    # 保存音频文件
                    with open(audio_path, 'wb') as f:
                        f.write(response)
                    
                    logger.info(f"语音合成成功: {text[:50]}... -> {audio_path}")
                    return audio_path
                    
                except (ServerException, ClientException, TimeoutError) as e:
                    logger.error(f"语音合成请求失败 (尝试 {attempt + 1}): {e}")
                    if attempt < max_retries:
                        time.sleep(1)  # 重试前等待1秒
                        continue
                    else:
                        raise Exception(f"语音合成失败: {e}")
                except Exception as e:
                    logger.error(f"语音合成异常 (尝试 {attempt + 1}): {e}")
                    if attempt < max_retries:
                        time.sleep(1)
                        continue
                    else:
                        raise Exception(f"语音合成异常: {e}")
            
            raise Exception("语音合成失败: 所有重试尝试均失败")
            
        except Exception as e:
            logger.error(f"语音合成失败: {e}")
            raise Exception(f"语音合成失败: {e}")


# 创建全局TTS服务实例
tts_service = TTSService()

def text_to_audio(text: str, voice_type: str = "xiaoyun", volume: int = 50, speech_rate: int = 0) -> str:
    """
    文本转语音（便捷函数）
    
    Args:
        text: 要合成的文本
        voice_type: 声音类型，默认女声"xiaoyun"
        volume: 音量，范围0-100，默认50
        speech_rate: 语速，范围-500到500，默认0（正常语速）
        
    Returns:
        生成的音频文件路径（WAV格式）
    """
    return tts_service.text_to_audio(text, voice_type, volume, speech_rate)