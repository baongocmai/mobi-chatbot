"""
Token configuration and utilities for LLM formatting
"""
import logging

logger = logging.getLogger(__name__)

# Token limits
MAX_TOTAL_TOKENS = 131072
MAX_OUTPUT_TOKENS = 32768
BUFFER_TOKENS = 800
MAX_INPUT_TOKENS = MAX_TOTAL_TOKENS - MAX_OUTPUT_TOKENS - BUFFER_TOKENS

def get_tokenizer():
    """Get tokenizer - simplified version that returns None (use estimation)"""
    # Simplified: always return None to use character estimation
    # This avoids all tokenizer loading issues
    return None

def count_tokens(text: str) -> int:
    """Count tokens in text using simple character estimation"""
    # Simple and reliable estimation
    # Most tokenizers: 1 token ≈ 3-4 characters for mixed content
    import re
    
    # Remove extra whitespace and normalize
    text = re.sub(r'\s+', ' ', text.strip())
    
    words = len(text.split())
    chars = len(text)
    
    # Conservative estimation that works well in practice
    estimated_tokens = max(
        chars // 3,  # Character-based estimation
        words,       # Word-based minimum
        chars // 6   # Conservative minimum
    )
    logger.debug(f"Token count estimated: chars={chars}, words={words}, estimated_tokens={estimated_tokens}")
    return estimated_tokens