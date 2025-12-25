"""
FastAPI app chạy production cho MobiFone Cloud Chatbot

Mục tiêu:
- Chịu tải 200–300 users đồng thời
- Tối ưu: caching, connection pooling, async, middleware giới hạn concurrency
- Tích hợp health check, readiness/liveness cho Kubernetes
"""
import asyncio
import signal
import sys
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

try:
    from pathlib import Path
    _THIS_DIR = Path(__file__).parent
    if str(_THIS_DIR) not in sys.path:
        sys.path.insert(0, str(_THIS_DIR))
except Exception:
    pass

from config import Config
from logger import get_logger, setup_logging
from cache import cache_manager
from clients import weaviate_client, google_ai_client, cleanup_clients
from middleware import ProductionConcurrencyMiddleware, ResponseOptimizationMiddleware
from api_endpoints import router

# Setup logging
setup_logging()
logger = get_logger("app")

# graceful shutdown 
class GracefulKiller:
    """
    Bắt tín hiệu SIGINT/SIGTERM để shutdown gracefully (khi chạy __main__).
    Khi chạy dưới uvicorn/gunicorn thì thường engine tự quản lý signal.
    """
    def __init__(self):
        self.kill_now = False
        try:
            if __name__ == "__main__":
                signal.signal(signal.SIGINT, self._exit_gracefully)
                signal.signal(signal.SIGTERM, self._exit_gracefully)
        except Exception:
            pass
    
    def _exit_gracefully(self, signum, frame):
        logger.info(f"Received shutdown signal {signum}")
        self.kill_now = True

