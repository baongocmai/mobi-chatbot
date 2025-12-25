# rag_service_optimized.py
"""
Bao gồm:
- Tối ưu async + threadpool cho nhiệm vụ CPU/I/O
- Caching nhiều tầng: FAQ cache, embedding cache, search cache
- Progressive hybrid search (Weaviate)
- Tối ưu thời gian tạo embedding, search và sinh câu trả lời
"""
import asyncio
import concurrent.futures
import functools
import time
from typing import List, Optional, Dict, Any

from config import Config
from logger import get_logger
from clients import weaviate_client, google_ai_client, IO_EXECUTOR, CPU_EXECUTOR
from cache import cache_manager
from utils import QueryParser, TextProcessor, FAQMatcher, AddonProcessor

logger = get_logger("rag")

# MockMetadata class for keyword search results (outside function for pickling)
class KeywordResultMetadata:
    """Metadata wrapper for keyword search results with BM25 scores"""
    def __init__(self, distance, bm25_score=None):
        self.distance = distance
        self.score = bm25_score  # Original BM25 score

def async_timeout(timeout_seconds: int):
    """
    Decorator thêm timeout cho hàm async.

    Nếu hàm chạy quá lâu → raise TimeoutError và ghi log.

    Args:
        timeout_seconds: số giây timeout.

    Returns:
        Hàm async đã được bọc.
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
                logger.error(f"RAG operation {func.__name__} timed out after {timeout_seconds}s")
                raise
        return wrapper
    return decorator

class RAGService:
    """
    RAG service bao gồm pipeline:
        1. Kiểm tra FAQ (nhanh nhất)
        2. Parse query (CPU-bound → chạy trong threadpool)
        3. Tạo embedding (cached)
        4. Hybrid search với Weaviate (tối ưu, timeout)
        5. Build prompt với context
        6. Sinh câu trả lời (Google AI)

    Toàn bộ pipeline được tối ưu:
        - Không block event loop
        - Sử dụng CPU/IO threadpool hợp lý
        - Nhiều lớp cache
        - Log + thống kê hiệu năng
    """    
    def __init__(self):
        self.query_parser = QueryParser()
        self.text_processor = TextProcessor()
        self.faq_matcher = FAQMatcher()
        self.addon_processor = AddonProcessor()
        
        # Performance tracking
        self.stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "faq_matches": 0,
            "rag_searches": 0,
            "avg_response_time": 0,
            "timeouts": 0,
            "errors": 0
        }
    
    async def _update_stats(self, operation: str, duration_ms: float, success: bool):
        """
        Cập nhật thống kê hiệu năng.

        Args:
            operation: loại thao tác ("faq_match", "rag_success", "timeout"...)
            duration_ms: thời gian xử lý
            success: thao tác có thành công hay không
        """
        self.stats["total_queries"] += 1
        if not success:
            if operation == "timeout":
                self.stats["timeouts"] += 1
            else:
                self.stats["errors"] += 1
        
        # Update running average
        total = self.stats["total_queries"]
        self.stats["avg_response_time"] = (
            (self.stats["avg_response_time"] * (total - 1) + duration_ms) / total
        )
    
    async def _parse_query_optimized(self, question: str) -> tuple:
        """
        Phân tích query trong CPU threadpool để tránh block event loop.

        Returns:
            (expanded_question, service_type, term, storage, content_type)
        """
        try:
            result = await asyncio.get_event_loop().run_in_executor(
                CPU_EXECUTOR,
                self._parse_query_sync,
                question
            )
            return result
        except Exception as e:
            logger.error(f"Query parsing error: {e}")
            expanded_question = question.strip()
            if not expanded_question.endswith("?"):
                expanded_question += "?"
            return expanded_question, None, None, None, None
    
    def _parse_query_sync(self, question: str) -> tuple:
        """
        Hàm parse query chạy đồng bộ trong CPU threadpool.

        - Chuẩn hóa câu hỏi
        - Gọi QueryParser để phân tích domain / intent
        """
        try:
            expanded_question = question.strip()
            if not expanded_question.endswith("?"):
                expanded_question += "?"
            
            service_type, term, storage, content_type = self.query_parser.parse_query(expanded_question)
            return expanded_question, service_type, term, storage, content_type
        except Exception as e:
            logger.error(f"Sync query parsing error: {e}")
            return question, None, None, None, None
    
    @async_timeout(2)
    async def _get_embedding_optimized(self, text: str) -> Optional[List[float]]:
        """
        Lấy embedding với cơ chế:
        - Kiểm tra cache trước
        - Nếu không có → gọi Google AI API
        - Cache lại kết quả (TTL dài)
        """
        try:
            embedding = await cache_manager.get_embedding(text)
            if embedding:
                logger.debug(f"Embedding cache HIT: {text[:50]}...")
                return embedding
            
            embedding = await google_ai_client.create_embedding(text)
            if embedding:
                await cache_manager.set_embedding(text, embedding)
                logger.debug(f"Embedding created and cached: {len(embedding)}D")
                return embedding
            
            return None
        except asyncio.TimeoutError:
            logger.error("Embedding generation timeout after 2s")
            return None
        except Exception as e:
            logger.error(f"Embedding error: {e}")
            return None
    
    @async_timeout(4)
    async def _search_with_embedding_optimized(
        self, 
        question: str, 
        embedding: List[float], 
        user_id: str = None
    ) -> Optional[List[Any]]:
        """
        Tìm kiếm Weaviate:
        - Kiểm tra cache kết quả search trước
        - Nếu chưa có → gọi progressive search
        - Cache kết quả
        """
        try:
            cached_results = await cache_manager.get_search_results(question, "", user_id)
            if cached_results:
                logger.debug(f"Search cache HIT for user {user_id}: {question[:50]}...")
                return cached_results
            
            results = await self.progressive_search_optimized(question, embedding, [], user_id)
            
            if results:
                asyncio.create_task(
                    cache_manager.set_search_results(question, "", results, user_id)
                )
                logger.info(f"Search completed and cached: {len(results)} results")
            
            return results
            
        except asyncio.TimeoutError:
            logger.error(f"Search timeout after 4s: {question[:50]}...")
            return []
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    @async_timeout(5)  
    async def progressive_search_optimized(
        self, 
        question: str, 
        embedding: List[float], 
        filters: List, 
        user_id: str = None
    ) -> List[Any]:
        """
        Tìm kiếm kết hợp semantic + keyword + expand neighbors (inspired by code tham khảo).
        
        Logic:
        1. Semantic search: lấy SEMANTIC_TOP_K=9 chunks (60%)
        2. Keyword search: lấy KEYWORD_TOP_K=6 chunks (40%)
        3. Merge với deduplication theo UUID → selected
        4. Pick seeds từ các chunks tốt nhất (EXPAND_SEEDS=2)
        5. Expand neighbors từ seeds (EXPAND_NEIGHBORS=3)
        6. Fill to target MAX_CONTEXT_RESULTS=15 nếu FILL_TO_TARGET=True
        7. Sort và return 15 chunks tốt nhất
        
        Returns:
            List of 15 unique chunks with neighbors expanded
        """
        try:
            # 1. Semantic search (9 chunks)
            semantic_results = await weaviate_client.semantic_search(
                vector=embedding,
                top_k=Config.SEMANTIC_TOP_K,
                filters=None,
                user_id=user_id
            )
            logger.info(f"[SEMANTIC] Found {len(semantic_results)} chunks")
            
            # 2. Keyword search (6 chunks)
            keyword_results = await weaviate_client.keyword_search(
                query=question,
                top_k=Config.KEYWORD_TOP_K,
                exact_match=Config.KEYWORD_EXACT_MATCH,
                user_id=user_id
            )
            logger.info(f"[KEYWORD] Found {len(keyword_results)} chunks")
            
            # Assign BM25 scores to keyword results (normalize to ~0.5-1.0 range like semantic)
            for i, r in enumerate(keyword_results, 1):
                if hasattr(r, 'metadata') and hasattr(r.metadata, 'score'):
                    # BM25 scores usually 0-10, normalize to semantic range
                    bm25_score = float(r.metadata.score or 0.0)
                    normalized = min(1.0, bm25_score / 5.0)  # Scale: 5.0 BM25 = 1.0 normalized
                    # Create metadata with distance for compatibility with _get_score
                    r.metadata = KeywordResultMetadata(1.0 - normalized, bm25_score)
                    # LOG: BM25 details (DEBUG only)
                    if Config.LOG_LEVEL == "DEBUG":
                        title = r.properties.get('title', '') if hasattr(r, 'properties') else ''
                        sub = r.properties.get('sub_title', '') if hasattr(r, 'properties') else ''
                        logger.debug(f"  [KEYWORD #{i}] BM25={bm25_score:.3f} normalized={normalized:.3f} [{title} • {sub}]")
            
            # 3. Merge với deduplication
            seen_uuids = set()
            selected = []
            
            def _dedupe_key(result):
                if hasattr(result, 'uuid'):
                    return str(result.uuid)
                if hasattr(result, 'properties'):
                    props = result.properties
                    fname = props.get('fileName', '')
                    cidx = props.get('chunkIndex', '')
                    if fname and cidx is not None:
                        return f"{fname}::{cidx}"
                return id(result)
            
            def add_if_new(items):
                for r in items:
                    k = _dedupe_key(r)
                    if k in seen_uuids:
                        continue
                    seen_uuids.add(k)
                    selected.append(r)
            
            # Thêm semantic trước (ưu tiên cao)
            add_if_new(semantic_results[:Config.SEMANTIC_TOP_K])
            # Thêm keyword
            add_if_new(keyword_results[:Config.KEYWORD_TOP_K])
            
            logger.info(f"[SELECTION] After sem+kw: {len(selected)} chunks")
            
            # 4. Fallback nếu quá ít
            if not selected:
                logger.warning("No results from primary search, trying fallback...")
                fallback_semantic = await weaviate_client.semantic_search(
                    vector=embedding,
                    top_k=Config.FALLBACK_TOP_K,
                    user_id=user_id
                )
                fallback_keyword = await weaviate_client.keyword_search(
                    query=question,
                    top_k=Config.FALLBACK_TOP_K // 2,
                    exact_match=False,
                    user_id=user_id
                )
                add_if_new(fallback_semantic)
                add_if_new(fallback_keyword)
                logger.info(f"[FALLBACK] Total: {len(selected)} chunks")
                if not selected:
                    return []
            
            # 5. Pick seeds để expand (ưu tiên keyword results có BM25 score cao)
            def _get_score(r):
                if hasattr(r, 'metadata') and hasattr(r.metadata, 'distance'):
                    return 1.0 - float(r.metadata.distance or 0.0)
                return 0.0
            
            def _get_score_with_keyword_bonus(r):
                """Score với bonus cho keyword results"""
                base_score = _get_score(r)
                # Check if from keyword results (có metadata.score là BM25)
                if hasattr(r, 'metadata') and hasattr(r.metadata, 'score'):
                    base_score += 0.15  # Bonus cho keyword match (exact match quan trọng hơn)
                return base_score
            
            def _section_key(r):
                if not hasattr(r, 'properties'):
                    return None
                props = r.properties
                fname = props.get('fileName', '')
                title = (props.get('title', '') or '').strip().lower()
                sub = (props.get('sub_title', '') or '').strip().lower()
                if fname and title:
                    return (fname, title, sub)
                return None
            
            # Sort by score WITH keyword bonus để pick seeds
            candidates_sorted = sorted(selected, key=_get_score_with_keyword_bonus, reverse=True)
            
            # LOG: Top candidates with keyword bonus (DEBUG only)
            if Config.LOG_LEVEL == "DEBUG":
                logger.debug(f"[EXPAND] Top 5 candidates for seed selection:")
                for i, r in enumerate(candidates_sorted[:5], 1):
                    base = _get_score(r)
                    bonus_score = _get_score_with_keyword_bonus(r)
                    has_bonus = hasattr(r, 'metadata') and hasattr(r.metadata, 'score')
                    title = r.properties.get('title', '') if hasattr(r, 'properties') else ''
                    sub = r.properties.get('sub_title', '') if hasattr(r, 'properties') else ''
                    logger.debug(f"  #{i}: score={base:.3f} bonus={bonus_score:.3f} keyword={has_bonus} [{title} • {sub}]")
            
            seeds = []
            seen_sections = set()
            
            for r in candidates_sorted:
                sec = _section_key(r)
                if not sec or sec in seen_sections:
                    continue
                seen_sections.add(sec)
                seeds.append(r)
                if len(seeds) >= Config.EXPAND_SEEDS:
                    break
            
            logger.info(f"[EXPAND] Picked {len(seeds)} seeds for neighbor expansion")
            if Config.LOG_LEVEL == "DEBUG":
                for i, seed in enumerate(seeds, 1):
                    title = seed.properties.get('title', '') if hasattr(seed, 'properties') else ''
                    sub = seed.properties.get('sub_title', '') if hasattr(seed, 'properties') else ''
                    score = _get_score_with_keyword_bonus(seed)
                    logger.debug(f"  Seed #{i} (score={score:.3f}): [{title} • {sub}]")
            
            # 6. Expand neighbors từ seeds (logic đầy đủ như code tham khảo)
            nei_budget = Config.EXPAND_NEIGHBORS
            if Config.FILL_TO_TARGET:
                # Chỉ kéo đủ để đạt MAX_CONTEXT_RESULTS
                nei_budget = min(Config.EXPAND_NEIGHBORS, max(0, Config.MAX_CONTEXT_RESULTS - len(selected)))
            
            # Helper: check if string có meaningful tokens (không rỗng/toàn stopword)
            def _has_meaningful_content(text):
                if not text or not text.strip():
                    return False
                # Simple check: có ít nhất 1 từ không phải stopword thông dụng
                stops = {'và', 'là', 'các', 'của', 'có', 'được', 'cho', 'với', 'từ', 'trong', 'này', 'đó'}
                words = text.lower().split()
                meaningful = [w for w in words if w not in stops and len(w) > 1]
                return len(meaningful) > 0
            
            # Tạo neighbors_lists với cursor để round-robin
            neighbors_lists = []
            for seed in seeds:
                if not hasattr(seed, 'properties'):
                    continue
                    
                props = seed.properties
                fname = props.get('fileName', '')
                title = props.get('title', '')
                sub_title = props.get('sub_title', '')
                chunk_idx = props.get('chunkIndex', '')
                
                if not fname:
                    continue
                
                # Clean và check meaningful
                title_clean = (title or '').strip()
                sub_clean = (sub_title or '').strip()
                
                # Bỏ title/sub rỗng hoặc toàn stopword
                if not title_clean or not _has_meaningful_content(title_clean):
                    title_clean = None
                if not sub_clean or not _has_meaningful_content(sub_clean):
                    sub_clean = None
                
                # Cascading fallback: title+sub → title → sub → file_id only
                sibs = []
                try:
                    # Try 1: title + sub
                    if title_clean is not None and sub_clean is not None:
                        sibs = await weaviate_client.get_section_chunks(
                            file_name=fname,
                            title=title_clean,
                            sub_title=sub_clean,
                            limit=12,
                            user_id=user_id
                        )
                        # Fallback nếu không có kết quả
                        if not sibs:
                            sibs = await weaviate_client.get_section_chunks(
                                file_name=fname,
                                title=title_clean,
                                sub_title="",
                                limit=12,
                                user_id=user_id
                            )
                    # Try 2: title only
                    elif title_clean is not None:
                        sibs = await weaviate_client.get_section_chunks(
                            file_name=fname,
                            title=title_clean,
                            sub_title="",
                            limit=12,
                            user_id=user_id
                        )
                    # Try 3: sub only
                    elif sub_clean is not None:
                        sibs = await weaviate_client.get_section_chunks(
                            file_name=fname,
                            title="",
                            sub_title=sub_clean,
                            limit=12,
                            user_id=user_id
                        )
                    # Try 4: file_id only (an toàn nhất)
                    else:
                        sibs = await weaviate_client.get_section_chunks(
                            file_name=fname,
                            title="",
                            sub_title="",
                            limit=12,
                            user_id=user_id
                        )
                    
                    # Exclude seed chunk itself
                    if chunk_idx is not None:
                        sibs = [s for s in sibs if hasattr(s, 'properties') and s.properties.get('chunkIndex') != chunk_idx]
                    
                except Exception as e:
                    logger.warning(f"Error fetching neighbors for seed {fname}: {e}")
                    sibs = []
                
                neighbors_lists.append({
                    "seed": seed, 
                    "sibs": sibs, 
                    "cursor": 0
                })
            
            # Round-robin lấy từ các neighbors_lists
            added = 0
            while added < nei_budget and any(n["cursor"] < len(n["sibs"]) for n in neighbors_lists):
                for n in neighbors_lists:
                    if added >= nei_budget:
                        break
                    
                    cursor = n["cursor"]
                    sibs = n["sibs"]
                    seed = n["seed"]
                    
                    if cursor >= len(sibs):
                        continue
                    
                    nei = sibs[cursor]
                    n["cursor"] += 1
                    
                    # Set neighbor score = seed score * 0.97 (decay)
                    seed_score = _get_score(seed)
                    if hasattr(nei, 'metadata'):
                        if not hasattr(nei.metadata, 'distance'):
                            # Create mock metadata với distance derived from seed score
                            class MockMetadata:
                                def __init__(self, distance):
                                    self.distance = distance
                            nei.metadata = MockMetadata(1.0 - seed_score * 0.97)
                    
                    # Deduplicate
                    k = _dedupe_key(nei)
                    if k in seen_uuids:
                        continue
                    
                    seen_uuids.add(k)
                    selected.append(nei)
                    added += 1
            
            logger.info(f"[EXPAND] Added {added} neighbor chunks via round-robin")
            
            # 7. Fill to target nếu vẫn thiếu (với score bonus cho same section)
            if Config.FILL_TO_TARGET and len(selected) < Config.MAX_CONTEXT_RESULTS:
                need = Config.MAX_CONTEXT_RESULTS - len(selected)
                
                # Collect seed sections để apply bonus
                seed_secs = {_section_key(s) for s in seeds if _section_key(s)}
                
                def _score_with_bonus(x):
                    """Score với bonus cho chunks cùng section với seeds"""
                    s = _get_score(x)
                    sec = _section_key(x)
                    if sec in seed_secs:
                        s += 0.02   # bonus cho same section
                    else:
                        s -= 0.01   # penalty cho different section
                    return s
                
                # Lấy thêm từ pool semantic + keyword
                remainder = []
                for r in semantic_results + keyword_results:
                    k = _dedupe_key(r)
                    if k not in seen_uuids:
                        remainder.append(r)
                        seen_uuids.add(k)
                
                # Sort với bonus logic
                remainder.sort(key=_score_with_bonus, reverse=True)
                selected.extend(remainder[:need])
                logger.info(f"[FILL] Filled {len(remainder[:need])} more chunks to reach target (with section bonus)")
            
            # 8. Sort theo score và cắt đúng MAX_CONTEXT_RESULTS
            selected.sort(key=_get_score, reverse=True)
            final = selected[:Config.MAX_CONTEXT_RESULTS]
            
            logger.info(f"[FINAL] Returning {len(final)} chunks to generate answer")
            return final
            
        except asyncio.TimeoutError:
            logger.error("Progressive search timeout")
            return []
        except Exception as e:
            logger.error(f"Progressive search error: {e}", exc_info=True)
            return []
    
    async def _check_faq_optimized(self, question: str, user_id: str = None) -> Optional[str]:
        try:
            cached_faq = await cache_manager.get_faq_answer(question, user_id)
            if cached_faq:
                logger.debug(f"FAQ cache HIT for user {user_id}")
                return cached_faq
            
            faq_result = await asyncio.get_event_loop().run_in_executor(
                CPU_EXECUTOR,
                self.faq_matcher.find_best_match,
                question
            )
            
            if faq_result:
                # Cache FAQ result
                asyncio.create_task(
                    cache_manager.set_faq_answer(question, faq_result, user_id)
                )
                logger.debug(f"FAQ match found and cached")
                return faq_result
            
            return None
        except Exception as e:
            logger.error(f"FAQ check error: {e}")
            return None
    
    async def _generate_answer_optimized(
        self, 
        question: str, 
        search_results: List[Any], 
        history: Optional[List[Dict]] = None
    ) -> Optional[str]:
        """Generate answer with context using CPU threadpool"""
        try:
            logger.info(f"_generate_answer_optimized START: {len(search_results)} search results")
            
            # Validate search results
            valid_results = []
            for result in search_results[:Config.MAX_CONTEXT_RESULTS]:
                if hasattr(result, 'properties') and 'text' in result.properties:
                    valid_results.append(result)
            
            if not valid_results:
                logger.warning("No valid search results found")
                return None
            
            # Build prompt with full search results (có title/sub_title)
            prompt = await self._build_prompt_optimized(question, valid_results, history)
            
            # Generate answer with timeout from Config
            answer = await asyncio.wait_for(
                google_ai_client.generate_answer(
                    prompt, 
                    max_retries=2,  
                    streaming=False
                ),
                timeout=Config.GENERATION_TIMEOUT
            )
            
            return answer
            
        except asyncio.TimeoutError:
            logger.error("Answer generation timeout")
            return None
        except Exception as e:
            logger.error(f"Answer generation error: {e}")
            return None
    
    async def _build_prompt_optimized(
        self, 
        user_question: str, 
        search_results: List[Any], 
        history: Optional[List[Dict]] = None
    ) -> str:
        """
        Xây dựng prompt RAG với:
        - Context có title/sub_title header rõ ràng
        - Lịch sử hội thoại (3 lượt gần nhất)
        - Hướng dẫn trả lời chi tiết

        Trả về:
            Chuỗi prompt hoàn chỉnh gửi sang Google AI.
        """
        # Lịch sử hội thoại
        history_str = ""
        if history:
            for turn in history[-Config.MAX_HISTORY_TURNS:]:
                user_msg = turn.get('user', '')[:Config.MAX_USER_MSG_LENGTH]
                bot_msg = turn.get('bot', '')[:Config.MAX_BOT_MSG_LENGTH]
                history_str += f"Người dùng: {user_msg}\nBot: {bot_msg}\n"
        
        ctx_blocks = []
        for i, result in enumerate(search_results[:Config.MAX_CONTEXT_CHUNKS], 1):
            if not hasattr(result, 'properties'):
                continue
            
            props = result.properties
            title = props.get('title', '').strip()
            sub_title = props.get('sub_title', '').strip()
            text = props.get('text', '')[:Config.MAX_CONTEXT_TEXT_LENGTH]
            
            if not text.strip():
                continue
            
            # Build header: title • sub_title
            header_parts = [title, sub_title]
            header = " • ".join([p for p in header_parts if p])
            
            # Format: Đoạn {i} [{header}]\n{text}
            if header:
                ctx_blocks.append(f"Đoạn {i} [{header}]\n{text}")
            else:
                ctx_blocks.append(f"Đoạn {i}\n{text}")
        
        formatted_context = "\n\n".join(ctx_blocks)
        
        # Quy tắc trả lời
        rules = """- Trả lời dựa trên tài liệu, thân thiện, dễ hiểu
