import os
import uuid
import tempfile
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from loguru import logger
from app.core.config import settings
from app.core.constants import SUPPORTED_AUDIO_FORMATS, ERROR_MESSAGES
from app.service.asr_service import audio_to_text
from app.service.llm_service import get_structured_answer
from app.service.tts_service import text_to_audio
from app.service.command_service import process_user_input
from app.utils.text_normalizer import normalize_to_standard
from app.utils.redis_cache import get_cached_answer, set_cached_answer


router = APIRouter(prefix="/api/headset-ai", tags=["headset-ai"])


@router.post("/process")
async def process_audio(audio_file: UploadFile = File(...)):
    """
    处理音频文件，返回耳机指令和TTS音频
    
    Args:
        audio_file: 上传的音频文件
        
    Returns:
        JSON响应包含状态、指令码、TTS音频URL和原始回答
    """
    
    # 验证文件类型
    if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="请上传音频文件")
    
    # 验证文件扩展名
    file_extension = Path(audio_file.filename).suffix.lower().lstrip('.')
    if file_extension not in SUPPORTED_AUDIO_FORMATS:
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的音频格式。支持格式: {', '.join(SUPPORTED_AUDIO_FORMATS)}"
        )
    
    # 验证文件大小
    audio_data = await audio_file.read()
    if len(audio_data) > settings.max_file_size:
        raise HTTPException(
            status_code=400, 
            detail=f"文件过大。最大支持 {settings.max_file_size / 1024 / 1024:.1f}MB"
        )
    
    try:
        # 保存音频到临时文件
        temp_audio_file = tempfile.NamedTemporaryFile(
            suffix=f".{file_extension}",
            delete=False,
            dir=settings.upload_dir
        )
        
        # 确保上传目录存在
        os.makedirs(settings.upload_dir, exist_ok=True)
        
        # 写入音频数据
        temp_audio_file.write(audio_data)
        temp_audio_file.close()
        
        logger.info(f"音频文件已保存: {temp_audio_file.name}")
        
        try:
            # 1. 语音识别
            logger.info("开始语音识别...")
            recognized_text = audio_to_text(temp_audio_file.name)
            logger.info(f"语音识别结果: {recognized_text}")
            
            # 2. 文本标准化
            logger.info("开始文本标准化...")
            normalized_text = normalize_to_standard(recognized_text)
            logger.info(f"标准化文本: {normalized_text}")
            
            # 3. 检查缓存
            logger.info("检查缓存...")
            cached_answer = get_cached_answer(normalized_text)
            
            if cached_answer:
                logger.info("缓存命中，直接返回缓存结果")
                # 从缓存中获取答案，这里简化处理
                return JSONResponse({
                    "status": "success",
                    "command_code": None,
                    "tts_audio_url": None,
                    "raw_answer": cached_answer
                })
            
            # 4. 意图识别和处理
            logger.info("开始意图识别...")
            process_result = process_user_input(normalized_text)
            
            command_code = process_result.get("command")
            raw_answer = process_result.get("answer", "已处理您的请求")
            
            # 5. 生成TTS音频（如果需要）
            tts_audio_url = None
            if raw_answer and raw_answer.strip():
                logger.info("生成TTS音频...")
                try:
                    tts_audio_path = text_to_audio(raw_answer)
                    
                    # 生成相对URL路径
                    tts_filename = os.path.basename(tts_audio_path)
                    tts_audio_url = f"/static/tts/{tts_filename}"
                    
                    logger.info(f"TTS音频生成成功: {tts_audio_url}")
                except Exception as e:
                    logger.warning(f"TTS音频生成失败: {e}")
                    # TTS失败不影响主要功能
            
            # 6. 存入缓存
            logger.info("存入缓存...")
            set_cached_answer(normalized_text, raw_answer)
            
            # 返回成功响应
            return JSONResponse({
                "status": "success",
                "command_code": command_code,
                "tts_audio_url": tts_audio_url,
                "raw_answer": raw_answer
            })
            
        except Exception as e:
            logger.error(f"处理过程中出错: {e}")
            
            # 判断错误类型
            if "超时" in str(e) or "timeout" in str(e).lower():
                status = "timeout"
            else:
                status = "failed"
            
            return JSONResponse({
                "status": status,
                "command_code": None,
                "tts_audio_url": None,
                "raw_answer": "抱歉，处理您的请求时出现错误，请稍后再试。"
            })
            
        finally:
            # 清理临时音频文件
            if os.path.exists(temp_audio_file.name):
                try:
                    os.remove(temp_audio_file.name)
                    logger.info(f"清理临时音频文件: {temp_audio_file.name}")
                except Exception as e:
                    logger.warning(f"清理临时文件失败: {e}")
    
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        logger.error(f"处理音频文件失败: {e}")
        return JSONResponse({
            "status": "failed",
            "command_code": None,
            "tts_audio_url": None,
            "raw_answer": "抱歉，无法处理您的音频文件。"
        })


@router.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "headset-ai"}