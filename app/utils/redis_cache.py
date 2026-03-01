import json
import redis
from typing import Optional, Any
from datetime import timedelta
from loguru import logger
from app.core.config import settings
from app.core.constants import CACHE_KEY_PREFIX, FAQ_CACHE_EXPIRE_TIME


class RedisCache:
    """Redis缓存管理器"""
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self._connect()
    
    def _connect(self):
        """建立Redis连接"""
        try:
            self.redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                password=settings.redis_password,
                db=settings.redis_db,
                decode_responses=True,  # 自动解码响应
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
            # 测试连接
            self.redis_client.ping()
            logger.info("Redis连接成功")
        except redis.ConnectionError as e:
            logger.error(f"Redis连接失败: {e}")
            self.redis_client = None
        except Exception as e:
            logger.error(f"Redis连接异常: {e}")
            self.redis_client = None
    
    def is_connected(self) -> bool:
        """检查Redis是否连接"""
        return self.redis_client is not None
    
    def _get_cache_key(self, key: str) -> str:
        """生成缓存键"""
        return f"{CACHE_KEY_PREFIX}{key}"
    
    def get_cached_answer(self, question: str) -> Optional[str]:
        """
        从缓存获取问答答案
        
        Args:
            question: 问题文本
            
        Returns:
            缓存的答案，如果不存在返回None
        """
        if not self.is_connected():
            logger.warning("Redis未连接，无法获取缓存")
            return None
            
        try:
            cache_key = self._get_cache_key(question)
            cached_data = self.redis_client.get(cache_key)
            
            if cached_data:
                logger.info(f"缓存命中: {question}")
                return cached_data
            else:
                logger.info(f"缓存未命中: {question}")
                return None
                
        except redis.RedisError as e:
            logger.error(f"获取缓存失败: {e}")
            return None
        except Exception as e:
            logger.error(f"获取缓存异常: {e}")
            return None
    
    def set_cached_answer(self, question: str, answer: str, expire_time: int = FAQ_CACHE_EXPIRE_TIME) -> bool:
        """
        将问答答案存入缓存
        
        Args:
            question: 问题文本
            answer: 答案文本
            expire_time: 过期时间（秒），默认7天
            
        Returns:
            是否成功存入缓存
        """
        if not self.is_connected():
            logger.warning("Redis未连接，无法设置缓存")
            return False
            
        try:
            cache_key = self._get_cache_key(question)
            result = self.redis_client.setex(
                cache_key, 
                expire_time, 
                answer
            )
            
            if result:
                logger.info(f"缓存设置成功: {question}")
                return True
            else:
                logger.error(f"缓存设置失败: {question}")
                return False
                
        except redis.RedisError as e:
            logger.error(f"设置缓存失败: {e}")
            return False
        except Exception as e:
            logger.error(f"设置缓存异常: {e}")
            return False
    
    def delete_cached_answer(self, question: str) -> bool:
        """
        删除缓存的问答答案
        
        Args:
            question: 问题文本
            
        Returns:
            是否成功删除
        """
        if not self.is_connected():
            logger.warning("Redis未连接，无法删除缓存")
            return False
            
        try:
            cache_key = self._get_cache_key(question)
            result = self.redis_client.delete(cache_key)
            
            if result > 0:
                logger.info(f"缓存删除成功: {question}")
                return True
            else:
                logger.info(f"缓存不存在: {question}")
                return False
                
        except redis.RedisError as e:
            logger.error(f"删除缓存失败: {e}")
            return False
        except Exception as e:
            logger.error(f"删除缓存异常: {e}")
            return False
    
    def clear_all_cache(self) -> bool:
        """
        清空所有缓存
        
        Returns:
            是否成功清空
        """
        if not self.is_connected():
            logger.warning("Redis未连接，无法清空缓存")
            return False
            
        try:
            # 使用通配符删除所有相关缓存
            pattern = f"{CACHE_KEY_PREFIX}*"
            keys = self.redis_client.keys(pattern)
            
            if keys:
                result = self.redis_client.delete(*keys)
                logger.info(f"清空了 {result} 个缓存项")
                return True
            else:
                logger.info("没有需要清空的缓存")
                return True
                
        except redis.RedisError as e:
            logger.error(f"清空缓存失败: {e}")
            return False
        except Exception as e:
            logger.error(f"清空缓存异常: {e}")
            return False
    
    def get_cache_stats(self) -> dict:
        """
        获取缓存统计信息
        
        Returns:
            缓存统计信息
        """
        if not self.is_connected():
            return {"connected": False, "error": "Redis未连接"}
            
        try:
            pattern = f"{CACHE_KEY_PREFIX}*"
            keys = self.redis_client.keys(pattern)
            
            return {
                "connected": True,
                "total_cached_questions": len(keys),
                "cache_key_pattern": pattern
            }
        except Exception as e:
            logger.error(f"获取缓存统计失败: {e}")
            return {"connected": True, "error": str(e)}


# 创建全局缓存实例
cache_manager = RedisCache()

def get_cached_answer(question: str) -> Optional[str]:
    """
    从缓存获取问答答案（便捷函数）
    
    Args:
        question: 问题文本
        
    Returns:
        缓存的答案，如果不存在返回None
    """
    return cache_manager.get_cached_answer(question)

def set_cached_answer(question: str, answer: str, expire_time: int = FAQ_CACHE_EXPIRE_TIME) -> bool:
    """
    将问答答案存入缓存（便捷函数）
    
    Args:
        question: 问题文本
        answer: 答案文本
        expire_time: 过期时间（秒），默认7天
        
    Returns:
        是否成功存入缓存
    """
    return cache_manager.set_cached_answer(question, answer, expire_time)