# lifespan - startup & shutdown logic 
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Quản lý vòng đời app:
    - Startup: init cache, weaviate, google ai, warm-up cache, log stats
    - Shutdown: đợi request còn lại xong, cleanup cache + clients
    """
    startup_start = time.time()
    logger.info("Starting MobiFone Cloud Chatbot API (Production Mode)...")
    
    try:
        # Phase 1: Initialize cache manager
        logger.info("Phase 1: Initializing cache manager...")
        await cache_manager.initialize()
        
        # Phase 2: Initialize external clients with health checks
        logger.info("Phase 2: Initializing external clients...")
        
        # weaviate: tạo client + check readiness
        try:
            await asyncio.wait_for(weaviate_client.get_client(), timeout=10.0)
            weaviate_ready = await asyncio.wait_for(weaviate_client.is_ready(), timeout=5.0)
            if not weaviate_ready:
                logger.warning("Weaviate not ready, but continuing...")
            else:
                logger.info("Weaviate client initialized and ready")
        except asyncio.TimeoutError:
            logger.error("Weaviate initialization timeout")
            raise Exception("Weaviate initialization failed")
        except Exception as e:
            logger.error(f"Weaviate initialization error: {e}")
            raise
        
        # Initialize Google AI with timeout (non-blocking startup)
        try:
            await asyncio.wait_for(google_ai_client.configure(), timeout=5.0)
            logger.info("Google AI client configured")
            
            # Test connectivity without failing startup (background check)
            async def test_google_ai():
                """
                Test Google AI bằng 1 embedding đơn giản.
                Chạy dưới background task để không chặn startup.
                """
                try:
                    test_embedding = await asyncio.wait_for(
                        google_ai_client.create_embedding("test"), 
                        timeout=8.0
                    )
                    if test_embedding:
                        logger.info("Google AI connectivity verified")
                    else:
                        logger.warning("Google AI test embedding returned None")
                except Exception as e:
                    logger.warning(f"Google AI connectivity test failed: {e} (startup continues)")
            
            asyncio.create_task(test_google_ai())
            
        except asyncio.TimeoutError:
            logger.error("Google AI configuration timeout")
            raise Exception("Google AI configuration failed")
        except Exception as e:
            logger.error(f"Google AI configuration error: {e}")
            raise
        
        # Phase 3: Warm up cache for better performance
        logger.info("Phase 3: Warming up cache...")
        try:
            await asyncio.wait_for(cache_manager.warm_up_cache(), timeout=15.0)
            logger.info("Cache warm-up completed")
        except asyncio.TimeoutError:
            logger.warning("Cache warm-up timeout, but continuing...")
        except Exception as e:
            logger.warning(f"Cache warm-up error: {e}, but continuing...")
        
        # Phase 4: Final health check and statistics
        logger.info("Phase 4: Final health check...")
        
        cache_stats = await cache_manager.get_stats()
        startup_time = (time.time() - startup_start) * 1000
        
        logger.info("APPLICATION STARTUP COMPLETED SUCCESSFULLY!")
        logger.info(f"Total startup time: {startup_time:.1f}ms")
        logger.info(f"Cache status: Redis={'connected' if cache_stats.get('redis', {}).get('connected') else 'disconnected'}")
        logger.info(f"Configuration: {Config.MAX_CONCURRENT_REQUESTS} max concurrent, {Config.API_WORKERS} workers")
        logger.info(f"Ready to handle production traffic!")
        
    except Exception as e:
        logger.error(f"APPLICATION STARTUP FAILED: {e}")
        raise
    
    yield 
    
    # SHUTDOWN PHASE
    shutdown_start = time.time()
    logger.info("Shutting down MobiFone Cloud Chatbot API...")
    
    try:
        # Phase 1: Stop accepting new requests (handled by middleware)
        logger.info("Phase 1: Stopping new request acceptance...")
        
        # Phase 2: Complete pending requests (graceful)
        logger.info("Phase 2: Completing pending requests...")
        # Give time for pending requests to complete
        await asyncio.sleep(2.0)
        
        # Phase 3: Cleanup cache manager
        logger.info("Phase 3: Cleaning up cache manager...")
        await cache_manager.cleanup()
        
        # Phase 4: Cleanup external clients and threadpools
        logger.info("Phase 4: Cleaning up clients and threadpools...")
        await cleanup_clients()
        
        shutdown_time = (time.time() - shutdown_start) * 1000
        logger.info(f"Application shutdown completed in {shutdown_time:.1f}ms")
        
    except Exception as e:
        logger.error(f"Application shutdown error: {e}")

# Tạo FastAPI app đã gắn lifespan + middleware
def create_optimized_app() -> FastAPI:
    """
    Khởi tạo và cấu hình FastAPI app cho production.

    - Gắn lifespan cho startup/shutdown
    - Thêm middleware: concurrency, response optimization, CORS, trusted host
    - Thêm global error handlers
    - Thêm performance monitoring middleware
    - Thêm health endpoints
    - Include router chính (/api/v1)
    """
    app = FastAPI(
        title="MobiFone Cloud Chatbot API",
        description="High-performance production chatbot API for MobiFone Cloud services",
        version="2.0.0-optimized",
        docs_url="/docs" if Config.ENVIRONMENT == "development" else None,
        redoc_url="/redoc" if Config.ENVIRONMENT == "development" else None,
        lifespan=lifespan,
        # tối ưu ID route 
        generate_unique_id_function=lambda route: f"{route.tags[0]}-{route.name}" if route.tags else route.name,
    )
        
    # 1. Middleware kiểm soát concurrency & rate limit 
    app.add_middleware(
        ProductionConcurrencyMiddleware,
        base_concurrent=Config.MAX_CONCURRENT_REQUESTS,  # concurrent requests based on Config
        user_rate_limit=120,                             # increased for load testing
        global_rate_limit=6000                           # increased for load testing
    )
    
    # 2. Middleware tối ưu response (nén, header, vv.)
    app.add_middleware(ResponseOptimizationMiddleware)
    
    # 3. CORS – cho phép frontend domain gọi API
    # Development: Allow all origins including ngrok
    cors_origins = ["*"] if Config.ENVIRONMENT == "development" else Config.CORS_ORIGINS
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["*", "X-Processing-Time", "X-Server-Load", "X-Cache-Hit"],
        max_age=300,  # Cache preflight 5 phút
    )
    
    # 4. TrustedHost – bảo vệ Host header spoofing 
    if Config.ENVIRONMENT == "production":
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=Config.ALLOWED_HOSTS
        )
    
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        """
        Handler cho mọi exception (không phải HTTPException).
        Log chi tiết + trả về message tiếng Việt thân thiện.
        """
        logger.error(f"Global exception on {request.url}: {exc}", exc_info=True)
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "message": "Hệ thống đang gặp sự cố kỹ thuật. Vui lòng thử lại sau hoặc liên hệ support.cloud@mobifone.vn",
                "request_id": getattr(request.state, "request_id", "unknown")
            }
        )
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """
        Handler riêng cho HTTPException – map status code sang message tiếng Việt.
        """
        vietnamese_messages = {
            400: "Yêu cầu không hợp lệ. Vui lòng kiểm tra lại thông tin.",
            401: "Không có quyền truy cập. Vui lòng đăng nhập.",
            403: "Không có quyền thực hiện thao tác này.",
            404: "Không tìm thấy tài nguyên được yêu cầu.",
            422: "Dữ liệu đầu vào không hợp lệ.",
            429: "Quá nhiều yêu cầu. Vui lòng thử lại sau.",
            503: "Hệ thống đang quá tải. Vui lòng thử lại sau."
        }
        
        message = vietnamese_messages.get(exc.status_code, exc.detail)
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.detail,
                "message": message,
                "status_code": exc.status_code
            }
        )
    
    @app.exception_handler(asyncio.TimeoutError)
    async def timeout_exception_handler(request: Request, exc: asyncio.TimeoutError):
        """
        Handler cho TimeoutError – trả 504 Gateway Timeout + gợi ý rút gọn câu hỏi.
        """
        logger.error(f"Request timeout on {request.url}: {exc}")
        
        return JSONResponse(
            status_code=504,
            content={
                "error": "Request timeout",
                "message": "Yêu cầu mất quá nhiều thời gian xử lý. Vui lòng thử lại với câu hỏi ngắn gọn hơn.",
                "timeout": True
            }
        )
    
    # performance monitoring middleware     
    @app.middleware("http")
    async def performance_monitoring_middleware(request: Request, call_next):
        """
        Middleware đo thời gian xử lý từng request:
        - Gán X-Processing-Time
        - Sinh X-Request-ID để trace log
        - Log slow requests nếu vượt ngưỡng
        """
        start_time = time.time()
        
        # Add request ID để trace log
        import uuid
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id
        
        try:
            response = await call_next(request)
            
            # Calculate metrics
            process_time = (time.time() - start_time) * 1000
            
            # Add performance headers
            response.headers["X-Processing-Time"] = f"{process_time:.1f}ms"
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Server-Version"] = "2.0.0-optimized"
            
            # Log slow requests
            if Config.ENABLE_SLOW_QUERY_LOGS and process_time > Config.SLOW_QUERY_THRESHOLD * 1000:
                logger.warning(f"Slow request: {request.method} {request.url} took {process_time:.1f}ms")
            
            return response
            
        except Exception as e:
            process_time = (time.time() - start_time) * 1000
            logger.error(f"Request failed: {request.method} {request.url} after {process_time:.1f}ms: {e}")
            raise
    
    # class health check endpoints
    class HealthResponse(BaseModel):
        status: str
        version: str
        uptime_seconds: int
        services: dict
        performance_metrics: dict
    
    app_start_time = time.time()
    
    @app.get("/health", response_model=HealthResponse)
    async def health_check():
        """
        Health check tổng hợp:
        - Kiểm tra cache + redis
        - Kiểm tra weaviate
        - Kiểm tra google_ai
        - Trả về uptime + cache hit rate + concurrent_requests
        """
        try:
            uptime = int(time.time() - app_start_time)
            
            # Check all services
            services = {"cache": "unknown"}
            
            try:
                cache_stats = await asyncio.wait_for(cache_manager.get_stats(), timeout=2.0)
                services["cache"] = "healthy"
                services["redis"] = "healthy" if cache_stats.get("redis", {}).get("connected") else "degraded"
            except asyncio.TimeoutError:
                services["cache"] = "timeout"
            except Exception:
                services["cache"] = "unhealthy"
            
            try:
                await asyncio.wait_for(weaviate_client.is_ready(), timeout=2.0)
                services["weaviate"] = "healthy"
            except asyncio.TimeoutError:
                services["weaviate"] = "timeout"
            except Exception:
                services["weaviate"] = "unhealthy"
            
            try:
                await asyncio.wait_for(google_ai_client.check_health(), timeout=2.0)
                services["google_ai"] = "healthy"
            except asyncio.TimeoutError:
                services["google_ai"] = "timeout"
            except Exception:
                services["google_ai"] = "unhealthy"
            
            # Performance metrics
            performance = {
                "uptime_seconds": uptime,
                "cache_hit_rate": cache_stats.get("performance", {}).get("hit_rate_percent", 0) if 'cache_stats' in locals() else 0,
                "concurrent_requests": getattr(app.state, "concurrent_requests", 0)
            }
            
            # Overall status
            overall_status = "healthy" if all(s in ["healthy", "degraded"] for s in services.values()) else "unhealthy"
            
            return HealthResponse(
                status=overall_status,
                version="2.0.0-optimized",
                uptime_seconds=uptime,
                services=services,
                performance_metrics=performance
            )
        
        except Exception as e:
            logger.error(f"Health check error: {e}")
            raise HTTPException(status_code=500, detail="Health check failed")
    
    @app.get("/health/ready")
    async def readiness_check():
        """
        Readiness probe cho Kubernetes:
        - Nhanh, chủ yếu check cache/redis hoạt động        """
        try:
            # Quick checks for readiness
            await asyncio.wait_for(cache_manager.get_stats(), timeout=1.0)
            return {"status": "ready"}
        except:
            raise HTTPException(status_code=503, detail="Not ready")
    
    @app.get("/health/live")
    async def liveness_check():
        """
        Liveness probe: chỉ cần app đang chạy là OK.
        """
        return {"status": "alive"}
    
    # MAIN API ROUTES 
    
    app.include_router(router, prefix="/api/v1")
    
    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with system info"""
        uptime = int(time.time() - app_start_time)
        return {
            "message": "MobiFone Cloud Chatbot API",
            "version": "2.0.0-optimized",
            "status": "running",
            "uptime_seconds": uptime,
            "environment": Config.ENVIRONMENT,
            "docs": "/docs" if Config.ENVIRONMENT == "development" else "disabled",
            "performance": {
                "max_concurrent": Config.MAX_CONCURRENT_REQUESTS,
                "workers": Config.API_WORKERS,
                "cache_enabled": True
            }
        }
    
    return app

# APPLICATION INSTANCE

app = create_optimized_app()


application = app

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting development server with production optimizations...")
    
    # Development server with production-like settings
    uvicorn.run(
        "app_production_optimized:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=Config.ENVIRONMENT == "development",
        log_level=Config.LOG_LEVEL.lower(),
        access_log=True,
        workers=1,  # Single worker for development
        loop="asyncio",
        # Production-like settings
        timeout_keep_alive=30,
        limit_concurrency=Config.MAX_CONCURRENT_REQUESTS,
        limit_max_requests=10000,
        backlog=2048
    )