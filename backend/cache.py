"""
Module cache sử dụng Redis + fallback memory khi Redis lỗi.
Tối ưu cho chatbot multi-user, high concurrency.

Chức năng chính:
- Cache FAQ
- Cache embeddings
- Cache search results
- Cache chat responses (RAG)

Đảm bảo:
- Key ngắn gọn (hash)
- TTL linh hoạt
- Memory fallback khi Redis lỗi
- Thống kê hit/miss để monitor hiệu năng cache
"""
import asyncio
import hashlib
import json
import pickle
import time
from functools import lru_cache
from typing import Any, Dict, List, Optional, Union
import redis.asyncio as redis
from config import Config
from logger import get_logger

logger = get_logger("cache")

class RedisCache:
    """
    Wrapper Redis Cache tối ưu:
    - Dùng connection pool (tối ưu concurrency)
    - Nhận binary (decode_responses=False)
    - Pickle cho dữ liệu phức tạp
    - JSON cho dữ liệu đơn giản
    """
    
    def __init__(self, redis_url: str = None):
        self.redis_url = redis_url or Config.REDIS_URL
        self.redis_client: Optional[redis.Redis] = None
        self._connection_pool = None
        self._lock = asyncio.Lock()
        self.connected = False
    
    async def initialize(self) -> None:
        """Khởi tạo connection pool + test ping đến Redis."""
        try:
            # Cấu hình connection pool cho high concurrency
            pool_kwargs = {
                "max_connections": Config.REDIS_MAX_CONNECTIONS * 2,  # Balanced for concurrent users
                "retry_on_timeout": True,
                "retry_on_error": [redis.BusyLoadingError, redis.ConnectionError],
                "socket_keepalive": True,
                "health_check_interval": 30,
                # hiredis nếu available
                "connection_class": redis.Connection 
            }
            
            # Add password if configured
            if Config.REDIS_PASSWORD:
                pool_kwargs["password"] = Config.REDIS_PASSWORD
            
            self._connection_pool = redis.ConnectionPool.from_url(
                self.redis_url,
                **pool_kwargs
            )
            
            self.redis_client = redis.Redis(
                connection_pool=self._connection_pool,
                decode_responses=False,  # Keep binary for pickle
                socket_connect_timeout=2,  # Faster connection timeout
                socket_timeout=3,  # Faster operation timeout for concurrency
                retry_on_error=[redis.BusyLoadingError, redis.ConnectionError]
            )
            
            # Test connection with timeout
            await asyncio.wait_for(self.redis_client.ping(), timeout=5.0)
            self.connected = True
            logger.info(f"Redis cache initialized successfully (URL: {self.redis_url})")
            
        except asyncio.TimeoutError:
            logger.error("Redis connection timeout")
            self.connected = False
        except Exception as e:
            logger.error(f"Failed to initialize Redis cache: {e}")
            logger.warning("Falling back to in-memory cache")
            self.connected = False
    
    async def get(self, key: str) -> Optional[Any]:
        """GET 1 key từ Redis (binary → pickle decode)"""
        if not self.connected or not self.redis_client:
            return None
        
        try:
            data = await self.redis_client.get(key)
            
            if data:
                try:
                    value = pickle.loads(data)
                    logger.debug(f"Redis cache hit: {key}")
                    return value
                except (pickle.UnpicklingError, pickle.PickleError, AttributeError):
                    logger.warning(f"Corrupted cache entry removed: {key}")
                    await self.redis_client.delete(key)
                    return None
            
            logger.debug(f"Redis cache miss: {key}")
            return None
            
        except Exception as e:
            logger.error(f"Redis cache get error for key {key}: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """SET key-value vào Redis + TTL."""
        if not self.connected or not self.redis_client:
            return False
        
        try:
            if isinstance(value, (str, int, float, bool)):
                data = json.dumps(value).encode('utf-8')
            else:
                data = pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL)
            
            await self.redis_client.setex(key, ttl, data)
            
            logger.debug(f"Redis cache set: {key} (TTL: {ttl}s, Size: {len(data)} bytes)")
            return True
            
        except Exception as e:
            logger.error(f"Redis cache set error for key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Xóa 1 key khỏi Redis cache"""
        if not self.connected or not self.redis_client:
            return False
        
        try:
            result = await self.redis_client.delete(key)
            logger.debug(f"Redis cache delete: {key}")
            return bool(result)
        except Exception as e:
            logger.error(f"Redis cache delete error for key {key}: {e}")
            return False
    
    async def clear_pattern(self, pattern: str) -> int:
        """Xóa tất cả keys khớp pattern"""
        if not self.connected or not self.redis_client:
            return 0
        
        try:
            keys = await self.redis_client.keys(pattern)
            if keys:
                result = await self.redis_client.delete(*keys)
                logger.info(f"Redis cache cleared {result} keys matching pattern: {pattern}")
                return result
            return 0
        except Exception as e:
            logger.error(f"Redis cache clear pattern error: {e}")
            return 0
    
    async def clear_all(self) -> bool:
        """Xóa tất cả cache"""
        if not self.connected or not self.redis_client:
            return False
        
        try:
            await self.redis_client.flushdb()
            logger.info("Redis cache cleared completely")
            return True
        except Exception as e:
            logger.error(f"Redis cache clear all error: {e}")
            return False
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get Redis cache statistics"""
        if not self.connected or not self.redis_client:
            return {"connected": False}
        
        try:
            info = await self.redis_client.info()
            return {
                "connected": True,
                "used_memory": info.get("used_memory_human", "Unknown"),
                "total_keys": info.get("db0", {}).get("keys", 0),
                "hits": info.get("keyspace_hits", 0),
                "misses": info.get("keyspace_misses", 0),
                "hit_rate": round(
                    info.get("keyspace_hits", 0) / 
                    max(1, info.get("keyspace_hits", 0) + info.get("keyspace_misses", 0)) * 100, 
                    2
                )
            }
        except Exception as e:
            logger.error(f"Redis cache stats error: {e}")
            return {"connected": False, "error": str(e)}
    
    async def cleanup(self) -> None:
        """Cleanup Redis connection"""
        if self.redis_client:
            try:
                await self.redis_client.close()
                logger.info("Redis connection closed")
            except Exception as e:
                logger.error(f"Redis cleanup error: {e}")
        
        if self._connection_pool:
            try:
                await self._connection_pool.disconnect()
            except Exception as e:
                logger.error(f"Redis connection pool cleanup error: {e}")

# Fallback nếu Redis lỗi 
class MemoryCache:
    """Cache đơn giản dùng dict + FIFO eviction."""
    
    def __init__(self, maxsize: int = 100):
        self.maxsize = maxsize
        self.cache: Dict[str, Any] = {}
        self._lock = asyncio.Lock()
    
    async def get(self, key: str) -> Optional[Any]:
        """Lấy value từ memory cache"""
        async with self._lock:
            return self.cache.get(key)
    
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set value in memory cache"""
        async with self._lock:
            if len(self.cache) >= self.maxsize:
                # Remove oldest entry (simple FIFO)
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
            
            self.cache[key] = value
            return True
    
    async def delete(self, key: str) -> bool:
        """Xóa key khỏi memory cache"""
        async with self._lock:
            if key in self.cache:
                del self.cache[key]
                return True
            return False
    
    async def clear_all(self) -> bool:
        """Xóa tất cả cache"""
        async with self._lock:
            self.cache.clear()
            return True

class CacheManager:
    """
    Lớp quản lý Cache chính dùng trong API.
    - Redis là chính
    - Memory cache fallback
    - Thống kê performance
    - Build key với user_id (cá nhân hoá)
    """
    
    def __init__(self, redis_url: str = None):
        self.redis_cache = RedisCache(redis_url)
        
        self.memory_faq = MemoryCache(maxsize=Config.FAQ_CACHE_SIZE * 3)  # Increased for multi-user
        self.memory_embedding = MemoryCache(maxsize=Config.EMBEDDING_CACHE_SIZE * 3)  # Increased for multi-user
        self.memory_search = MemoryCache(maxsize=500)  # Increased for multi-user production
        
        # Cache statistics for monitoring
        self.stats = {
            "hits": 0,
            "misses": 0,
            "errors": 0,
            "total_requests": 0
        }
        
        self.initialized = False
    
    async def initialize(self) -> None:
        """Initialize cache manager"""
        await self.redis_cache.initialize()
        self.initialized = True
        logger.info("Cache manager initialized")
    
    def _hash_key(self, data: str) -> str:
        return hashlib.md5(data.encode('utf-8')).hexdigest()[:12]
    
    def _build_cache_key(self, prefix: str, content: str, user_id: str = None) -> str:
        """
        Build key dạng:
        → "user:{user_id}:response:abcd12"
        hoặc
        → "faq:abcd12"
        """
        base_key = f"{prefix}:{self._hash_key(content)}"
        if user_id:
            base_key = f"user:{user_id}:{base_key}"
        return base_key
    
    async def _update_stats(self, hit: bool, error: bool = False) -> None:
        """Update cache statistics for monitoring"""
        self.stats["total_requests"] += 1
        if error:
            self.stats["errors"] += 1
        elif hit:
            self.stats["hits"] += 1
        else:
            self.stats["misses"] += 1
    
    async def _get_with_fallback(self, key: str, fallback_cache: MemoryCache) -> Optional[Any]:
        """Lấy value với Redis chính, fallback memory, và thống kê"""
        try:
            # Try Redis first
            if self.redis_cache.connected:
                value = await self.redis_cache.get(key)
                if value is not None:
                    await self._update_stats(hit=True)
                    return value
            
            # Fallback to memory cache
            value = await fallback_cache.get(key)
            if value is not None:
                await self._update_stats(hit=True)
                return value
            
            await self._update_stats(hit=False)
            return None
            
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            await self._update_stats(hit=False, error=True)
            return None
    
    async def _set_with_fallback(
        self, 
        key: str, 
        value: Any, 
        fallback_cache: MemoryCache, 
        ttl: int
    ) -> bool:
        """Set value in Redis primary, memory fallback, with error handling"""
        try:
            # Try Redis first
            redis_success = False
            if self.redis_cache.connected:
                redis_success = await self.redis_cache.set(key, value, ttl)
            
            # Always cache in memory as fallback
            if not redis_success:
                await fallback_cache.set(key, value)
                logger.debug(f"Using memory fallback for key: {key}")
            
            return True
            
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            await self._update_stats(hit=False, error=True)
            return False
    
    
    async def get_faq_answer(self, question: str, user_id: str = None) -> Optional[str]:
        """Get FAQ answer from cache with optional user context"""
        key = self._build_cache_key("faq", question, user_id)
        return await self._get_with_fallback(key, self.memory_faq)
    
    async def set_faq_answer(self, question: str, answer: str, user_id: str = None) -> bool:
        """Cache FAQ answer with 2 hours TTL for production"""
        key = self._build_cache_key("faq", question, user_id)
        return await self._set_with_fallback(key, answer, self.memory_faq, 7200)  # 2 hours
    
    async def get_embedding(self, text: str, user_id: str = None) -> Optional[List[float]]:
        """Get embedding from cache - embeddings are user-agnostic"""
        key = self._build_cache_key("embed", text)  # No user_id for embeddings
        return await self._get_with_fallback(key, self.memory_embedding)
    
    async def set_embedding(self, text: str, embedding: List[float]) -> bool:
        """Cache embedding with 24 hours TTL (expensive operations)"""
        key = self._build_cache_key("embed", text)
        return await self._set_with_fallback(key, embedding, self.memory_embedding, 86400)  # 24 hours
    
    async def get_search_results(self, query: str, filters: str = "", user_id: str = None) -> Optional[List[Any]]:
        """Get search results from cache with user context"""
        cache_data = query + filters
        key = self._build_cache_key("search", cache_data, user_id)
        return await self._get_with_fallback(key, self.memory_search)
    
    async def set_search_results(self, query: str, filters: str, results: List[Any], user_id: str = None) -> bool:
        """Cache search results with 1 hour TTL"""
        cache_data = query + filters
        key = self._build_cache_key("search", cache_data, user_id)
        return await self._set_with_fallback(key, results, self.memory_search, 3600)  # 1 hour
    
    async def get_chat_response(self, question: str, history_hash: str, user_id: str = None) -> Optional[Dict[str, Any]]:
        """Get complete chat response from cache"""
        cache_data = f"{question}|{history_hash}"
        key = self._build_cache_key("response", cache_data, user_id)
        return await self._get_with_fallback(key, self.memory_search)
    
    async def set_chat_response(self, question: str, history_hash: str, response: Dict[str, Any], user_id: str = None) -> bool:
        """Cache complete chat response with 2 hours TTL for better hit rate"""
        cache_data = f"{question}|{history_hash}"
        key = self._build_cache_key("response", cache_data, user_id)
        return await self._set_with_fallback(key, response, self.memory_search, 7200)  # 2 hours for multi-user optimization
    
    # General Cache Methods
    async def get(self, key: str) -> Optional[Any]:
        """Get any value from cache"""
        return await self.redis_cache.get(key) if self.redis_cache.connected else None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set any value in cache"""
        if self.redis_cache.connected:
            return await self.redis_cache.set(key, value, ttl)
        return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if self.redis_cache.connected:
            return await self.redis_cache.delete(key)
        return False
    
    async def clear(self) -> None:
        """Xóa tất cả cache"""
        if self.redis_cache.connected:
            await self.redis_cache.clear_all()
        
        await self.memory_faq.clear_all()
        await self.memory_embedding.clear_all()
        await self.memory_search.clear_all()
        
        logger.info("All caches cleared")
    
    async def clear_faq_cache(self) -> None:
        """Xóa cache FAQ"""
        if self.redis_cache.connected:
            await self.redis_cache.clear_pattern("faq:*")
        await self.memory_faq.clear_all()
        logger.info("FAQ cache cleared")
    
    async def clear_embedding_cache(self) -> None:
        """Xóa cache embedding"""
        if self.redis_cache.connected:
            await self.redis_cache.clear_pattern("embed:*")
        await self.memory_embedding.clear_all()
        logger.info("Embedding cache cleared")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Lấy thống kê cache tổng hợp để giám sát"""
        redis_stats = await self.redis_cache.get_stats()
        
        # Tính tỷ lệ hit    
        total = self.stats["total_requests"]
        hit_rate = round((self.stats["hits"] / max(1, total)) * 100, 2)
        error_rate = round((self.stats["errors"] / max(1, total)) * 100, 2)
        
        stats = {
            "redis": redis_stats,
            "memory": {
                "faq_entries": len(self.memory_faq.cache),
                "embedding_entries": len(self.memory_embedding.cache),
                "search_entries": len(self.memory_search.cache)
            },
            "performance": {
                "total_requests": total,
                "cache_hits": self.stats["hits"],
                "cache_misses": self.stats["misses"],
                "cache_errors": self.stats["errors"],
                "hit_rate_percent": hit_rate,
                "error_rate_percent": error_rate
            }
        }
        return stats
    
    async def warm_up_cache(self) -> None:
        """Warm up cache with frequently accessed data"""
        try:
            # Pre-load FAQ data
            from cache import get_faq_data
            faq_data = get_faq_data()
            
            for faq in faq_data[:20]:  # Top 20 FAQs
                question = faq.get("question", "")
                answer = faq.get("answer", "")
                if question and answer:
                    await self.set_faq_answer(question, answer)
            
            logger.info(f"Cache warmed up with {len(faq_data)} FAQ entries")
            
        except Exception as e:
            logger.error(f"Cache warm-up error: {e}")
    
    async def reset_stats(self) -> None:
        """Reset cache statistics"""
        self.stats = {"hits": 0, "misses": 0, "errors": 0, "total_requests": 0}
        logger.info("Cache statistics reset")
    
    async def cleanup(self) -> None:
        """Cleanup all cache resources"""
        await self.redis_cache.cleanup()
        logger.info("Cache manager cleanup completed")

cache_manager = CacheManager()

@lru_cache(maxsize=1)
def get_faq_data() -> List[Dict]:
    """Load FAQ data with LRU caching (static data)"""
    from pathlib import Path
    
    backend_dir = Path(__file__).parent
    faq_file_path = backend_dir.parent / "data" / "faq_data.json"
    
    if not faq_file_path.exists():
        faq_file_path = Path("/data/faq_data.json")  # Docker volume mount
        if not faq_file_path.exists():
            faq_file_path = Path("../data/faq_data.json")  # Relative fallback
    
    try:
        with open(faq_file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} FAQ entries from {faq_file_path}")
        return data
    except Exception as e:
        logger.warning(f"Failed to load FAQ data from {faq_file_path}: {e}")
        logger.info("Using fallback sample FAQ data")
        return [
            {
                "question": "MobiFone Cloud là gì?",
                "answer": "MobiFone Cloud là dịch vụ điện toán đám mây của MobiFone, cung cấp các giải pháp Cloud Server, Cloud Storage, và các dịch vụ cloud khác."
            },
            {
                "question": "Giá cước Cloud Server như thế nào?",
                "answer": "Giá cước Cloud Server phụ thuộc vào cấu hình CPU, RAM, Storage. Vui lòng liên hệ hotline để được tư vấn chi tiết."
            },
            {
                "question": "Cách đăng ký dịch vụ Cloud Storage?",
                "answer": "Bạn có thể đăng ký dịch vụ Cloud Storage qua website chính thức hoặc liên hệ hotline hỗ trợ."
            }
        ]

@lru_cache(maxsize=1)
def get_addon_items() -> Dict[str, str]:
    """Get addon items mapping with LRU caching"""
    return {
        "cpu": "CPU",
        "ram": "RAM", 
        "ssd": "Ổ cứng SSD",
        "hdd": "Ổ cứng HDD",
        "ip": "IP public",
        "ip công cộng": "IP public",
        "backup": "Backup",
    }