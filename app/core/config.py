from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    app_name: str = "hear_ai"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    
    # FastAPI配置
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False
    
    # 阿里云语音服务配置
    aliyun_access_key_id: str
    aliyun_access_key_secret: str
    aliyun_region_id: str = "cn-shanghai"
    
    # 通义千问API配置
    dashscope_api_key: str
    
    # Redis配置
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: Optional[str] = None
    redis_db: int = 0
    
    # 数据库配置
    database_url: str = "postgresql://user:password@localhost/hear_ai"
    
    # 文件上传配置
    max_file_size: int = 10485760  # 10MB
    upload_dir: str = "uploads"
    
    # 音频处理配置
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局设置实例
settings = Settings()