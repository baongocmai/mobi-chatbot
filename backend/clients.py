"""
Module này cung cấp 2 client:
- WeaviateClient: dùng để tìm kiếm hybrid search trong vector DB
- GoogleAIClient: tạo embedding + sinh câu trả lời AI
với:
 - ThreadPoolExecutor (CPU + I/O)
 - Timeout decorator
 - Retry logic
 - Cache nâng cao
 - Lazy initialization (khởi tạo khi cần)
"""
import asyncio
import concurrent.futures
import functools
import time
from typing import List, Optional, Any, Dict
import google.generativeai as genai
import weaviate
from weaviate.classes.query import Filter, MetadataQuery
from openai import OpenAI
import os

from config import Config
from logger import get_logger
from cache import cache_manager
from utils_keywords import extract_keywords, format_keywords_for_search

logger = get_logger("clients")

# CPU_EXECUTOR chuyên xử lý tác vụ CPU-bound (embedding, sinh text)
CPU_EXECUTOR = concurrent.futures.ThreadPoolExecutor(
    max_workers=min(4, (Config.API_WORKERS or 4)),  # 1 per worker (CPU-bound)
    thread_name_prefix="cpu-pool"
)

# IO_EXECUTOR chuyên xử lý tác vụ IO-bound (kết nối weaviate, HTTP...)
IO_EXECUTOR = concurrent.futures.ThreadPoolExecutor(
    max_workers=min(8, (Config.API_WORKERS or 4) * 2),  # 2 per worker (I/O-bound)
    thread_name_prefix="io-pool"
)

def async_timeout(timeout_seconds: int):
    """
    Decorator thêm timeout cho hàm async.

    Args:
        timeout_seconds (int): số giây tối đa cho một tác vụ async.

    Returns:
        Hàm wrapper tự động raise TimeoutError nếu vượt thời gian.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(
                    func(*args, **kwargs), 
                    timeout=timeout_seconds
                )
            except asyncio.TimeoutError:
                logger.error(f"Operation {func.__name__} timed out after {timeout_seconds}s")
                raise
        return wrapper
    return decorator

def run_in_threadpool(executor=None):
    """
    Decorator để chạy hàm đồng bộ (sync) trong threadpool
    nhằm tránh block event loop.

    Args:
        executor (ThreadPoolExecutor | None): threadpool muốn sử dụng.
            Nếu không truyền → dùng IO_EXECUTOR.

    Returns:
        Hàm async wrapper chạy func bên trong executor.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            loop = asyncio.get_event_loop()
            _executor = executor or IO_EXECUTOR
            return await loop.run_in_executor(
                _executor, 
                functools.partial(func, *args, **kwargs)
            )
        return wrapper
    return decorator

