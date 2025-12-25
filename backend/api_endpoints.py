# api_endpoints.py
"""
API Endpoints cho Chatbot sử dụng FastAPI
Bao gồm:
- Health check
- Chat query
- Quản lý cache
"""
import asyncio
import time
import hashlib
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from rag_service_optimized import RAGService
from cache import cache_manager
from logger import get_logger

logger = get_logger("api")

# request / response models 

class ChatRequest(BaseModel):
    """Model request gửi đến API chat"""
    question: str = Field(..., min_length=1, max_length=1000, description="User question")
    history: Optional[List[Dict[str, str]]] = Field(default=None, description="Conversation history")
    user_id: Optional[str] = Field(default=None, description="User ID for personalization")
    session_id: Optional[str] = Field(default=None, description="Session ID for context")

class ChatResponse(BaseModel):
    """Model response trả về cho client"""
    answer: str = Field(..., description="Generated answer")
    source: str = Field(..., description="Answer source (faq, rag, fallback)")
    context_count: Optional[int] = Field(default=None, description="Number of context documents used")
    processing_time_ms: Optional[float] = Field(default=None, description="Processing time in milliseconds")
    cached: Optional[bool] = Field(default=False, description="Whether response was cached")

class HealthResponse(BaseModel):
    """Health check"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    services: Dict[str, str] = Field(..., description="Service statuses")

# dependency - khởi tạo RAG service mỗi request

async def get_rag_service() -> RAGService:
    """FastAPI dependency inject — luôn trả về instance mới của RAGService"""
    return RAGService()

# router chính 
router = APIRouter()


# health check endpoint
@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Service health status (gồm API + weaviate + google ai client)
    """
    try:
        from clients import weaviate_client, google_ai_client
        
        # Check services
        services = {"cache": "healthy"}
        
        try:
            await weaviate_client.check_health()
            services["weaviate"] = "healthy"
        except Exception as e:
            logger.error(f"Weaviate health check failed: {e}")
            services["weaviate"] = "unhealthy"
        
        try:
            await google_ai_client.check_health()
            services["google_ai"] = "healthy"
        except Exception as e:
            logger.error(f"Google AI health check failed: {e}")
            services["google_ai"] = "unhealthy"
        
        # Overall status
        overall_status = "healthy" if all(s == "healthy" for s in services.values()) else "degraded"
        
        return HealthResponse(
            status=overall_status,
            version="1.0.0",
            services=services
        )
    
    except Exception as e:
        logger.error(f"Health check error: {e}")
        raise HTTPException(status_code=500, detail="Health check failed")

