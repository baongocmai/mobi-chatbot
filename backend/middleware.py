"""
Middleware bao gồm:
- Rate limiting dạng sliding window (Redis)
- Dynamic concurrency control (Semaphore)
- Fallback in-memory khi Redis lỗi
- Structured logging + metrics
- Bypass logic cho test, nội bộ
"""
import asyncio
import json
import time
import psutil
import uuid
from typing import Dict, Optional, Any
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from logger import get_logger

logger = get_logger("middleware")

class ProductionConcurrencyMiddleware(BaseHTTPMiddleware):
    """
    Middleware xử lý:
    - Kiểm soát lượng request song song bằng asyncio.Semaphore
    - Chặn flood request bằng rate limiting sliding window (Redis)
    - Fallback sang in-memory nếu Redis gặp lỗi
    - Logging: request_id, processing time, server_load
    - Hoạt động trong môi trường 200–300 user đồng thời
    """
    
    def __init__(self, app, base_concurrent: int = 500, user_rate_limit: int = 120, global_rate_limit: int = 6000):
        super().__init__(app)
        
        self.base_concurrent = base_concurrent
        self.user_rate_limit = user_rate_limit          # 120 requests/minute per user 
        self.global_rate_limit = global_rate_limit      # 6000 requests/minute global 
        self.rate_window = 60                           # 60 seconds window
        self.redis_ttl = 90                             # 90 seconds TTL for Redis keys
        
        cpu_count = psutil.cpu_count() or 4
        self.effective_limit = min(cpu_count * 20, 800)  # Max 800 concurrent
        logger.info(f"Dynamic concurrency: {self.effective_limit} (CPU cores: {cpu_count})")
        
        self.concurrency_semaphore = asyncio.Semaphore(self.effective_limit)
        
        self.redis_client = None
        self.redis_available = False
        self._init_redis_connection()
        
        self.memory_user_requests: Dict[str, list] = {}
        self.memory_global_requests = []
        self.memory_lock = asyncio.Lock()
        
        self.stats = {
            "total_requests": 0,
            "rate_limited_requests": 0,
            "concurrent_rejected": 0,
            "bypass_used": 0,
            "redis_errors": 0,
            "avg_processing_time": 0.0
        }
        self.request_times = []
        
        self.active_requests = set()
        self.last_cleanup = time.time()
    
    def _init_redis_connection(self):
        """Khởi tạo Redis để dùng ZSET sliding window cho rate limiting."""
        try:
            import redis.asyncio as redis
            from config import Config
            
            self.redis_client = redis.from_url(
                Config.REDIS_URL,
                password=Config.REDIS_PASSWORD,
                decode_responses=True,
                socket_timeout=2.0,
                socket_connect_timeout=2.0,
                retry_on_timeout=True
            )
            self.redis_available = True
            logger.info("Redis connection initialized for sliding window rate limiting")
            
        except Exception as e:
            logger.warning(f"Redis not available, using in-memory fallback: {e}")
            self.redis_available = False
    
    async def dispatch(self, request: Request, call_next):
        """
        Pipeline xử lý request:
        1. Bỏ qua health check
        2. Tạo request_id
        3. Extract user_id
        4. Kiểm soát concurrency bằng Semaphore
        5. Rate limiting (Redis → fallback memory)
        6. Xử lý request
        7. Ghi log, thêm headers, cập nhật metrics
        """
        if self._should_skip_middleware(request):
            return await call_next(request)
        
        # Generate request ID
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id
        start_time = time.time()
        
        try:
            # Extract user context
            user_id = await self._extract_user_id(request)
            bypass_enabled = self._check_bypass_conditions(request, user_id)
            
            # Concurrency control
            try:
                await asyncio.wait_for(
                    self.concurrency_semaphore.acquire(),
                    timeout=0.3  # Quick timeout to avoid blocking
                )
                self.active_requests.add(request_id)
                
            except asyncio.TimeoutError:
                self.stats["concurrent_rejected"] += 1
                logger.warning(f"Concurrency limit reached: {self.effective_limit}")
                
                return Response(
                    content=json.dumps({
                        "error": "Server at capacity",
                        "message": "Hệ thống đang quá tải, vui lòng thử lại sau",
                        "request_id": request_id,
                        "retry_after": 2
                    }),
                    status_code=503,
                    media_type="application/json",
                    headers={"Retry-After": "2"}
                )
            
            try:
                # Rate limiting
                if not bypass_enabled:
                    rate_limit_result = await self._check_rate_limits(user_id, request_id)
                    
                    if not rate_limit_result["allowed"]:
                        self.stats["rate_limited_requests"] += 1
                        
                        # Only return 429 for severe violations (>150% of limit)
                        if rate_limit_result["severity"] == "severe":
                            logger.warning(f"Severe rate limit violation: user={user_id}, count={rate_limit_result['current_count']}")
                            
                            return Response(
                                content=json.dumps({
                                    "error": "Rate limit exceeded",
                                    "message": "Quá nhiều yêu cầu. Vui lòng chờ một chút.",
                                    "request_id": request_id,
                                    "retry_after": rate_limit_result["retry_after"],
                                    "current_count": rate_limit_result["current_count"],
                                    "limit": rate_limit_result["limit"]
                                }),
                                status_code=429,
                                media_type="application/json",
                                headers={
                                    "Retry-After": str(rate_limit_result["retry_after"]),
                                    "X-RateLimit-Limit": str(rate_limit_result["limit"]),
                                    "X-RateLimit-Remaining": str(max(0, rate_limit_result["limit"] - rate_limit_result["current_count"])),
                                    "X-RateLimit-Reset": str(int(time.time() + rate_limit_result["retry_after"]))
                                }
                            )
                else:
                    self.stats["bypass_used"] += 1
                    logger.debug(f"Rate limit bypass used: user={user_id}")
                
                # Process request
                response = await call_next(request)
                processing_time = (time.time() - start_time) * 1000
                
                # Add performance headers
                response.headers["X-Processing-Time"] = f"{processing_time:.1f}ms"
                response.headers["X-Request-ID"] = request_id
                response.headers["X-Server-Load"] = f"{len(self.active_requests)}/{self.effective_limit}"
                response.headers["X-Rate-Limit-Bypass"] = "1" if bypass_enabled else "0"
                
                # Update metrics
                self.stats["total_requests"] += 1
                self._update_performance_metrics(processing_time)
                
                # Structured logging
                logger.info(f"Request completed: id={request_id}, user={user_id}, time={processing_time:.1f}ms, path={request.url.path}")
                
                return response
                
            finally:
                # Ensure semaphore release
                try:
                    self.concurrency_semaphore.release()
                    self.active_requests.discard(request_id)
                except Exception as e:
                    logger.error(f"Error releasing semaphore: {e}")
                
        except Exception as e:
            # Handle unexpected errors
            processing_time = (time.time() - start_time) * 1000
            logger.error(f"Middleware error: id={request_id}, error={e}, time={processing_time:.1f}ms", exc_info=True)
            
            # Return 500 with structured error
            return Response(
                content=json.dumps({
                    "error": "Middleware error",
                    "message": "Lỗi hệ thống. Vui lòng thử lại.",
                    "request_id": request_id
                }),
                status_code=500,
                media_type="application/json"
            )
    
    def _should_skip_middleware(self, request: Request) -> bool:
        """Bỏ qua kiểm soát cho các endpoint health check."""
        skip_paths = {
            "/health", "/api/v1/health", "/health/ready", "/health/live",
            "/metrics", "/", "/docs", "/redoc", "/openapi.json"
        }
        return request.url.path in skip_paths
    
    async def _extract_user_id(self, request: Request) -> str:
        """Trích user_id từ query → header → JSON body → IP."""
        try:
            if "user_id" in request.query_params:
                return request.query_params["user_id"]
            
            if "X-User-ID" in request.headers:
                return request.headers["X-User-ID"]
            
            try:
                if request.headers.get("content-type", "").startswith("application/json"):
                    # This is safe as FastAPI will re-parse the body later
                    body = await request.body()
                    if body:
                        import json
                        data = json.loads(body.decode())
                        if isinstance(data, dict) and "user_id" in data:
                            return data["user_id"]
            except:
                pass  # Ignore JSON parsing errors
            
            return f"ip_{request.client.host}" if request.client else "unknown"
            
        except Exception as e:
            logger.warning(f"Error extracting user_id: {e}")
            return "error_user"
    
    def _check_bypass_conditions(self, request: Request, user_id: str) -> bool:
        """Cho phép bỏ qua rate limit cho test user, special header, internal UA."""
        if user_id and ("test" in user_id.lower() or user_id.startswith("test_")):
            return True
        
        if request.headers.get("X-BYPASS-RATE-LIMIT") == "1":
            return True
        
        if request.headers.get("User-Agent", "").startswith("internal-"):
            return True
        
        return False
    
    async def _check_rate_limits(self, user_id: str, request_id: str) -> Dict[str, Any]:
        """Gọi Redis rate limit hoặc fallback in-memory khi lỗi."""
        current_time = time.time()
        window_start = current_time - self.rate_window
        
        try:
            if self.redis_available and self.redis_client:
                return await self._redis_rate_limit_check(user_id, current_time, window_start)
            else:
                return await self._memory_rate_limit_check(user_id, current_time, window_start)
                
        except Exception as e:
            logger.error(f"Rate limiting error: {e}")
            self.stats["redis_errors"] += 1
            
            return {
                "allowed": True,
                "current_count": 0,
                "limit": self.user_rate_limit,
                "severity": "none",
                "retry_after": 60
            }
    
    async def _redis_rate_limit_check(self, user_id: str, current_time: float, window_start: float) -> Dict[str, Any]:
        """
        Rate limiting bằng Redis ZSET:
        - ZADD timestamp
        - ZREMRANGEBYSCORE để xoá timestamp cũ
        - ZCOUNT trong window để kiểm tra
        Pipeline giúp tăng tốc đáng kể.
        """
        user_key = f"rate_limit:user:{user_id}"
        global_key = "rate_limit:global"
        
        pipe = self.redis_client.pipeline()
        
        pipe.zadd(user_key, {str(current_time): current_time})
        pipe.zremrangebyscore(user_key, "-inf", window_start)
        pipe.zcount(user_key, window_start, "+inf")
        pipe.expire(user_key, self.redis_ttl)
        
        pipe.zadd(global_key, {str(current_time): current_time})
        pipe.zremrangebyscore(global_key, "-inf", window_start)
        pipe.zcount(global_key, window_start, "+inf")
        pipe.expire(global_key, self.redis_ttl)
        
        results = await pipe.execute()
        
        user_count = results[2]  # ZCOUNT result for user
        global_count = results[6]  # ZCOUNT result for global
        
        user_violated = user_count > self.user_rate_limit
        global_violated = global_count > self.global_rate_limit
        
        if user_violated and user_count > (self.user_rate_limit * 1.5):
            severity = "severe"  # >150% of limit
        elif user_violated or global_violated:
            severity = "moderate"  # 100-150% of limit
        else:
            severity = "none"
        
        allowed = severity != "severe"
        
        return {
            "allowed": allowed,
            "current_count": max(user_count, global_count),
            "limit": self.user_rate_limit,
            "severity": severity,
            "retry_after": 30 if severity == "severe" else 60
        }
    
    async def _memory_rate_limit_check(self, user_id: str, current_time: float, window_start: float) -> Dict[str, Any]:
        """Fallback đơn giản khi Redis lỗi."""
        async with self.memory_lock:
            # Clean old entries
            if user_id not in self.memory_user_requests:
                self.memory_user_requests[user_id] = []
            
            user_requests = self.memory_user_requests[user_id]
            user_requests[:] = [t for t in user_requests if t >= window_start]
            
            # Clean global entries
            self.memory_global_requests[:] = [t for t in self.memory_global_requests if t >= window_start]
            
            # Add current request
            user_requests.append(current_time)
            self.memory_global_requests.append(current_time)
            
            # Check limits
            user_count = len(user_requests)
            global_count = len(self.memory_global_requests)
            
            user_violated = user_count > self.user_rate_limit
            global_violated = global_count > self.global_rate_limit
            
            # Determine severity (more lenient in memory mode)
            if user_violated and user_count > (self.user_rate_limit * 2.0):
                severity = "severe"  # >200% of limit in memory mode
            elif user_violated or global_violated:
                severity = "moderate"
            else:
                severity = "none"
            
            allowed = severity != "severe"
            
            return {
                "allowed": allowed,
                "current_count": max(user_count, global_count),
                "limit": self.user_rate_limit,
                "severity": severity,
                "retry_after": 30 if severity == "severe" else 60
            }
    
    def _update_performance_metrics(self, processing_time: float):
        """Cập nhật trung bình thời gian xử lý + log định kỳ."""
        self.request_times.append(processing_time)
        
        # Keep only last 1000 requests for average calculation
        if len(self.request_times) > 1000:
            self.request_times = self.request_times[-1000:]
        
        # Update running average
        self.stats["avg_processing_time"] = sum(self.request_times) / len(self.request_times)
        
        # Periodic cleanup and logging
        if time.time() - self.last_cleanup > 300:  # Every 5 minutes
            self._log_performance_stats()
            self.last_cleanup = time.time()
    
    def _log_performance_stats(self):
        """Log thống kê tổng hợp mỗi 5 phút."""
        hit_rate = (self.stats["rate_limited_requests"] / max(1, self.stats["total_requests"])) * 100
        
        logger.info(f"Middleware Performance Stats:")
        logger.info(f"   Total Requests: {self.stats['total_requests']}")
        logger.info(f"   Rate Limited: {self.stats['rate_limited_requests']} ({hit_rate:.1f}%)")
        logger.info(f"   Concurrent Rejected: {self.stats['concurrent_rejected']}")
        logger.info(f"   Bypass Used: {self.stats['bypass_used']}")
        logger.info(f"   Active Requests: {len(self.active_requests)}/{self.effective_limit}")
        logger.info(f"   Avg Processing Time: {self.stats['avg_processing_time']:.1f}ms")
        logger.info(f"   Redis Errors: {self.stats['redis_errors']}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get current middleware statistics"""
        hit_rate = (self.stats["rate_limited_requests"] / max(1, self.stats["total_requests"])) * 100
        
        return {
            "middleware_stats": self.stats,
            "rate_limit_hit_rate_percent": hit_rate,
            "active_requests": len(self.active_requests),
            "effective_concurrent_limit": self.effective_limit,
            "redis_available": self.redis_available,
            "user_rate_limit": self.user_rate_limit,
            "global_rate_limit": self.global_rate_limit
        }


class ResponseOptimizationMiddleware(BaseHTTPMiddleware):
    """
    Middleware tối ưu response:
    - Thêm security headers
    - Điều khiển cache header cho API vs static
    """
    
    def __init__(self, app):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        """Add optimization and security headers"""
        response = await call_next(request)
        
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        if request.url.path.startswith("/api/"):
            # API responses - no cache
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        else:
            # Static content - cache for 1 hour
            response.headers["Cache-Control"] = "public, max-age=3600"
        
        response.headers["X-Powered-By"] = "MobiFone-Cloud-Chatbot-v2.0"
        
        return response

# Backward compatibility
ConcurrencyLimitMiddleware = ProductionConcurrencyMiddleware
ResponseCompressionMiddleware = ResponseOptimizationMiddleware