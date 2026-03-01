# Hear AI - 智能耳机AI后端服务

基于FastAPI的智能耳机语音助手后端服务，集成阿里云语音识别(ASR)、通义千问大模型(LLM)、阿里云语音合成(TTS)等AI能力，为用户提供智能语音交互体验。

## 🌟 功能特性

### 🎤 语音交互
- **语音识别(ASR)**: 支持多种音频格式，自动转换为16kHz单声道WAV
- **语音合成(TTS)**: 自然流畅的中文女声合成，支持语速调节
- **多格式支持**: WAV、MP3、FLAC、M4A等主流音频格式

### 🧠 智能理解
- **意图识别**: 智能识别用户语音意图（音量控制、降噪开关、蓝牙配对等）
- **本地规则匹配**: 优先本地快速匹配，提升响应速度
- **LLM智能理解**: 复杂场景下调用通义千问进行智能分析

### ⚡ 性能优化
- **Redis缓存**: 高频问答缓存，7天过期时间
- **异步处理**: 基于async/await的异步API设计
- **错误重试**: 自动重试机制，提升服务稳定性

### 🎯 支持的指令
- **音量控制**: 调高音量、调低音量、声音大一点、音量减小等
- **降噪控制**: 开启降噪、关闭降噪、打开主动降噪等
- **蓝牙配对**: 蓝牙配对、连接蓝牙、配对设备等

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Redis 5.0+
- 阿里云账号（获取AccessKey和DashScope API Key）

### 安装配置

1. **克隆项目**
```bash
git clone <repository-url>
cd hear_ai
```

2. **创建虚拟环境**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的API密钥和配置信息
```

5. **创建必要目录**
```bash
mkdir -p uploads logs static/tts
```

6. **启动服务**
```bash
python main.py
# 或使用uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

7. **访问API文档**
- Swagger文档: http://localhost:8000/docs
- ReDoc文档: http://localhost:8000/redoc

## 📋 API接口

### 音频处理接口

#### POST /api/headset-ai/process
处理用户上传的音频文件，返回识别结果和指令。

**请求参数:**
- `audio_file` (File): 音频文件 (支持WAV, MP3, FLAC, M4A格式，最大10MB)

**响应格式:**
```json
{
  "status": "success",
  "command_code": "VOLUME_UP",
  "tts_audio_url": "/static/tts/tts_abc123.wav",
  "raw_answer": "已为您调高音量"
}
```

**状态码说明:**
- `success`: 处理成功
- `failed`: 处理失败
- `timeout`: 处理超时

#### GET /api/headset-ai/health
健康检查接口

**响应:**
```json
{
  "status": "healthy",
  "service": "headset-ai"
}
```

## 🏗️ 项目架构

```
hear_ai/
├── app/
│   ├── api/              # API路由层
│   │   ├── __init__.py
│   │   └── headset_ai.py # 主要API接口
│   ├── core/             # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py     # 配置管理
│   │   └── constants.py  # 常量定义
│   ├── service/           # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── asr_service.py   # 语音识别服务
│   │   ├── llm_service.py   # 大模型服务
│   │   ├── tts_service.py    # 语音合成服务
│   │   └── command_service.py # 指令处理服务
│   ├── utils/             # 工具函数
│   │   ├── __init__.py
│   │   ├── text_normalizer.py # 文本标准化
│   │   └── redis_cache.py     # Redis缓存
│   └── models/            # 数据模型
│       └── __init__.py
├── config/                # 配置文件
├── logs/                  # 日志文件
├── static/                # 静态文件（TTS音频）
├── tests/                 # 测试文件
├── uploads/               # 文件上传目录
├── requirements.txt       # 项目依赖
├── .env                   # 环境变量（运行时生成）
├── .env.example          # 环境变量示例
├── .gitignore            # Git忽略文件
└── main.py               # 应用入口
```

## 🔧 环境配置

