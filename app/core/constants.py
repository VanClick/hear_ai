from enum import Enum
from typing import Dict, Final


# 耳机指令映射表
class HeadphoneCommand(Enum):
    VOLUME_UP = "volume_up"
    VOLUME_DOWN = "volume_down"
    ANC_ON = "anc_on"  # 主动降噪开启
    ANC_OFF = "anc_off"  # 主动降噪关闭
    BT_PAIR = "bt_pair"  # 蓝牙配对


# 耳机指令文本映射
HEADPHONE_COMMAND_MAP: Final[Dict[str, HeadphoneCommand]] = {
    "调高音量": HeadphoneCommand.VOLUME_UP,
    "增大音量": HeadphoneCommand.VOLUME_UP,
    "声音大一点": HeadphoneCommand.VOLUME_UP,
    "音量增加": HeadphoneCommand.VOLUME_UP,
    "volume up": HeadphoneCommand.VOLUME_UP,
    
    "调低音量": HeadphoneCommand.VOLUME_DOWN,
    "减小音量": HeadphoneCommand.VOLUME_DOWN,
    "声音小一点": HeadphoneCommand.VOLUME_DOWN,
    "音量减少": HeadphoneCommand.VOLUME_DOWN,
    "volume down": HeadphoneCommand.VOLUME_DOWN,
    
    "开启降噪": HeadphoneCommand.ANC_ON,
    "打开降噪": HeadphoneCommand.ANC_ON,
    "降噪开启": HeadphoneCommand.ANC_ON,
    "anc on": HeadphoneCommand.ANC_ON,
    "noise cancelling on": HeadphoneCommand.ANC_ON,
    
    "关闭降噪": HeadphoneCommand.ANC_OFF,
    "关掉降噪": HeadphoneCommand.ANC_OFF,
    "降噪关闭": HeadphoneCommand.ANC_OFF,
    "anc off": HeadphoneCommand.ANC_OFF,
    "noise cancelling off": HeadphoneCommand.ANC_OFF,
    
    "蓝牙配对": HeadphoneCommand.BT_PAIR,
    "配对蓝牙": HeadphoneCommand.BT_PAIR,
    "连接蓝牙": HeadphoneCommand.BT_PAIR,
    "bt pair": HeadphoneCommand.BT_PAIR,
    "bluetooth pair": HeadphoneCommand.BT_PAIR,
}


# 高频问答缓存Key前缀
CACHE_KEY_PREFIX: Final[str] = "hear_ai:faq:"


# 意图分类标签
class IntentLabel(Enum):
    HEADPHONE_CONTROL = "headphone_control"  # 耳机控制
    VOLUME_CONTROL = "volume_control"  # 音量控制
    NOISE_CONTROL = "noise_control"  # 降噪控制
    BLUETOOTH_CONTROL = "bluetooth_control"  # 蓝牙控制
    GENERAL_QUESTION = "general_question"  # 一般问题
    PRODUCT_INFO = "product_info"  # 产品信息
    TROUBLESHOOTING = "troubleshooting"  # 故障排除
    UNKNOWN = "unknown"  # 未知意图


# TTS/ASR超时时间（秒）
TTS_TIMEOUT: Final[int] = 3
ASR_TIMEOUT: Final[int] = 3


# Redis缓存过期时间（秒）
CACHE_EXPIRE_TIME: Final[int] = 3600  # 1小时
FAQ_CACHE_EXPIRE_TIME: Final[int] = 86400  # 24小时


# 音频文件格式支持
SUPPORTED_AUDIO_FORMATS: Final[list[str]] = ["wav", "mp3", "flac", "m4a"]


# 默认音频参数
DEFAULT_AUDIO_SAMPLE_RATE: Final[int] = 16000
DEFAULT_AUDIO_CHANNELS: Final[int] = 1
DEFAULT_AUDIO_FORMAT: Final[str] = "wav"


# API响应状态码
class StatusCode(Enum):
    SUCCESS = 200
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_ERROR = 500
    SERVICE_UNAVAILABLE = 503


# 错误消息
ERROR_MESSAGES: Final[Dict[str, str]] = {
    "AUDIO_PROCESS_ERROR": "音频处理失败",
    "ASR_TIMEOUT": "语音识别超时",
    "TTS_TIMEOUT": "语音合成超时",
    "INVALID_COMMAND": "无效的指令",
    "REDIS_CONNECTION_ERROR": "Redis连接失败",
    "ALIYUN_SERVICE_ERROR": "阿里云服务调用失败",
    "DASHSCOPE_SERVICE_ERROR": "通义千问服务调用失败",
}