"""
Các hàm tiện ích phục vụ xử lý văn bản, phân tích câu hỏi, FAQ matching,
và xử lý logic liên quan đến addon.

Module này gồm 4 thành phần chính:
    - TextProcessor: chuẩn hóa và tiền xử lý văn bản
    - QueryParser: phân tích câu hỏi người dùng (extract service/term/storage/type)
    - FAQMatcher: tìm câu trả lời FAQ bằng fuzzy matching + caching
    - AddonProcessor: xử lý các câu hỏi liên quan đến addon (CPU/RAM/SSD/HDD...)
"""
import re
import unicodedata
import string
from typing import Dict, List, Optional, Tuple
from rapidfuzz import process, fuzz

from config import Config
from logger import get_logger
from cache import get_faq_data, get_addon_items, cache_manager

logger = get_logger("utils")

class TextProcessor:
    """Các hàm xử lý và chuẩn hóa văn bản cho pipeline RAG."""
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Chuẩn hóa văn bản tiếng Việt để tăng độ chính xác khi matching.

        Gồm các bước:
            - Bỏ dấu (NFD normalize)
            - Chuyển chữ thường
            - Xóa dấu câu
            - Chuẩn hóa một số từ phổ biến

        Args:
            text: văn bản đầu vào

        Returns:
            str: văn bản đã được chuẩn hóa
        """
        if not text:
            return ""
        
        text = ''.join(
            c for c in unicodedata.normalize('NFD', text) 
            if unicodedata.category(c) != 'Mn'
        )
        
        text = text.lower().translate(str.maketrans('', '', string.punctuation))
        
        text = text.replace("thang", "tháng")
        
        return text.strip()
    
    @staticmethod
    def split_price_and_followup(text: str) -> str:
        """
        Thêm xuống dòng sau ký tự VNĐ để hiển thị đẹp hơn.

        Args:
            text: chuỗi chứa giá tiền

        Returns:
            str: chuỗi đã thêm xuống dòng sau ký tự VNĐ
        """
        return re.sub(
            r"(VNĐ)\s+(?=[A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯa-zàáâãèéêìíòóôõùúăđĩũơưẠ-ỹ])",
            r"\1\n",
            text
        )
    
    @staticmethod
    def remove_storage_terms(text: str) -> str:
        """
        Loại bỏ các từ liên quan tới loại ổ cứng (SSD/HDD) để mở rộng kết quả search.

        Args:
            text: văn bản đầu vào

        Returns:
            str: văn bản sau khi loại bỏ các từ SSD/HDD
        """
        return re.sub(r"\b(ssd|hdd)\b", "", text, flags=re.IGNORECASE).strip()

class QueryParser:
    """Phân tích câu hỏi để trích xuất service, term, storage và content type."""
    
    @staticmethod
    def parse_query(question: str) -> Tuple[Optional[str], Optional[str], Optional[str], Optional[str]]:
        """
        Phân tích câu hỏi người dùng để trích xuất service, term, storage và content type
        
        Args:
            question: Câu hỏi người dùng
        
        Returns:
            Tuple of (service_type, term, storage, content_type)
        """
        q = TextProcessor.normalize_text(question)
        
        # Extract service type (Cloud 1, Cloud 2, etc.)
        service = None
        match = re.search(r"\bcloud\s*(\d{1,2})\b", q)
        if match:
            service = f"CLOUD{match.group(1)}"
        
        # Extract term (subscription period)
        term = None
        if "1 tháng" in q or "1 thang" in q:
            term = "1 tháng"
        elif "6 tháng" in q or "6 thang" in q:
            term = "6 tháng" 
        elif "12 tháng" in q or "12 thang" in q:
            term = "12 tháng"
        
        # Extract storage type
        storage = None
        if "ssd" in q:
            storage = "ssd"
        elif "hdd" in q:
            storage = "hdd"
        
        # Determine content type
        content_type = None
        addon_keywords = [
            "mua them", "cau hinh mua them", "them cau hinh", "tang dung luong",
            "them o cung", "mo rong o cung", "backup", "ip", "cpu", "ram",
            "cau hinh mo rong", "addon", "mo rong"
        ]
        price_keywords = ["gia", "phi", "bao nhieu", "tinh phi", "chi phi", "cuoc"]
        
        if any(k in q for k in addon_keywords):
            content_type = "addon"
        elif any(k in q for k in price_keywords):
            content_type = "price"
        
        logger.debug(f"Parsed query: service={service}, term={term}, storage={storage}, content_type={content_type}")
        
        return service, term, storage, content_type
    
    @staticmethod
    def is_config_question(question: str) -> bool:
        """
        Xác định xem người dùng đang hỏi về cấu hình kỹ thuật.

        Returns:
            bool: True nếu liên quan CPU/RAM/core/specs
        """
        config_keywords = [
            "cpu", "core", "cores", "ram", "ram bao nhiêu", "bộ nhớ",
            "cpu bao nhiêu", "core bao nhiêu", "số nhân", "số core",
            "thông số kỹ thuật", "cấu hình"
        ]
        
        question_lower = question.lower()
        return any(kw in question_lower for kw in config_keywords)

class FAQMatcher:
    """Tìm câu trả lời FAQ dựa trên fuzzy matching + caching."""
    
    @staticmethod
    async def find_faq_answer(
        question: str, 
        threshold: int = Config.FAQ_SIMILARITY_THRESHOLD,
        min_question_length: int = 3
    ) -> Optional[str]:
        """
        Tìm câu trả lời FAQ theo 3 bước:
            1. Check cache
            2. Keyword matching subset
            3. Fuzzy matching toàn bộ danh sách FAQ

        Args:
            question: câu người dùng
            threshold: ngưỡng fuzzy match tối thiểu (mặc định 85-90)
            min_question_length: độ dài tối thiểu để xử lý

        Returns:
            str | None: câu trả lời FAQ nếu tìm thấy
        """
        cached_answer = await cache_manager.get_faq_answer(question)
        if cached_answer is not None:
            logger.debug(f"Returning cached FAQ answer for: {question[:50]}...")
            return cached_answer
        
        question_norm = TextProcessor.normalize_text(question)
        if len(question_norm) < min_question_length:
            return None
        
        faq_data = get_faq_data()
        if not faq_data:
            logger.warning("No FAQ data available")
            return None
        
        # Step 1: Keyword matching
        matched_indexes = []
        for i, faq in enumerate(faq_data):
            keywords = faq.get("keywords", [])
            for kw in keywords:
                kw_norm = TextProcessor.normalize_text(kw)
                if kw_norm in question_norm:
                    matched_indexes.append(i)
                    break
        
        # Step 2: Fuzzy matching on keyword-matched subset
        if matched_indexes:
            subset_questions = [
                TextProcessor.normalize_text(faq_data[i]["question"]) 
                for i in matched_indexes
            ]
            match = process.extractOne(
                question_norm,
                subset_questions,
                scorer=fuzz.token_set_ratio
            )
            if match:
                matched_question, score, idx_in_subset = match
                idx = matched_indexes[idx_in_subset]
                logger.info(f"FAQ keyword matched: '{matched_question}' (score={score})")
                if score >= threshold:
                    answer = faq_data[idx]["answer"]
                    # Cache the result
                    await cache_manager.set_faq_answer(question, answer)
                    return answer
            return None
        
        # Step 3: Fallback fuzzy matching on all FAQs
        questions_norm = [TextProcessor.normalize_text(item["question"]) for item in faq_data]
        match = process.extractOne(
            question_norm,
            questions_norm,
            scorer=fuzz.token_set_ratio
        )
        if match:
            matched_question, score, idx = match
            logger.info(f"FAQ fallback matched: '{matched_question}' (score={score})")
            if score >= threshold:
                answer = faq_data[idx]["answer"]
                # Cache the result
                await cache_manager.set_faq_answer(question, answer)
                return answer
        
        return None

class AddonProcessor:
    """Xử lý các câu hỏi liên quan đến addon như CPU/RAM/IP/Backup."""
    
    @staticmethod
    def check_for_addon_prices(contexts: List[str]) -> Optional[str]:
        """
        Tìm ngữ cảnh chứa thông tin giá addon
        
        Args:
            contexts: List of context strings
        
        Returns:
            Context with addon pricing or None
        """
        addon_keywords = [
            "cấu hình mua thêm", "cpu", "ram", "ssd", "hdd", 
            "backup", "ip public", "ip", "phí bổ sung"
        ]
        
        for ctx in contexts:
            if any(keyword in ctx.lower() for keyword in addon_keywords):
                return ctx.strip()
        return None
    
    @staticmethod
    def infer_missing_addons(question: str, context_texts: List[str]) -> Optional[str]:
        """
        Suy luận giá addon từ context khi người dùng hỏi nhưng search không trả về đủ thông tin.

        Args:
            question: câu hỏi người dùng
            context_texts: danh sách context thu được từ RAG

        Returns:
            câu trả lời về addon hoặc None
        """
        normalized_q = TextProcessor.normalize_text(question)
        main_context = " ".join(context_texts).lower()
        addon_context = AddonProcessor.check_for_addon_prices(context_texts)
        
        if not addon_context:
            return None
        
        addon_items = get_addon_items()
        result_lines = []
        
        for keyword, display_name in addon_items.items():
            if keyword in normalized_q and keyword not in main_context:
                pattern = re.compile(rf"{display_name}.*?(\d[\d\.]*)", re.IGNORECASE)
                match = pattern.search(addon_context)
                
                if match:
                    price = match.group(1)
                    result_lines.append(
                        f"Giá các gói Cloud Server hiện nay đều chưa bao gồm chi phí **{display_name}** ạ.\n\n"
                        f"Anh/chị có thể đăng ký thêm khi cần sử dụng với mức phí là **{price} VNĐ/tháng** "
                        f"(chưa gồm VAT).\n"
                    )
                else:
                    result_lines.append(
                        f"Giá gói Cloud Server hiện nay chưa bao gồm chi phí **{display_name}** ạ.\n\n"
                    )
        
        if result_lines:
            return "\n".join(result_lines)
        return None
    
    @staticmethod
    def detect_storage_type(text: str) -> Optional[str]:
        """
        Phát hiện loại ổ cứng trong đoạn text.

        Args:
            text: nội dung cần phân tích

        Returns:
            'ssd' | 'hdd' | None
        """
        text = text.lower()
        if "ssd" in text:
            return "ssd"
        elif "hdd" in text:
            return "hdd"
        return None