### 阿里云配置
```env
# 阿里云语音服务配置
ALIYUN_ACCESS_KEY_ID=your_access_key_id
ALIYUN_ACCESS_KEY_SECRET=your_access_key_secret
ALIYUN_REGION_ID=cn-shanghai

# 通义千问API配置
DASHSCOPE_API_KEY=your_dashscope_api_key
```

### Redis配置
```env
# Redis连接信息
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
```

### 应用配置
```env
# FastAPI服务配置
APP_NAME=hear_ai
APP_VERSION=1.0.0
DEBUG=false
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000

# 文件上传限制
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_DIR=uploads

# 音频处理参数
AUDIO_SAMPLE_RATE=16000
AUDIO_CHANNELS=1
```

## 🧪 使用示例

### Python客户端示例
```python
import requests

# 上传音频文件
with open('test.wav', 'rb') as f:
    files = {'audio_file': f}
    response = requests.post('http://localhost:8000/api/headset-ai/process', files=files)

result = response.json()
print(f"识别结果: {result['raw_answer']}")
print(f"指令码: {result['command_code']}")
if result['tts_audio_url']:
    print(f"TTS音频: http://localhost:8000{result['tts_audio_url']}")
```

### curl命令示例
```bash
# 处理音频文件
curl -X POST -F "audio_file=@test.wav" http://localhost:8000/api/headset-ai/process

# 健康检查
curl http://localhost:8000/health
```

## 🎯 支持的语音指令

### 音量控制
- "调高音量" / "增大音量" / "声音大一点"
- "调低音量" / "减小音量" / "声音小一点"
- "volume up" / "volume down"

### 降噪控制
- "开启降噪" / "打开降噪" / "降噪开启"
- "关闭降噪" / "关掉降噪" / "降噪关闭"
- "anc on" / "anc off"

### 蓝牙配对
- "蓝牙配对" / "配对蓝牙" / "连接蓝牙"
- "bt pair" / "bluetooth pair"

## 🔍 开发指南

### 添加新的语音指令
1. 在 `app/core/constants.py` 中的 `HEADPHONE_COMMAND_MAP` 添加映射
2. 在 `app/service/command_service.py` 的本地规则中添加关键词
3. 更新LLM的Prompt模板以识别新指令

### 自定义TTS声音
修改 `app/service/tts_service.py` 中的 `voice_type` 参数：
- `xiaoyun`: 标准女声（默认）
- `xiaogang`: 标准男声
- 其他声音可在阿里云控制台查看

### 调整缓存策略
在 `app/utils/redis_cache.py` 中修改 `FAQ_CACHE_EXPIRE_TIME` 常量：
```python
FAQ_CACHE_EXPIRE_TIME = 86400  # 单位：秒，默认7天
```

## 🐛 常见问题

### Q: 语音识别准确率不高？
A: 确保音频质量良好，建议采样率16kHz，单声道。可以在阿里云控制台调整ASR参数。

### Q: 如何处理网络超时？
A: 系统已内置3秒超时和1次重试机制。可在对应服务文件中调整 `ASR_TIMEOUT` 和 `TTS_TIMEOUT` 参数。

### Q: Redis连接失败怎么办？
A: 检查Redis服务是否启动，确认配置信息正确。系统会在Redis不可用时降级处理，但会失去缓存功能。

### Q: 支持哪些音频格式？
A: 支持WAV、MP3、FLAC、M4A格式，系统会自动转换为16kHz单声道WAV进行处理。

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [阿里云智能语音交互](https://www.aliyun.com/product/nls) - 提供语音识别与合成服务
- [通义千问](https://tongyi.aliyun.com/) - 提供大语言模型能力
- [FastAPI](https://fastapi.tiangolo.com/) - 现代、快速的Web框架
- [Redis](https://redis.io/) - 高性能缓存数据库

## 📞 联系方式

如有问题或建议，欢迎通过以下方式联系：
- 提交 Issue
- 发送邮件至: developer@hear-ai.com

---

**⭐ 如果这个项目对你有帮助，请给个Star支持一下！**