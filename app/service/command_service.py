from typing import Optional, Dict, Any
from loguru import logger
from app.core.constants import HeadphoneCommand, HEADPHONE_COMMAND_MAP


class CommandService:
    """耳机指令处理服务"""
    
    def __init__(self):
        # 有效的LLM意图值
        self.valid_llm_intents = {
            "调大音量": HeadphoneCommand.VOLUME_UP,
            "调小音量": HeadphoneCommand.VOLUME_DOWN,
            "开启降噪": HeadphoneCommand.ANC_ON,
            "关闭降噪": HeadphoneCommand.ANC_OFF,
            "无指令": None
        }
        
        # 本地规则匹配关键词
        self.local_intent_keywords = {
            # 音量控制
            "volume_up": ["调高", "增大", "调大", "声音大", "音量高", "volume up", "增大音量"],
            "volume_down": ["调低", "减小", "调小", "声音小", "音量低", "volume down", "减小音量"],
            
            # 降噪控制
            "anc_on": ["开启降噪", "打开降噪", "降噪开启", "开启噪声", "打开噪声", "anc on", "noise on"],
            "anc_off": ["关闭降噪", "关掉降噪", "降噪关闭", "关闭噪声", "关掉噪声", "anc off", "noise off"],
            
            # 蓝牙配对
            "bt_pair": ["蓝牙配对", "配对蓝牙", "连接蓝牙", "蓝牙连接", "bt pair", "bluetooth pair", "pair bluetooth"]
        }
    
    def llm_answer_to_command(self, llm_response: Dict[str, Any]) -> Optional[str]:
        """
        将LLM返回的JSON转换为耳机指令码
        
        Args:
            llm_response: LLM返回的JSON对象，包含intent和answer字段
            
        Returns:
            耳机指令码（如"volume_up"），如果无效则返回None
        """
        try:
            # 验证输入格式
            if not isinstance(llm_response, dict):
                logger.error(f"LLM响应格式错误: 期望dict，得到{type(llm_response)}")
                return None
            
            if "intent" not in llm_response:
                logger.error("LLM响应缺少intent字段")
                return None
            
            intent = llm_response.get("intent", "").strip()
            
            # 规则校验：检查intent是否有效
            if intent not in self.valid_llm_intents:
                logger.warning(f"无效的LLM意图: {intent}")
                return None
            
            # 获取对应的耳机指令
            command = self.valid_llm_intents[intent]
            
            if command is None:
                logger.info(f"LLM意图为'无指令': {intent}")
                return None
            
            logger.info(f"LLM意图转换成功: {intent} -> {command.value}")
            return command.value
            
        except Exception as e:
            logger.error(f"LLM答案转换指令失败: {e}")
            return None
    
    def check_local_intent(self, normalized_text: str) -> Optional[str]:
        """
        使用本地规则匹配用户意图
        
        Args:
            normalized_text: 标准化后的用户文本
            
        Returns:
            耳机指令码（如"volume_up"），如果无法匹配则返回None
        """
        if not normalized_text or not normalized_text.strip():
            logger.debug("输入文本为空，无法匹配本地意图")
            return None
        
        try:
            text_lower = normalized_text.lower()
            
            # 检查音量控制
            for keyword in self.local_intent_keywords["volume_up"]:
                if keyword in text_lower:
                    logger.info(f"本地规则匹配成功: '{normalized_text}' -> volume_up")
                    return HeadphoneCommand.VOLUME_UP.value
            
            for keyword in self.local_intent_keywords["volume_down"]:
                if keyword in text_lower:
                    logger.info(f"本地规则匹配成功: '{normalized_text}' -> volume_down")
                    return HeadphoneCommand.VOLUME_DOWN.value
            
            # 检查降噪控制
            for keyword in self.local_intent_keywords["anc_on"]:
                if keyword in text_lower:
                    logger.info(f"本地规则匹配成功: '{normalized_text}' -> anc_on")
                    return HeadphoneCommand.ANC_ON.value
            
            for keyword in self.local_intent_keywords["anc_off"]:
                if keyword in text_lower:
                    logger.info(f"本地规则匹配成功: '{normalized_text}' -> anc_off")
                    return HeadphoneCommand.ANC_OFF.value
            
            # 检查蓝牙配对
            for keyword in self.local_intent_keywords["bt_pair"]:
                if keyword in text_lower:
                    logger.info(f"本地规则匹配成功: '{normalized_text}' -> bt_pair")
                    return HeadphoneCommand.BT_PAIR.value
            
            logger.debug(f"本地规则无法匹配: '{normalized_text}'")
            return None
            
        except Exception as e:
            logger.error(f"本地意图匹配失败: {e}")
            return None
    
    def process_user_input(self, user_text: str, use_llm: bool = True) -> Dict[str, Any]:
        """
        处理用户输入，优先本地匹配，失败再走LLM
        
        Args:
            user_text: 用户原始输入文本
            use_llm: 是否使用LLM作为备选方案
            
        Returns:
            处理结果字典，包含command、intent、answer等字段
        """
        result = {
            "command": None,
            "intent": None,
            "answer": None,
            "source": "unknown",  # local, llm, none
            "success": False
        }
        
        try:
            # 第一步：本地规则匹配
            local_command = self.check_local_intent(user_text)
            
            if local_command:
                result.update({
                    "command": local_command,
                    "intent": "local_match",
                    "answer": f"已识别到您的指令：{local_command}",
                    "source": "local",
                    "success": True
                })
                logger.info(f"使用本地规则处理成功: {user_text} -> {local_command}")
                return result
            
            # 第二步：如果本地匹配失败且允许使用LLM，则调用LLM
            if use_llm:
                from app.service.llm_service import get_structured_answer
                
                llm_response = get_structured_answer(user_text)
                llm_command = self.llm_answer_to_command(llm_response)
                
                if llm_command:
                    result.update({
                        "command": llm_command,
                        "intent": llm_response.get("intent", "llm_match"),
                        "answer": llm_response.get("answer", "已处理您的请求"),
                        "source": "llm",
                        "success": True
                    })
                    logger.info(f"使用LLM处理成功: {user_text} -> {llm_command}")
                else:
                    # LLM也无法识别意图
                    result.update({
                        "command": None,
                        "intent": "none",
                        "answer": llm_response.get("answer", "抱歉，我无法理解您的指令"),
                        "source": "llm",
                        "success": False
                    })
                    logger.info(f"LLM处理结果：无法识别意图: {user_text}")
            else:
                # 不使用LLM，直接返回失败
                result.update({
                    "command": None,
                    "intent": "none",
                    "answer": "抱歉，我无法识别您的指令，请尝试更明确的表达",
                    "source": "none",
                    "success": False
                })
                logger.info(f"本地规则无法匹配且禁用LLM: {user_text}")
            
            return result
            
        except Exception as e:
            logger.error(f"处理用户输入失败: {e}")
            result.update({
                "command": None,
                "intent": "error",
                "answer": "抱歉，处理您的请求时出现错误",
                "source": "error",
                "success": False
            })
            return result


# 创建全局指令服务实例
command_service = CommandService()

def llm_answer_to_command(llm_response: Dict[str, Any]) -> Optional[str]:
    """
    便捷函数：将LLM答案转换为耳机指令
    
    Args:
        llm_response: LLM返回的JSON对象
        
    Returns:
        耳机指令码，无效时返回None
    """
    return command_service.llm_answer_to_command(llm_response)

def check_local_intent(normalized_text: str) -> Optional[str]:
    """
    便捷函数：检查本地意图匹配
    
    Args:
        normalized_text: 标准化后的文本
        
    Returns:
        耳机指令码，无法匹配时返回None
    """
    return command_service.check_local_intent(normalized_text)

def process_user_input(user_text: str, use_llm: bool = True) -> Dict[str, Any]:
    """
    便捷函数：处理用户输入，优先本地匹配
    
    Args:
        user_text: 用户原始输入
        use_llm: 是否使用LLM作为备选
        
    Returns:
        处理结果字典
    """
    return command_service.process_user_input(user_text, use_llm)