# chat endpoints
@router.post("/query/stream")
async def chat_query_stream(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Chat streaming theo định dạng Server-Sent Events (SSE)
    Client sẽ nhận từng chunk dữ liệu như "token streaming"    
    """
    from streaming_response import StreamingChatResponse
    
    return StreamingResponse(
        StreamingChatResponse.stream_chat_response(
            rag_service,
            request.question,
            request.history,
            {"user_id": request.user_id, "session_id": request.session_id}
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # tắt buffering của Nginx
        }
    )

# chat query - không streaming
@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Endpoint chính để xử lý câu hỏi.
    - Validate input
    - Tạo history hash để cache
    - Check cache trước
    - Gọi RAG
    - Lưu kết quả vào cache
    """
    start_time = time.time()
    
    try:
        # Input validation and sanitization
        question = request.question.strip()
        if not question:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Generate user context for personalization
        user_id = request.user_id or "anonymous"
        session_id = request.session_id or f"session_{int(time.time())}"
        
        # tạo history hash - 4 turn gần nhất
        history_str = ""
        if request.history:
            recent_history = request.history[-4:]
            history_str = "|".join([f"{h.get('user', '')}:{h.get('bot', '')}" for h in recent_history])
        
        history_hash = hashlib.md5(history_str.encode()).hexdigest()[:8] if history_str else "no_history"
        
        # check cache 
        try:
            cached_response = await asyncio.wait_for(
                cache_manager.get_chat_response(question, history_hash, user_id),
                timeout=1.0  # 1 second timeout for cache lookup
            )
        except asyncio.TimeoutError:
            logger.warning(f"Cache lookup timeout for user {user_id}")
            cached_response = None
        except Exception as e:
            logger.error(f"Cache lookup error for user {user_id}: {e}")
            cached_response = None
        
        if cached_response:
            logger.info(f"Returning cached response for user {user_id}")
            processing_time = (time.time() - start_time) * 1000
            cached_response["processing_time_ms"] = processing_time
            cached_response["cached"] = True
            return ChatResponse(**cached_response)
        
        # xử lý query - gọi RAG
        result = await rag_service.process_query_optimized(
            question=question,
            history=request.history,
            user_context={
                "user_id": user_id, 
                "session_id": session_id,
                "start_time": start_time
            }
        )
        
        processing_time = (time.time() - start_time) * 1000
        
        response_data = {
            "answer": result["answer"],
            "source": result["source"],
            "context_count": result.get("context_count", 0),
            "processing_time_ms": processing_time,
            "cached": False
        }
        
        # lưu cache async - không chặn request 
        cache_data = {k: v for k, v in response_data.items() if k != "processing_time_ms"}
        
        asyncio.create_task(
            cache_manager.set_chat_response(
                question, history_hash, cache_data, user_id
            )
        )
        
        logger.info(f"Query processed for user {user_id} in {processing_time:.1f}ms")
        return ChatResponse(**response_data)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat query error for user {user_id}: {e}")
        processing_time = (time.time() - start_time) * 1000
        
        # Return fallback response
        return ChatResponse(
            answer=(
                "Xin lỗi, hiện tôi gặp sự cố kỹ thuật. "
                "Anh/chị vui lòng thử lại sau hoặc liên hệ "
                "support.cloud@mobifone.vn để được hỗ trợ."
            ),
            source="error",
            processing_time_ms=processing_time,
            cached=False
        )

# cache statistics / admin 
@router.get("/cache_stats")
async def cache_stats():
    """
    Trả về các thống kê cache (hit/miss, memory, redis)
    """
    try:
        stats = await asyncio.wait_for(cache_manager.get_stats(), timeout=2.0)
        
        system_stats = {}
        try:
            from clients import get_system_stats
            system_stats = await asyncio.wait_for(get_system_stats(), timeout=1.0)
        except Exception as sys_err:
            logger.warning(f"Failed to get system stats: {sys_err}")
            system_stats = {"error": "unavailable"}
        
        # Tính toán các chỉ số tổng hợp
        cache_performance = stats.get("performance", {})
        redis_stats = stats.get("redis", {})
        
        return {
            "cache_stats": {
                "hit_rate": cache_performance.get("hit_rate_percent", 0),
                "total_requests": cache_performance.get("total_requests", 0),
                "cache_hits": cache_performance.get("cache_hits", 0),
                "cache_misses": cache_performance.get("cache_misses", 0),
                "cache_errors": cache_performance.get("cache_errors", 0),
                "redis_connected": redis_stats.get("connected", False),
                "redis_memory": redis_stats.get("used_memory", "0"),
                "redis_keys": redis_stats.get("total_keys", 0)
            },
            "system_performance": system_stats,
            "status": "healthy" if cache_performance.get("hit_rate_percent", 0) > 50 else "degraded"
        }
    except Exception as e:
        logger.error(f"Cache stats error: {e}", exc_info=True)
        return {
            "cache_stats": {"error": str(e), "hit_rate": 0},
            "status": "error"
        }

@router.get("/cache/stats")
async def cache_stats_detailed():
    """
    Trả về đầy đủ thống kê cache chi tiết
    """
    try:
        stats = await cache_manager.get_stats()
        return {"cache_stats": stats, "timestamp": time.time()}
    except Exception as e:
        logger.error(f"Detailed cache stats error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cache stats")

@router.post("/cache/clear")
async def clear_cache():
    """
    Xóa toàn bộ cache hiện tại
    """
    try:
        await cache_manager.clear()
        logger.info("Cache cleared by admin request")
        return {"message": "Cache cleared successfully"}
    except Exception as e:
        logger.error(f"Cache clear error: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear cache")

@router.post("/cache/warm-up")
async def warm_up_cache():
    """
    Khởi động lại cache (preload FAQ và phổ biến)
    """
    try:
        await cache_manager.warm_up_cache()
        logger.info("Cache warm-up completed")
        return {"message": "Cache warm-up completed successfully"}
    except Exception as e:
        logger.error(f"Cache warm-up error: {e}")
        raise HTTPException(status_code=500, detail="Failed to warm up cache")

@router.get("/metrics")
async def get_metrics():
    """
    Trả về các chỉ số vận hành chính của hệ thống
    """
    try:
        # Get cache stats
        cache_stats = await cache_manager.get_stats()
        
        # Get service health
        from clients import weaviate_client, google_ai_client
        
        services_health = {}
        try:
            await weaviate_client.check_health()
            services_health["weaviate"] = "healthy"
        except:
            services_health["weaviate"] = "unhealthy"
        
        try:
            await google_ai_client.check_health()
            services_health["google_ai"] = "healthy"
        except:
            services_health["google_ai"] = "unhealthy"
        
        return {
            "cache_performance": cache_stats.get("performance", {}),
            "services_health": services_health,
            "redis_connected": cache_stats.get("redis", {}).get("connected", False)
        }
    except Exception as e:
        logger.error(f"Metrics error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get metrics")

# version và root 
@router.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MobiFone Cloud Chatbot API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@router.get("/version")
async def version():
    """Version endpoint"""
    return {"version": "1.0.0", "service": "chatbot-api"}