class WeaviateClient:
    """
    Client cho Weaviate, hỗ trợ:
    - chỉ kết nối khi cần
    - Chạy API sync trong threadpool để tránh block event loop
    - Hybrid search có timeout
    - Thống kê lỗi / timeout
    - Caching kết quả search theo user_id + filter

    Dùng Singleton Pattern → toàn bộ server dùng chung một kết nối.
    """    
    _instance = None
    _client = None
    _lock = asyncio.Lock()
    _connection_stats = {"queries": 0, "errors": 0, "timeouts": 0}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def get_client(self):
        """
        Lấy client Weaviate. Nếu chưa tồn tại → tạo mới trong thread-safe mode.

        Returns:
            weaviate.Client | None
        """
        if self._client is None:
            async with self._lock:
                if self._client is None:
                    await self._create_optimized_client()
        return self._client
    
    async def _create_optimized_client(self):
        """
        Tạo client Weaviate bằng cách chạy việc khởi tạo sync trong IO threadpool.

        Lý do:
        - connect_to_custom() là hàm blocking
        - chạy trực tiếp sẽ chặn event loop của server FastAPI
        """
        try:
            client = await asyncio.get_event_loop().run_in_executor(
                IO_EXECUTOR,
                self._create_sync_client
            )
            
            self._client = client
            logger.info(f"Weaviate client connected: {Config.WEAVIATE_HOST}:{Config.WEAVIATE_HTTP_PORT}")
            
        except Exception as e:
            logger.error(f"Weaviate connection failed: {e}")
            self._client = None
            raise
    
    def _create_sync_client(self):
        """
        Hàm sync để kết nối Weaviate.
        Được chạy bên trong threadpool I/O.

        Returns:
            weaviate.Client
        """
        return weaviate.connect_to_custom(
            http_host=Config.WEAVIATE_HOST,
            http_port=Config.WEAVIATE_HTTP_PORT,
            http_secure=False,
            grpc_host=Config.WEAVIATE_HOST,
            grpc_port=Config.WEAVIATE_GRPC_PORT,
            grpc_secure=False
        )
    
    @async_timeout(5)
    async def is_ready(self) -> bool:
        """
        Kiểm tra trạng thái Weaviate (sẵn sàng hay không).

        Timeout 5 giây nhờ decorator @async_timeout.

        Returns:
            bool: True nếu OK, False nếu lỗi hoặc timeout.
        """
        try:
            client = await self.get_client()
            if not client:
                return False
            
            is_ready = await asyncio.get_event_loop().run_in_executor(
                IO_EXECUTOR,
                lambda: client.is_ready()
            )
            
            logger.debug(f"Weaviate ready check: {is_ready}")
            return is_ready
            
        except asyncio.TimeoutError:
            logger.error("Weaviate health check timeout")
            self._connection_stats["timeouts"] += 1
            return False
        except Exception as e:
            logger.error(f"Weaviate health check error: {e}")
            self._connection_stats["errors"] += 1
            return False
    
    async def check_health(self) -> bool:
        """Health check method for API compatibility"""
        return await self.is_ready()
    
    @async_timeout(3)
    async def semantic_search(
        self,
        vector: List[float],
        top_k: int = None,
        filters: Optional[Filter] = None,
        user_id: str = None
    ) -> List[Any]:
        """
        Semantic search thuần túy (chỉ dùng vector similarity).
        
        Args:
            vector: Embedding vector
            top_k: Số kết quả trả về
            filters: Bộ lọc metadata (optional)
            user_id: User ID cho cache
            
        Returns:
            List của Weaviate objects với vector similarity scores
        """
        start_time = time.time()
        top_k = top_k or Config.SEMANTIC_TOP_K
        
        # Cache key
        cache_key = f"sem:{hash(tuple(vector[:10]))}:{top_k}"
        
        try:
            client = await self.get_client()
            if not client:
                logger.error("Weaviate client not available for semantic search")
                return []
            
            collection = client.collections.get(Config.WEAVIATE_COLLECTION)
            
            def _execute_semantic():
                return collection.query.near_vector(
                    near_vector=vector,
                    limit=min(top_k, Config.MAX_SEARCH_LIMIT),
                    filters=filters,
                    return_metadata=MetadataQuery(distance=True),
                    return_properties=[
                        "fileName", "chunkIndex", "text", "serviceType",
                        "term", "storageType", "contentType"
                    ]
                )
            
            result = await asyncio.get_event_loop().run_in_executor(
                IO_EXECUTOR,
                _execute_semantic
            )
            
            objects = result.objects if hasattr(result, 'objects') else []
            search_time = (time.time() - start_time) * 1000
            
            self._connection_stats["queries"] += 1
            return objects
            
        except asyncio.TimeoutError:
            self._connection_stats["timeouts"] += 1
            logger.error(f"Semantic search TIMEOUT after 3s")
            return []
        except Exception as e:
            self._connection_stats["errors"] += 1
            logger.error(f"Semantic search ERROR: {e}")
            return []
    
    @async_timeout(3)
    async def keyword_search(
        self,
        query: str,
        top_k: int = None,
        exact_match: bool = None,
        user_id: str = None
    ) -> List[Any]:
        """
        Keyword search (BM25) với stopwords filtering và exact match.
        
        Flow:
        1. Extract keywords từ query (filter stopwords)
        2. BM25 search với keywords đã filter
        3. Exact match post-filtering nếu bật
        
        Args:
            query: Text query (raw)
            top_k: Số kết quả trả về
            exact_match: Bắt buộc match tất cả keywords (default từ Config)
            user_id: User ID cho cache
            
        Returns:
            List của Weaviate objects với BM25 scores
        """
        start_time = time.time()
        top_k = top_k or Config.KEYWORD_TOP_K
        exact_match = exact_match if exact_match is not None else Config.KEYWORD_EXACT_MATCH
        
        # Extract keywords và filter stopwords
        keywords = extract_keywords(query)
        
        if not keywords:
            return []
        
        # Format thành query string cho BM25
        search_query = format_keywords_for_search(keywords)
        
        try:
            client = await self.get_client()
            if not client:
                logger.error("Weaviate client not available for keyword search")
                return []
            
            collection = client.collections.get(Config.WEAVIATE_COLLECTION)
            
            def _execute_keyword():
                result = collection.query.bm25(
                    query=search_query,  # Sử dụng keywords đã filter
                    limit=min(top_k, Config.MAX_SEARCH_LIMIT),
                    return_metadata=MetadataQuery(score=True),
                    return_properties=[
                        "fileName", "chunkIndex", "text", "serviceType",
                        "term", "storageType", "contentType",
                        # NEW: Title/subtitle fields for keyword search optimization
                        "title", "sub_title", "title_exact", "sub_title_exact"
                    ],
                    query_properties=Config.KEYWORD_SEARCH_FIELDS  # Match trong text + title/subtitle (configurable)
                )
                
                objects = result.objects if hasattr(result, 'objects') else []
                
                # Exact match filtering nếu bật
                if exact_match and keywords:
                    filtered = []
                    for obj in objects:
                        text = obj.properties.get('text', '').lower()
                        # Kiểm tra tất cả keywords có xuất hiện trong text không
                        if all(kw in text for kw in keywords):
                            filtered.append(obj)
                    return filtered
                
                return objects
            
            objects = await asyncio.get_event_loop().run_in_executor(
                IO_EXECUTOR,
                _execute_keyword
            )
            
            search_time = (time.time() - start_time) * 1000
            
            self._connection_stats["queries"] += 1
            return objects
            
        except asyncio.TimeoutError:
            self._connection_stats["timeouts"] += 1
            logger.error(f"Keyword search TIMEOUT after 3s: {query[:50]}...")
            return []
        except Exception as e:
            self._connection_stats["errors"] += 1
            logger.error(f"Keyword search ERROR: {e}")
            return []
    
    @async_timeout(3)
    async def get_section_chunks(
        self,
        file_name: str,
        title: str,
        sub_title: str = "",
        limit: int = 10,
        user_id: str = None
    ) -> List[Any]:
        """
        Get all chunks in the same section (by title/sub_title exact match).
        Useful for retrieving full section context after finding top result.
        
        Args:
            file_name: File name to filter
            title: Title (heading) to match exactly
            sub_title: Sub-title (sub-heading) to match exactly (optional)
            limit: Max chunks to return
            user_id: User ID for cache
            
        Returns:
            List of chunks in the same section
        """
        start_time = time.time()
        
        try:
            client = await self.get_client()
            if not client:
                logger.error("Weaviate client not available for section chunks")
                return []
            
            collection = client.collections.get(Config.WEAVIATE_COLLECTION)
            
            def _execute_section_query():
                # Build filter conditions
                filter_conditions = [
                    Filter.by_property("fileName").equal(file_name),
                    Filter.by_property("title_exact").equal(title)
                ]
                
                # Add sub_title filter if provided
                if sub_title:
                    filter_conditions.append(
                        Filter.by_property("sub_title_exact").equal(sub_title)
                    )
                
                filters = Filter.all_of(filter_conditions)
                
                # Query with filter only (no search text needed)
                result = collection.query.fetch_objects(
                    filters=filters,
                    limit=limit,
                    return_properties=[
                        "fileName", "chunkIndex", "text", 
                        "title", "sub_title", "title_exact", "sub_title_exact"
                    ]
                )
                
                return result.objects if hasattr(result, 'objects') else []
            
            objects = await asyncio.get_event_loop().run_in_executor(
                IO_EXECUTOR,
                _execute_section_query
            )
            
            search_time = (time.time() - start_time) * 1000
            

            self._connection_stats["queries"] += 1
            return objects
            
        except asyncio.TimeoutError:
            self._connection_stats["timeouts"] += 1
            logger.error(f"Section query TIMEOUT after 3s")
            return []
        except Exception as e:
            self._connection_stats["errors"] += 1
            logger.error(f"Section query ERROR: {e}")
            return []
    
    @async_timeout(3)
    async def search_hybrid(
        self, 
        query: str, 
        vector: List[float], 
        filters: Optional[Filter] = None,
        top_k: int = None,
        user_id: str = None
    ) -> List[Any]:
        """
        Thực hiện hybrid search.

        Cơ chế:
        - Dùng cache để giảm tải cho Weaviate
        - Chạy quá trình search blocking trong IO threadpool
        - Có timeout 3 giây
        - Thống kê lỗi/timeouts
        - Trả về tối đa top_k (default trong config)

        Args:
            query (str): câu truy vấn text
            vector (List[float]): embedding vector
            filters (Filter | None): bộ lọc metadata
            top_k (int | None): số kết quả trả về
            user_id (str | None): thêm vào key cache để phân vùng cache

        Returns:
            List[Any]: danh sách object Weaviate
        """
        start_time = time.time()
        top_k = top_k or Config.DEFAULT_TOP_K
        
        filter_str = str(filters) if filters else ""
        cache_key_data = f"{query}:{filter_str}:{top_k}"
        
        cached_results = await cache_manager.get_search_results(
            query, filter_str, user_id
        )
        
        if cached_results is not None:
            logger.debug(f"Cache HIT: search results for user {user_id}: {query[:50]}...")
            return cached_results
        
        try:
            client = await self.get_client()
            if not client:
                logger.error("Weaviate client not available")
                return []
            
            collection = client.collections.get(Config.WEAVIATE_COLLECTION)
            
            results = await asyncio.get_event_loop().run_in_executor(
                IO_EXECUTOR,
                self._execute_hybrid_search,
                collection, query, vector, filters, top_k
            )
            
            search_time = (time.time() - start_time) * 1000
            logger.info(f"🔍 Weaviate search completed: {len(results)} results in {search_time:.1f}ms")
            
            if results:
                await cache_manager.set_search_results(
                    query, filter_str, results, user_id
                )
            
            self._connection_stats["queries"] += 1
            return results
            
        except asyncio.TimeoutError:
            self._connection_stats["timeouts"] += 1
            logger.error(f"Weaviate search TIMEOUT after 3s: {query[:50]}...")
            return []
        except Exception as e:
            self._connection_stats["errors"] += 1
            logger.error(f"Weaviate search ERROR: {e}")
            return []
    
    def _execute_hybrid_search(
        self, 
        collection, 
        query: str, 
        vector: List[float], 
        filters: Optional[Filter], 
        top_k: int
    ) -> List[Any]:
        """
        Chạy hybrid search trong môi trường sync.
        Hàm này được chạy trong IO threadpool.

        Returns:
            List[Any]: danh sách object trong collection
        """
        try:
            result = collection.query.hybrid(
                query=query,
                vector=vector,
                limit=min(top_k, Config.MAX_SEARCH_LIMIT),
                alpha=Config.HYBRID_SEARCH_ALPHA,
                filters=filters,
                return_properties=[
                    "fileName", "chunkIndex", "text", "serviceType", 
                    "term", "storageType", "contentType"
                ]
            )
            
            return result.objects if hasattr(result, 'objects') else []
            
        except Exception as e:
            logger.error(f"Hybrid search execution error: {e}")
            return []
    
    async def get_connection_stats(self) -> Dict[str, Any]:
        """
        Trả về thống kê kết nối Weaviate:
        - tổng số query
        - số lỗi
        - số timeout
        - tỉ lệ lỗi
        """
        return {
            "total_queries": self._connection_stats["queries"],
            "total_errors": self._connection_stats["errors"],
            "total_timeouts": self._connection_stats["timeouts"],
            "error_rate": round(
                (self._connection_stats["errors"] / max(1, self._connection_stats["queries"])) * 100, 
                2
            ),
            "timeout_rate": round(
                (self._connection_stats["timeouts"] / max(1, self._connection_stats["queries"])) * 100, 
                2
            )
        }
    
    async def close(self):
        """
        Đóng kết nối Weaviate an toàn (chạy trong threadpool).
        """
        if self._client:
            try:
                await asyncio.get_event_loop().run_in_executor(
                    IO_EXECUTOR,
                    lambda: self._client.close()
                )
                logger.info("Weaviate connection closed safely")
            except Exception as e:
                logger.error(f"Weaviate close error: {e}")
            finally:
                self._client = None