- Từ tài liệu tham khảo hãy tổng hợp và trả lời người dùng 
- Với câu hỏi HƯỚNG DẪN (cách làm/tạo):
  • Đường dẫn chi tiết từng bước
  • Liệt kê ĐẦY ĐỦ các bước, format:
    1. **Bước 1:** [Tên bước]
       - Chi tiết thao tác
    2. **Bước 2:** [Tên bước]
       - Chi tiết thao tác
    Lưu ý - nếu có
- Với câu hỏi TƯ VẤN/SO SÁNH: Phân tích và đề xuất cụ thể để khách hàng lựa chọn
- Format giá tiền: "100 VNĐ" -> "100.000 VNĐ"
- CHỉ trả lời "liên hệ support.cloud@mobifone.vn" KHI tài liệu HOÀN TOÀN KHÔNG đề cập
"""
        
        prompt = f"""Bạn là chuyên gia tư vấn Cloud của MobiFone.

### Nhiệm vụ
Trả lời và tư vấn dịch vụ Cloud cho khách hàng

### Tài liệu nội bộ
{formatted_context}

### Quy tắc
{rules}

### Lịch sử hội thoại
{history_str if history_str else 'Không có'}

### Câu hỏi
{user_question}

### Trả lời
"""
        
        return prompt.strip()
    
    def _get_fallback_response(self, processing_time_ms: float, error_type: str) -> Dict[str, Any]:
        fallback_messages = {
            "timeout": (
                "Xin lỗi, yêu cầu của bạn đang mất nhiều thời gian xử lý. "
                "Vui lòng thử lại với câu hỏi ngắn gọn hơn hoặc liên hệ "
                "support.cloud@mobifone.vn để được hỗ trợ trực tiếp."
            ),
            "embedding_error": (
                "Xin lỗi, hệ thống đang gặp sự cố trong việc xử lý câu hỏi của bạn. "
                "Vui lòng thử lại sau hoặc liên hệ support.cloud@mobifone.vn."
            ),
            "search_error": (
                "Xin lỗi, hiện tại tôi không thể tìm thấy thông tin liên quan đến câu hỏi của bạn. "
                "Vui lòng liên hệ support.cloud@mobifone.vn để được tư vấn chi tiết."
            ),
            "generation_error": (
                "Xin lỗi, tôi gặp sự cố khi tạo câu trả lời. "
                "Vui lòng thử lại hoặc liên hệ support.cloud@mobifone.vn."
            ),
            "system_error": (
                "Xin lỗi, hệ thống đang gặp sự cố kỹ thuật. "
                "Vui lòng thử lại sau hoặc liên hệ support.cloud@mobifone.vn để được hỗ trợ."
            )
        }
        
        return {
            "answer": fallback_messages.get(error_type, fallback_messages["system_error"]),
            "source": "fallback",
            "context_count": 0,
            "processing_steps": {
                "total_ms": processing_time_ms,
                "error_type": error_type
            }
        }
    
    async def process_query_optimized(
        self, 
        question: str, 
        history: Optional[List[Dict]] = None,
        user_context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Pipeline xử lý câu hỏi RAG:
            1. FAQ → trả lời ngay
            2. Parse câu hỏi
            3. Tạo embedding
            4. Hybrid search (Weaviate)
            5. Generate answer (Google AI)
            6. Ghi log + thống kê chi tiết
        """
        start_time = time.time()
        user_id = user_context.get("user_id", "anonymous") if user_context else "anonymous"
        
        try:
            logger.info(f"Processing query for user {user_id}: {question[:100]}...")
            
            faq_start = time.time()
            faq_answer = await self._check_faq_optimized(question, user_id)
            faq_time = (time.time() - faq_start) * 1000
            
            if faq_answer:
                total_time = (time.time() - start_time) * 1000
                self.stats["faq_matches"] += 1
                await self._update_stats("faq_match", total_time, True)
                
                logger.info(f"FAQ match for user {user_id} in {total_time:.1f}ms")
                return {
                    "answer": faq_answer,
                    "source": "faq",
                    "context_count": 1,
                    "processing_steps": {
                        "faq_check_ms": faq_time,
                        "total_ms": total_time
                    }
                }
            
            parse_start = time.time()
            expanded_question, service_type, term, storage, content_type = await self._parse_query_optimized(question)
            parse_time = (time.time() - parse_start) * 1000
            
            embed_start = time.time()
            embedding = await self._get_embedding_optimized(expanded_question)
            embed_time = (time.time() - embed_start) * 1000
            
            if not embedding:
                total_time = (time.time() - start_time) * 1000
                await self._update_stats("embedding_failed", total_time, False)
                
                return self._get_fallback_response(total_time, "embedding_error")
            
            search_start = time.time()
            search_results = await self._search_with_embedding_optimized(
                expanded_question, embedding, user_id
            )
            search_time = (time.time() - search_start) * 1000
            
            if not search_results:
                total_time = (time.time() - start_time) * 1000
                await self._update_stats("search_failed", total_time, False)
                
                return self._get_fallback_response(total_time, "search_error")
            
            answer_start = time.time()
            final_answer = await self._generate_answer_optimized(
                expanded_question, search_results, history
            )
            answer_time = (time.time() - answer_start) * 1000
            
            total_time = (time.time() - start_time) * 1000
            
            if final_answer:
                self.stats["rag_searches"] += 1
                await self._update_stats("rag_success", total_time, True)
                
                logger.info(f"RAG processing completed for user {user_id} in {total_time:.1f}ms")
                return {
                    "answer": final_answer,
                    "source": "rag",
                    "context_count": len(search_results),
                    "processing_steps": {
                        "faq_check_ms": faq_time,
                        "query_parse_ms": parse_time,
                        "embedding_ms": embed_time,
                        "search_ms": search_time,
                        "answer_generation_ms": answer_time,
                        "total_ms": total_time
                    }
                }
            else:
                await self._update_stats("generation_failed", total_time, False)
                return self._get_fallback_response(total_time, "generation_error")
                
        except asyncio.TimeoutError:
            total_time = (time.time() - start_time) * 1000
            await self._update_stats("timeout", total_time, False)
            logger.error(f"Query processing TIMEOUT for user {user_id} after {total_time:.1f}ms")
            
            return self._get_fallback_response(total_time, "timeout")
            
        except Exception as e:
            total_time = (time.time() - start_time) * 1000
            await self._update_stats("error", total_time, False)
            logger.error(f"Query processing ERROR for user {user_id}: {e}", exc_info=True)
            
            return self._get_fallback_response(total_time, "system_error")
    
    async def get_performance_stats(self) -> Dict[str, Any]:
        return {
            "rag_service": self.stats,
            "cache_performance": await cache_manager.get_stats(),
            "client_performance": {
                "weaviate": await weaviate_client.get_connection_stats(),
                "google_ai": await google_ai_client.get_stats()
            }
        }
    
    async def reset_stats(self):
        self.stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "faq_matches": 0,
            "rag_searches": 0,
            "avg_response_time": 0,
            "timeouts": 0,
            "errors": 0
        }
        logger.info("RAG service statistics reset")
    
    async def process_query(
        self, 
        question: str, 
        history: Optional[List[Dict]] = None,
        user_context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        return await self.process_query_optimized(question, history, user_context)