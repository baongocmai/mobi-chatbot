"""
Utility functions cho keyword extraction và stopwords filtering.
"""
import re
import unicodedata
from pathlib import Path
from typing import List, Set
from logger import get_logger

logger = get_logger("keywords")

# Cache stopwords để không phải load lại nhiều lần
_STOPWORDS_CACHE: Set[str] = None


def load_stopwords() -> Set[str]:
    """
    Load Vietnamese stopwords từ file.
    Cache kết quả để tránh đọc file nhiều lần.
    
    Returns:
        Set of stopwords (lowercase, normalized)
    """
    global _STOPWORDS_CACHE
    
    if _STOPWORDS_CACHE is not None:
        return _STOPWORDS_CACHE
    
    try:
        stopwords_file = Path(__file__).parent / "vietnamese-stopwords.txt"
        
        if not stopwords_file.exists():
            logger.warning(f"Stopwords file not found: {stopwords_file}")
            return set()
        
        with open(stopwords_file, 'r', encoding='utf-8') as f:
            stopwords = set()
            for line in f:
                line = line.strip()
                # Bỏ qua comment và dòng trống
                if line and not line.startswith('#'):
                    # Normalize và lowercase
                    word = unicodedata.normalize("NFC", line).lower()
                    stopwords.add(word)
        
        _STOPWORDS_CACHE = stopwords
        logger.info(f"Loaded {len(stopwords)} Vietnamese stopwords")
        return stopwords
        
    except Exception as e:
        logger.error(f"Error loading stopwords: {e}")
        return set()


def extract_keywords(text: str, min_length: int = 2) -> List[str]:
    """
    Trích xuất keywords từ text query:
    1. Normalize unicode (NFC)
    2. Lowercase
    3. Tách từ (giữ tiếng Việt có dấu, chữ số)
    4. Lọc stopwords
    5. Lọc số thuần túy
    6. Lọc từ quá ngắn
    7. Deduplicate
    
    Args:
        text: Input text query
        min_length: Độ dài tối thiểu của keyword (default: 2)
        
    Returns:
        List of keywords (lowercase, normalized, no stopwords)
    """
    if not text or not text.strip():
        return []
    
    # 1. Normalize unicode + lowercase
    normalized = unicodedata.normalize("NFC", text).lower()
    
    # 2. Tách từ - giữ chữ tiếng Việt có dấu và số
    # Pattern: chữ (a-z + tiếng Việt) hoặc số
    tokens = re.findall(
        r"[0-9a-zàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệ"
        r"ìíỉĩịòóỏõọôồốổỗộơờớởỡợ"
        r"ùúủũụưừứửữựỳýỷỹỵđ]+",
        normalized
    )
    
    # 3. Load stopwords
    stopwords = load_stopwords()
    
    # 4. Filter và deduplicate
    keywords = []
    seen = set()
    
    for token in tokens:
        # Bỏ qua stopwords
        if token in stopwords:
            continue
        
        # Bỏ qua số thuần túy
        if token.isdigit():
            continue
        
        # Bỏ qua từ quá ngắn
        if len(token) < min_length:
            continue
        
        # Deduplicate
        if token in seen:
            continue
        
        seen.add(token)
        keywords.append(token)
    
    return keywords


def format_keywords_for_search(keywords: List[str]) -> str:
    """
    Format keywords thành query string cho Weaviate BM25.
    
    Args:
        keywords: List of keywords
        
    Returns:
        Query string (space-separated)
    """
    return " ".join(keywords) if keywords else ""