class GoogleAIClient:
    """
    Client cho API Google AI (Gemini), hỗ trợ:
    - Tạo embedding có retry + caching
    - Sinh trả lời từ mô hình LLM
    - Lazy configuration (chỉ cấu hình khi có request đầu tiên)
    - Timeout cho các hàm API
    - Chạy tác vụ blocking trong CPU threadpool

    Mục tiêu: giảm độ trễ, tránh block event loop và tiết kiệm chi phí API.
    """    
    _instance = None
    _configured = False # Theo dõi trạng thái đã cấu hình API key hay chưa
    _lock = asyncio.Lock() # Đảm bảo cấu hình không bị chạy song song
    _stats = {"requests": 0, "errors": 0, "cache_hits": 0}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @async_timeout(10)
    async def configure(self):
        """
        Cấu hình Google Generative AI (chỉ chạy 1 lần).
        - Nếu nhiều request gọi cùng lúc: dùng lock để tránh chạy trùng.
        - Chạy trong threadpool vì genai.configure là hàm sync.

        Raises:
            Exception nếu cấu hình thất bại.
        """
        if not self._configured:
            async with self._lock:
                if not self._configured:
                    try:
                        await asyncio.get_event_loop().run_in_executor(
                            CPU_EXECUTOR,
                            lambda: genai.configure(api_key=Config.GENAI_API_KEY)
                        )
                        self._configured = True
                        logger.info("Google AI client configured successfully")
                    except Exception as e:
                        logger.error(f"Google AI configuration failed: {e}")
                        raise
    
    @async_timeout(8)
    async def create_embedding(self, text: str) -> Optional[List[float]]:
        """
        Tạo embedding cho một đoạn văn bản với:
        - Cache
        - Retry logic
        - Timeout
        - Chạy trong CPU threadpool

        Args:
            text (str): văn bản cần tạo embedding.

        Returns:
            List[float] | None: vector embedding hoặc None nếu lỗi.
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return None
        
        normalized_text = text.strip()[:1000]  # Limit length for performance
        
        cached_embedding = await cache_manager.get_embedding(normalized_text)
        if cached_embedding is not None:
            self._stats["cache_hits"] += 1
            logger.debug(f"EMBEDDING Cache HIT: {normalized_text[:50]}...")
            return cached_embedding
        
        await self.configure()
        
        # Retry logic with exponential backoff
        last_error = None
        for attempt in range(Config.MAX_RETRIES):
            try:
                start_time = time.time()
                logger.debug(f"Creating embedding (attempt {attempt + 1}): {normalized_text[:50]}...")
                
                # Run embedding creation in CPU threadpool to prevent event loop blocking
                embedding = await asyncio.get_event_loop().run_in_executor(
                    CPU_EXECUTOR,
                    self._create_embedding_sync,
                    normalized_text
                )
                
                if embedding:
                    embed_time = (time.time() - start_time) * 1000
                    logger.debug(f"Embedding created: {len(embedding)}D in {embed_time:.1f}ms")
                    
                    # Cache the embedding with longer TTL (embeddings are expensive)
                    await cache_manager.set_embedding(normalized_text, embedding)
                    
                    self._stats["requests"] += 1
                    return embedding
                else:
                    logger.warning(f"Empty embedding response (attempt {attempt + 1})")
                    
            except asyncio.TimeoutError:
                last_error = f"Embedding timeout after 8s (attempt {attempt + 1})"
                logger.error(last_error)
            except Exception as e:
                last_error = f"Embedding error (attempt {attempt + 1}): {e}"
                logger.error(last_error)
                
                if attempt < Config.MAX_RETRIES - 1:
                    wait_time = min(Config.RETRY_DELAY * (2 ** attempt), 5.0)  # Max 5s wait
                    logger.info(f"Retrying embedding in {wait_time:.1f}s...")
                    await asyncio.sleep(wait_time)
        
        self._stats["errors"] += 1
        logger.error(f"Embedding failed after {Config.MAX_RETRIES} attempts: {last_error}")
        return None
    
    def _create_embedding_sync(self, text: str) -> Optional[List[float]]:
        """
        Hàm sync gọi API Google để tạo embedding.
        (Chạy trong threadpool)

        Returns:
            List[float] | None
        """
        try:
            response = genai.embed_content(
                model=Config.EMBEDDING_MODEL,
                content=text,
                task_type="retrieval_query"
            )
            
            if hasattr(response, 'embedding'):
                return response.embedding
            elif isinstance(response, dict) and 'embedding' in response:
                return response['embedding']
            
            return None
            
        except Exception as e:
            logger.error(f"Sync embedding creation error: {e}")
            return None
    
    async def generate_answer(
        self, 
        prompt: str, 
        max_retries: int = None,
        streaming: bool = False
    ) -> Optional[str]:
        """
        Sinh câu trả lời từ Google Gemini với:
        - Retry logic
        - Timeout
        - Tối ưu hiệu năng
        - Có thể hỗ trợ streaming (trong tương lai)

        Args:
            prompt (str): đầu vào mô hình
            max_retries (int): số lần retry tối đa
            streaming (bool): chế độ streaming (chưa dùng)

        Returns:
            str | None: câu trả lời hoặc None nếu lỗi.
        """
        await self.configure()
        max_retries = max_retries or min(Config.MAX_RETRIES, 2)  # Limit retries for speed
        
        last_error = None
        for attempt in range(max_retries):
            try:
                start_time = time.time()
                logger.debug(f"Generating answer (attempt {attempt + 1})")
                
                # Use asyncio.wait_for with Config.GENERATION_TIMEOUT
                answer = await asyncio.wait_for(
                    asyncio.get_event_loop().run_in_executor(
                        CPU_EXECUTOR,
                        self._generate_answer_sync,
                        prompt, streaming
                    ),
                    timeout=Config.GENERATION_TIMEOUT
                )
                
                if answer and answer.strip():
                    gen_time = (time.time() - start_time) * 1000
                    logger.debug(f"Answer generated: {len(answer)} chars in {gen_time:.1f}ms")
                    
                    self._stats["requests"] += 1
                    return answer.strip()
                else:
                    logger.warning(f"Empty answer response (attempt {attempt + 1})")
                    
            except asyncio.TimeoutError:
                last_error = f"Answer generation timeout after {Config.GENERATION_TIMEOUT}s (attempt {attempt + 1})"
                logger.error(last_error)
            except Exception as e:
                last_error = f"Answer generation error (attempt {attempt + 1}): {e}"
                logger.error(last_error)
                
                if attempt < max_retries - 1:
                    wait_time = min(Config.RETRY_DELAY * (2 ** attempt), 3.0)  # Max 3s wait
                    logger.info(f"Retrying answer generation in {wait_time:.1f}s...")
                    await asyncio.sleep(wait_time)
        
        self._stats["errors"] += 1
        logger.error(f"Answer generation failed after {max_retries} attempts: {last_error}")
        return None
    
    def _generate_answer_groq(self, prompt: str) -> Optional[str]:
        """
        Fallback: Gọi Groq API khi Gemini fail.
        
        Returns:
            str | None
        """
        try:
            groq_api_key = os.getenv("GROQ_API_KEY")
            if not groq_api_key:
                logger.error("GROQ_API_KEY not found in environment")
                return None
            
            client = OpenAI(
                api_key=groq_api_key,
                base_url=os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1")
            )
            
            response = client.chat.completions.create(
                model=os.getenv("GROQ_MODEL_ANSWER", "llama-3.3-70b-versatile"),
                messages=[{"role": "user", "content": prompt}],
                temperature=Config.LLM_TEMPERATURE,
                max_tokens=Config.LLM_MAX_TOKENS,
                top_p=Config.LLM_TOP_P
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return None
    
    def _generate_answer_sync(self, prompt: str, streaming: bool = False) -> Optional[str]:
        """
        Hàm sync gọi Google Gemini để sinh câu trả lời.
        Nếu fail, fallback sang Groq API.
        (Chạy trong CPU threadpool)

        Returns:
            str | None
        """
        try:
            model = genai.GenerativeModel(
                Config.CHAT_MODEL,
                generation_config={
                    "temperature": Config.LLM_TEMPERATURE,
                    "top_p": Config.LLM_TOP_P,
                    "top_k": Config.LLM_TOP_K,
                    "max_output_tokens": Config.LLM_MAX_TOKENS,
                    "candidate_count": Config.LLM_CANDIDATE_COUNT
                }
            )
            
            if streaming:
                response = model.generate_content(prompt)
            else:
                response = model.generate_content(prompt)
            
            # Check if response has text
            text = getattr(response, "text", "")
            if not text or not text.strip():
                raise Exception("Gemini returned empty response (likely quota exceeded)")
            
            return text
            
        except Exception as e:
            logger.warning(f"Gemini API failed: {e}, falling back to Groq...")
            # Fallback to Groq
            return self._generate_answer_groq(prompt)
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get client statistics"""
        total_requests = self._stats["requests"] + self._stats["errors"]
        cache_hit_rate = round(
            (self._stats["cache_hits"] / max(1, self._stats["cache_hits"] + self._stats["requests"])) * 100,
            2
        )
        error_rate = round(
            (self._stats["errors"] / max(1, total_requests)) * 100,
            2
        )
        
        return {
            "total_requests": total_requests,
            "successful_requests": self._stats["requests"],
            "cache_hits": self._stats["cache_hits"],
            "errors": self._stats["errors"],
            "cache_hit_rate": cache_hit_rate,
            "error_rate": error_rate,
            "configured": self._configured
        }
    
    async def check_health(self) -> bool:
        try:
            await self.configure()
            return self._configured
        except Exception as e:
            logger.error(f"Google AI health check failed: {e}")
            return False

