import re
import string
from typing import Dict
from app.core.constants import HEADPHONE_COMMAND_MAP, HeadphoneCommand


class TextNormalizer:
    """文本标准化处理器"""
    
    def __init__(self):
        # 语气词列表
        self.particles = {
            "啊", "吧", "呢", "呀", "哇", "哦", "咯", "咧", "哩", "嘛", 
            "呗", "罢", "而已", "罢了", "也罢", "似的", "的话", "来看",
            "说来", "来说", "来说", "看来", "想来", "说来", "看來"
        }
        
        # 常见口语替换映射
        self.spoken_to_standard: Dict[str, str] = {
            "调大": "调高",
            "调小": "调低", 
            "弄大": "调高",
            "弄小": "调低",
            "开大": "调高",
            "开小": "调低",
            "整大": "调高",
            "整小": "调低",
            "放大": "调高",
            "放小": "调低",
            "增加点": "调高",
            "减少点": "调低",
            "大点": "调高",
            "小点": "调低",
            "大一点": "调高",
            "小一点": "调低",
            "大些": "调高",
            "小些": "调低",
            "大一号": "调高",
            "小一号": "调低",
            "降噪": "降噪",
            "降噪音": "降噪",
            "噪音消除": "降噪",
            "消除噪音": "降噪",
            "去噪音": "降噪",
            "去噪": "降噪",
            "蓝牙": "蓝牙",
            "蓝芽": "蓝牙",
            "blue tooth": "蓝牙",
            "配对": "配对",
            "匹配": "配对",
            "连接": "连接",
            "连上": "连接",
            "连一下": "连接"
        }
        
        # 标点符号模式
        self.punctuation_pattern = r'[^\w\s]'
        
        # 数字映射
        self.number_map = {
            "一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
            "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"
        }

    def basic_clean(self, text: str) -> str:
        """基础清洗"""
        if not text:
            return ""
            
        # 转换为小写
        text = text.lower()
        
        # 去除首尾空格
        text = text.strip()
        
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text)
        
        # 去除标点符号
        text = re.sub(self.punctuation_pattern, '', text)
        
        return text

    def remove_particles(self, text: str) -> str:
        """去除语气词"""
        words = text.split()
        filtered_words = []
        
        for word in words:
            # 如果词在语气词列表中，跳过
            if word in self.particles:
                continue
            # 如果词以语气词结尾，去除结尾的语气词
            for particle in self.particles:
                if word.endswith(particle) and len(word) > len(particle):
                    word = word[:-len(particle)]
                    break
            filtered_words.append(word)
            
        return ' '.join(filtered_words)

    def replace_spoken_words(self, text: str) -> str:
        """口语转标准表达"""
        for spoken, standard in self.spoken_to_standard.items():
            text = text.replace(spoken, standard)
        return text

    def normalize_numbers(self, text: str) -> str:
        """数字标准化"""
        for chinese, arabic in self.number_map.items():
            text = text.replace(chinese, arabic)
        return text

    def match_headphone_command(self, text: str) -> str:
        """匹配耳机指令"""
        # 直接匹配完整指令
        for command_text, command in HEADPHONE_COMMAND_MAP.items():
            if command_text in text:
                return command.value
        
        # 模糊匹配
        if "音量" in text and ("高" in text or "大" in text or "上" in text):
            return HeadphoneCommand.VOLUME_UP.value
        elif "音量" in text and ("低" in text or "小" in text or "下" in text):
            return HeadphoneCommand.VOLUME_DOWN.value
        elif "降噪" in text and ("开" in text or "启" in text or "打开" in text):
            return HeadphoneCommand.ANC_ON.value
        elif "降噪" in text and ("关" in text or "闭" in text or "关闭" in text):
            return HeadphoneCommand.ANC_OFF.value
        elif "蓝牙" in text and ("配" in text or "连" in text):
            return HeadphoneCommand.BT_PAIR.value
            
        return text

    def normalize_to_standard(self, text: str) -> str:
        """
        将原始文本标准化为标准指令格式
        
        Args:
            text: 原始输入文本
            
        Returns:
            标准化后的文本或识别的指令
        """
        if not text:
            return ""
            
        # 基础清洗
        text = self.basic_clean(text)
        
        # 去除语气词
        text = self.remove_particles(text)
        
        # 数字标准化
        text = self.normalize_numbers(text)
        
        # 口语转标准表达
        text = self.replace_spoken_words(text)
        
        # 匹配耳机指令
        command_result = self.match_headphone_command(text)
        
        # 如果识别到指令，返回指令，否则返回清洗后的文本
        if command_result != text and command_result in [cmd.value for cmd in HeadphoneCommand]:
            return command_result
            
        return text


# 全局实例
normalizer = TextNormalizer()

def normalize_to_standard(text: str) -> str:
    """
    文本标准化函数
    
    Args:
        text: 原始输入文本
        
    Returns:
        标准化后的文本或识别的指令
    """
    return normalizer.normalize_to_standard(text)