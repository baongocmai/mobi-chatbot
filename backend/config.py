"""
Module cấu hình cho toàn bộ hệ thống backend.

Bao gồm:
- Cấu hình API (FastAPI server)
- Cấu hình Google AI (embedding + Gemini)
- Cấu hình Weaviate (vector DB)
- Cấu hình Redis (cache)
- Cấu hình hiệu năng: threadpool, timeout, rate limiting
- Cấu hình bảo mật (CORS, allowed hosts)
- Cấu hình test / production

Tất cả giá trị đều được load từ biến môi trường (.env) để hỗ trợ deployment.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# PATH CONFIGURATION 
PROJECT_ROOT = Path(__file__).parent.parent

# Load environment variables from root .env
dotenv_path = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=dotenv_path)
DATA_PATH = PROJECT_ROOT / "data"

# API CONFIGURATION
class Config:
    """
    Lớp cấu hình trung tâm cho toàn bộ backend.

    Tất cả tham số đều có default value giúp hệ thống chạy ngay lập tức
    nhưng có thể override bằng biến môi trường trong production.
    """
    # môi trường chạy 
    ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
    
    # Debugging & Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()  # INFO for production, DEBUG for development
    
    # google ai - gemini 
    GENAI_API_KEY = os.getenv("GENAI_API_KEY")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")  # Free tier working model
    CHAT_MODEL = os.getenv("CHAT_MODEL", "models/gemini-2.5-flash")
    
    # weaviate 
    WEAVIATE_URL = os.getenv("WEAVIATE_HOST", "http://localhost:8080")
    WEAVIATE_HOST = WEAVIATE_URL.replace("http://", "").replace("https://", "").split(":")[0]
    WEAVIATE_HTTP_PORT = int(os.getenv("WEAVIATE_HTTP_PORT", "8080"))
    WEAVIATE_GRPC_PORT = int(os.getenv("WEAVIATE_GRPC_PORT", "50051"))
    WEAVIATE_COLLECTION = os.getenv("WEAVIATE_COLLECTION", "DocumentChunk")
    WEAVIATE_TIMEOUT = float(os.getenv("WEAVIATE_TIMEOUT", "3.0"))  # 3 second timeout for queries
    
    # api server 
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    API_WORKERS = int(os.getenv("API_WORKERS", "4"))  
    
    # cấu hình hiệu năng - tối ưu cho load testing
    MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "500"))  
    MAX_REQUESTS_PER_USER = int(os.getenv("MAX_REQUESTS_PER_USER", "20")) 
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "60"))  
    
    # Threadpool 
    CPU_THREADS = int(os.getenv("CPU_THREADS", "4"))   
    IO_THREADS = int(os.getenv("IO_THREADS", "8"))    
    
    # Aliases để tương thích với module khác 
    CPU_EXECUTOR_WORKERS = CPU_THREADS
    IO_EXECUTOR_WORKERS = IO_THREADS
    
    # CORS Configuration - Environment specific
    if ENVIRONMENT == "development":
        CORS_ORIGINS = [
            "http://localhost:5173",
            "http://localhost:3000", 
            "http://localhost:80",
            "http://localhost",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:80",
            "http://127.0.0.1",
            # Thêm Ngrok và external URLs
            "https://*.ngrok-free.app",
            "https://9a4ce47a3dfb.ngrok-free.app",
        ]
        # Thêm FRONTEND_URL từ .env nếu có
        if os.getenv("FRONTEND_URL"):
            CORS_ORIGINS.append(os.getenv("FRONTEND_URL"))
        if os.getenv("ADDITIONAL_ORIGINS"):
            CORS_ORIGINS.extend(os.getenv("ADDITIONAL_ORIGINS", "").split(","))
    else:
        # Production: chỉ cho phép domain được cấu hình
        CORS_ORIGINS = [
            os.getenv("FRONTEND_URL", "").strip(),
            os.getenv("ADDITIONAL_ORIGINS", "").strip()
        ]
        CORS_ORIGINS = [origin for origin in CORS_ORIGINS if origin]  # Remove empty
    
    # Security Configuration
    if ENVIRONMENT == "development":
        ALLOWED_HOSTS = ["*"]  
    else:
        # Production - specific hosts only
        ALLOWED_HOSTS = [
            os.getenv("API_HOST", "localhost"),
            os.getenv("PRODUCTION_DOMAIN", "").strip(),
            "api.mobifone.vn"  # Example production domain
        ]
        ALLOWED_HOSTS = [host for host in ALLOWED_HOSTS if host]
    
    # Cache 
    FAQ_CACHE_SIZE = int(os.getenv("FAQ_CACHE_SIZE", "2000"))     
    EMBEDDING_CACHE_SIZE = int(os.getenv("EMBEDDING_CACHE_SIZE", "5000")) 
    SEARCH_CACHE_SIZE = int(os.getenv("SEARCH_CACHE_SIZE", "1000")) 
    
    # Cache TTL (seconds)
    FAQ_CACHE_TTL = int(os.getenv("FAQ_CACHE_TTL", "7200"))        
    EMBEDDING_CACHE_TTL = int(os.getenv("EMBEDDING_CACHE_TTL", "86400"))  
    SEARCH_CACHE_TTL = int(os.getenv("SEARCH_CACHE_TTL", "3600")) 
    RESPONSE_CACHE_TTL = int(os.getenv("RESPONSE_CACHE_TTL", "7200")) 
    
    # Redis 
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
    REDIS_MAX_CONNECTIONS = int(os.getenv("REDIS_MAX_CONNECTIONS", "100"))  
    REDIS_TIMEOUT = float(os.getenv("REDIS_TIMEOUT", "3.0"))  
    REDIS_RETRY_ON_TIMEOUT = os.getenv("REDIS_RETRY_ON_TIMEOUT", "true").lower() == "true"
    REDIS_SOCKET_KEEPALIVE = os.getenv("REDIS_SOCKET_KEEPALIVE", "true").lower() == "true"
    REDIS_HEALTH_CHECK_INTERVAL = int(os.getenv("REDIS_HEALTH_CHECK_INTERVAL", "30"))
    
    # ===== SEARCH CONFIGURATION - CẤU HÌNH TÌM KIẾM =====
    DEFAULT_TOP_K = int(os.getenv("DEFAULT_TOP_K", "40"))  # Số lượng chunks tìm kiếm ban đầu 
    MAX_SEARCH_LIMIT = int(os.getenv("MAX_SEARCH_LIMIT", "50"))  # Giới hạn tối đa kết quả search (hard limit)
    FALLBACK_TOP_K = int(os.getenv("FALLBACK_TOP_K", "10"))  # Số chunks dự phòng khi search chính thất bại
    SEMANTIC_TOP_K = int(os.getenv("SEMANTIC_TOP_K", "9"))  # Số chunks từ semantic search (60% of 15)
    KEYWORD_TOP_K = int(os.getenv("KEYWORD_TOP_K", "6"))  # Số chunks từ keyword search (40% of 15)
    KEYWORD_SEARCH_FIELDS = os.getenv("KEYWORD_SEARCH_FIELDS", "title,sub_title,text").split(",")  # BM25 search fields - search in headings (title/sub_title) and content (text)
    MAX_CONTEXT_RESULTS = int(os.getenv("MAX_CONTEXT_RESULTS", "15"))  # Target 15 chunks (có thể expand thêm neighbors)
    MAX_CONTEXT_TEXT_LENGTH = int(os.getenv("MAX_CONTEXT_TEXT_LENGTH", "5000"))  # Độ dài tối đa mỗi chunk (chars) - Increased for better context
    HYBRID_SEARCH_ALPHA = float(os.getenv("HYBRID_SEARCH_ALPHA", "0.6"))  # Tỷ trọng vector search (60%) vs keyword search (40%)
    KEYWORD_EXACT_MATCH = os.getenv("KEYWORD_EXACT_MATCH", "true").lower() == "true"  # Keyword search phải match đúng toàn bộ
    FAQ_SIMILARITY_THRESHOLD = float(os.getenv("FAQ_SIMILARITY_THRESHOLD", "85"))  # Ngưỡng độ tương đồng để match FAQ (0-100)
    MAX_CONTEXT_LENGTH = int(os.getenv("MAX_CONTEXT_LENGTH", "1500"))  # Độ dài context tổng thể cho FAQ
    
    # ===== NEIGHBOR EXPANSION - MỞ RỘNG HÀNG XÓM =====
    EXPAND_NEIGHBORS = int(os.getenv("EXPAND_NEIGHBORS", "3"))  # Số lượng neighbor chunks tối đa lấy từ mỗi seed
    EXPAND_SEEDS = int(os.getenv("EXPAND_SEEDS", "2"))  # Số lượng seeds để expand neighbors
    FILL_TO_TARGET = os.getenv("FILL_TO_TARGET", "true").lower() == "true"  # Tự động fill đủ MAX_CONTEXT_RESULTS
    
    # ===== CONTEXT INJECTION - CẤU HÌNH CONTEXT ĐƯA VÀO PROMPT =====
    MAX_CONTEXT_CHUNKS = int(os.getenv("MAX_CONTEXT_CHUNKS", "10"))  # Số chunks inject vào prompt 
    
    # ===== CONVERSATION HISTORY - CẤU HÌNH LỊCH SỬ HỘI THOẠI =====
    MAX_HISTORY_TURNS = int(os.getenv("MAX_HISTORY_TURNS", "3"))  # Số lượt hội thoại lưu lại (3 turns = tối ưu tiết kiệm tokens)
    MAX_USER_MSG_LENGTH = int(os.getenv("MAX_USER_MSG_LENGTH", "400"))  # Độ dài tối đa câu hỏi user trong history (chars)
    MAX_BOT_MSG_LENGTH = int(os.getenv("MAX_BOT_MSG_LENGTH", "800"))  # Độ dài tối đa câu trả lời bot trong history (chars)
    
    # ===== LLM GENERATION CONFIG - CẤU HÌNH SINH CÂU TRẢ LỜI =====
    # Tối ưu cho Gemini 1.5 Flash (gói rẻ nhất): $0.075/1M input tokens, $0.30/1M output tokens
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.5"))  # Độ ngẫu nhiên (0=chính xác, 1=sáng tạo) - 0.5 cân bằng giữa chính xác và tự nhiên
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "3072"))  # Số tokens tối đa output (3072 ≈ 800-1200 chữ tiếng Việt)
    LLM_TOP_P = float(os.getenv("LLM_TOP_P", "0.85"))  # Nucleus sampling - xác suất tích lũy để chọn token (0.85 = đa dạng vừa phải)
    LLM_TOP_K = int(os.getenv("LLM_TOP_K", "40"))  # Số lượng tokens được xem xét (40 = đủ đa dạng nhưng không quá ngẫu nhiên)
    LLM_CANDIDATE_COUNT = int(os.getenv("LLM_CANDIDATE_COUNT", "1"))  # Số lượng câu trả lời ứng viên sinh ra (1 = tiết kiệm cost tối đa)  
    
    # Retry Configuration 
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "2"))  # Reduced for faster response
    RETRY_DELAY = float(os.getenv("RETRY_DELAY", "0.5"))  # Faster retry
    EMBEDDING_TIMEOUT = float(os.getenv("EMBEDDING_TIMEOUT", "15.0"))  # Embedding timeout
    SEARCH_TIMEOUT = float(os.getenv("SEARCH_TIMEOUT", "10.0"))        # Search timeout
    GENERATION_TIMEOUT = float(os.getenv("GENERATION_TIMEOUT", "90.0"))  # Answer generation timeout - 1m30s for complex queries
    GROQ_TIMEOUT = float(os.getenv("GROQ_TIMEOUT", "12.0"))  # Groq API timeout (tăng từ 8s)
    
    # Performance Monitoring
    ENABLE_METRICS = os.getenv("ENABLE_METRICS", "true").lower() == "true"
    METRICS_UPDATE_INTERVAL = int(os.getenv("METRICS_UPDATE_INTERVAL", "60"))  # seconds
    
    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    ENABLE_SQL_LOGS = os.getenv("ENABLE_SQL_LOGS", "false").lower() == "true"
    ENABLE_SLOW_QUERY_LOGS = os.getenv("ENABLE_SLOW_QUERY_LOGS", "true").lower() == "true"
    SLOW_QUERY_THRESHOLD = float(os.getenv("SLOW_QUERY_THRESHOLD", "2.0"))  # Log queries > 2s
    
    # Production Health Check
    HEALTH_CHECK_TIMEOUT = float(os.getenv("HEALTH_CHECK_TIMEOUT", "5.0"))
    
    # Rate Limiting (per user per minute) - Testing optimized
    RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "200"))  # Increased for testing
    RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # seconds

if not Config.GENAI_API_KEY:
    raise ValueError("GENAI_API_KEY environment variable is required")

if Config.MAX_CONCURRENT_REQUESTS < Config.API_WORKERS:
    raise ValueError(f"MAX_CONCURRENT_REQUESTS ({Config.MAX_CONCURRENT_REQUESTS}) should be >= API_WORKERS ({Config.API_WORKERS})")