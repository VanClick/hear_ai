import json
import time
from typing import Dict, Any, Optional
import dashscope
from dashscope import Generation
from loguru import logger
from app.core.config import settings
from app.core.constants import TTS_TIMEOUT, ERROR_MESSAGES


class LLMService:
    """通义千问Pro服务"""
    
    def __init__(self):
        dashscope.api_key = settings.dashscope_api_key
        
    def create_prompt(self, user_question: str) -> str:
        """
        创建Prompt模板
        
        Args:
            user_question: 用户问题
            
        Returns:
            完整的Prompt
        """
        prompt = f"""你是一个智能耳机助手，请分析用户的问题并返回结构化的JSON格式回答。

用户问题：{user_question}

请根据用户问题判断意图，并返回以下JSON格式：
{{
    "intent": "调大音量" | "调小音量" | "开启降噪" | "关闭降噪" | "无指令",
    "answer": "自然语言回答，用中文回复用户"
}}

规则：
1. 如果用户询问音量相关（调大、增大、调高、声音大一点等），intent为"调大音量"或"调小音量"
2. 如果用户询问降噪相关（开启降噪、打开降噪、降噪开启等），intent为"开启降噪"或"关闭降噪"
3. 如果用户询问蓝牙配对相关，intent为"无指令"，answer中提供相关帮助信息
4. 如果用户询问产品信息、使用方法等一般性问题，intent为"无指令"，answer中提供有用信息
5. 回答要自然、友好、专业

请直接返回JSON，不要添加其他解释或格式。"""
        
        return prompt
    
    def parse_response(self, response_text: str) -> Dict[str, Any]:
        """
        解析LLM响应
        
        Args:
            response_text: LLM返回的文本
            
        Returns:
            解析后的JSON对象
        """
        try:
            # 尝试直接解析JSON
            return json.loads(response_text.strip())
        except json.JSONDecodeError:
            # 如果直接解析失败，尝试提取JSON部分
            try:
                # 查找JSON开始和结束位置
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                
                if start_idx != -1 and end_idx != 0:
                    json_str = response_text[start_idx:end_idx]
                    return json.loads(json_str)
                else:
                    # 如果还是无法解析，返回默认结构
                    logger.warning(f"无法解析LLM响应为JSON: {response_text}")
                    return {
                        "intent": "无指令",
                        "answer": response_text.strip() or "抱歉，我没有理解您的问题。"
                    }
            except Exception as e:
                logger.error(f"解析LLM响应失败: {e}, 原始响应: {response_text}")
                return {
                    "intent": "无指令", 
                    "answer": "抱歉，我暂时无法处理您的请求，请稍后再试。"
                }
    
    def get_structured_answer(self, user_question: str) -> Dict[str, Any]:
        """
        获取结构化的回答
        
        Args:
            user_question: 用户问题
            
        Returns:
            包含intent和answer的字典
        """
        if not user_question or not user_question.strip():
            return {
                "intent": "无指令",
                "answer": "请输入您的问题。"
            }
        
        try:
            # 创建Prompt
            prompt = self.create_prompt(user_question)
            
            # 设置最大重试次数
            max_retries = 1
            
            for attempt in range(max_retries + 1):
                try:
                    logger.info(f"通义千问请求尝试 {attempt + 1}")
                    
                    # 记录开始时间
                    start_time = time.time()
                    
                    # 调用通义千问API
                    response = Generation.call(
                        model="qwen-pro",
                        prompt=prompt,
                        max_tokens=200,
                        temperature=0.7,
                        top_p=0.8,
                        result_format="message"
                    )
                    
                    # 检查响应状态
                    if response.status_code != 200:
                        error_msg = f"通义千问API错误: {response.status_code}"
                        logger.error(error_msg)
                        if attempt < max_retries:
                            continue
                        else:
                            return {
                                "intent": "无指令",
                                "answer": "抱歉，AI服务暂时不可用，请稍后再试。"
                            }
                    
                    # 获取响应文本
                    response_text = response.output.choices[0].message.content
                    
                    # 检查超时
                    elapsed_time = time.time() - start_time
                    if elapsed_time > TTS_TIMEOUT:
                        logger.warning(f"通义千问响应超时: {elapsed_time:.2f}s")
                        if attempt < max_retries:
                            continue
                        else:
                            return {
                                "intent": "无指令",
                                "answer": "抱歉，AI响应超时，请稍后再试。"
                            }
                    
                    # 解析响应
                    result = self.parse_response(response_text)
                    
                    # 验证结果格式
                    if "intent" not in result or "answer" not in result:
                        logger.warning(f"LLM响应格式不完整: {result}")
                        return {
                            "intent": "无指令",
                            "answer": result.get("answer", "抱歉，我无法理解您的问题。")
                        }
                    
                    logger.info(f"通义千问响应成功: intent={result['intent']}")
                    return result
                    
                except Exception as e:
                    logger.error(f"通义千问请求失败 (尝试 {attempt + 1}): {e}")
                    if attempt < max_retries:
                        time.sleep(1)  # 重试前等待1秒
                        continue
                    else:
                        return {
                            "intent": "无指令",
                            "answer": "抱歉，AI服务暂时不可用，请稍后再试。"
                        }
            
            # 所有重试都失败
            return {
                "intent": "无指令",
                "answer": "抱歉，AI服务暂时不可用，请稍后再试。"
            }
            
        except Exception as e:
            logger.error(f"通义千问服务异常: {e}")
            return {
                "intent": "无指令",
                "answer": "抱歉，系统出现异常，请稍后再试。"
            }


# 创建全局LLM服务实例
llm_service = LLMService()

def get_structured_answer(user_question: str) -> Dict[str, Any]:
    """
    获取结构化回答（便捷函数）
    
    Args:
        user_question: 用户问题
        
    Returns:
        包含intent和answer的字典
    """
    return llm_service.get_structured_answer(user_question)