weaviate_client = WeaviateClient()
google_ai_client = GoogleAIClient()

async def cleanup_clients():
    try:
        await weaviate_client.close()
        
        # Shutdown threadpools
        CPU_EXECUTOR.shutdown(wait=False)
        IO_EXECUTOR.shutdown(wait=False)
        
        logger.info("All clients and threadpools cleaned up")
    except Exception as e:
        logger.error(f"Client cleanup error: {e}")

async def get_system_stats() -> Dict[str, Any]:
    try:
        weaviate_stats = await weaviate_client.get_connection_stats()
        google_ai_stats = await google_ai_client.get_stats()
        cache_stats = await cache_manager.get_stats()
        
        return {
            "weaviate": weaviate_stats,
            "google_ai": google_ai_stats,
            "cache": cache_stats,
            "threadpools": {
                "cpu_threads": CPU_EXECUTOR._threads if hasattr(CPU_EXECUTOR, '_threads') else 0,
                "io_threads": IO_EXECUTOR._threads if hasattr(IO_EXECUTOR, '_threads') else 0,
                "cpu_queue": CPU_EXECUTOR._work_queue.qsize() if hasattr(CPU_EXECUTOR, '_work_queue') else 0,
                "io_queue": IO_EXECUTOR._work_queue.qsize() if hasattr(IO_EXECUTOR, '_work_queue') else 0
            }
        }
    except Exception as e:
        logger.error(f"System stats error: {e}")
        return {"error": str(e)}