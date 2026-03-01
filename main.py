import os
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from app.core.config import settings
from app.api.headset_ai import router as headset_ai_router


def create_app() -> FastAPI:
    """创建FastAPI应用"""
    
    # 创建FastAPI实例
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="智能耳机AI后端服务",
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
    )
    
    # 配置CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 在生产环境中应该配置具体的域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 确保必要的目录存在
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs("static/tts", exist_ok=True)
    
    # 挂载静态文件
    app.mount("/static", StaticFiles(directory="static"), name="static")
    
    # 注册路由
    app.include_router(headset_ai_router)
    
    # 根路径健康检查
    @app.get("/")
    async def root():
        return {
            "message": "智能耳机AI服务运行中",
            "version": settings.app_version,
            "status": "healthy"
        }
    
    # 健康检查接口
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "hear-ai"}
    
    return app


def main():
    """主函数"""
    
    # 配置日志
    logger.add(
        "logs/app.log",
        rotation="500 MB",
        retention="10 days",
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}"
    )
    
    logger.info(f"启动 {settings.app_name} v{settings.app_version}")
    logger.info(f"运行在 {settings.host}:{settings.port}")
    
    # 创建应用
    app = create_app()
    
    # 启动服务器
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    main()