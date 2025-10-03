import os
import time
import random
from openai import OpenAI
from dotenv import load_dotenv
import google.generativeai as genai
from dotenv import load_dotenv
import logging
from processor.token_config import MAX_TOTAL_TOKENS, MAX_OUTPUT_TOKENS, BUFFER_TOKENS, MAX_INPUT_TOKENS, count_tokens

load_dotenv()
logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_BASE = os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1")
GROQ_MODEL_FORMAT = os.getenv("GROQ_MODEL_FORMAT", "llama-3.3-70b-versatile")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class LLMFormatter:
    def __init__(self, provider: str = "groq"):
        self.provider = provider.lower()
        if self.provider == "groq":
            self.client = OpenAI(
                api_key = GROQ_API_KEY,
                base_url = GROQ_API_BASE,
                timeout = 30
            )
            self.model = GROQ_MODEL_FORMAT
        elif self.provider == "gemini":
            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-pro-latest')
    def format_markdown(self, text: str) -> str:
        prompt = """
Bạn là chuyên gia Markdown, hãy chuẩn hóa, format lại markdown sau với các yêu cầu sau:
1. **Format bảng**:
   - Phát hiện và định dạng lại bảng, căn chỉnh cột rõ ràng, chủ ý bảng có các merge cells.
   - Kiểm tra nội dung từng hàng: nếu có dấu hiệu lệch cột hoặc sai cấu trúc, hãy chỉnh sửa lại cho đúng.
   - Xác nhận sự hợp lý bằng cách rà soát các hàng lặp cùng mẫu ít nhất 2 lần để đảm bảo nội dung đúng cột.
2. **Văn bản**:
   - Ghép lại các từ tiếng Việt bị tách rời không hợp lý. Ví dụ các từ như ("k ỳ" hay "d ịch")
3. **Giữ nguyên**:
   - Tuyệt đối không thay đổi số liệu, nội dung gốc.
   - Không thêm hoặc bớt nội dung ngoài việc format và ghép từ.
4. Chỉ cần xuất ra markdown đã format, tuyệt đối không thêm lời dẫn, giải thích hay bất kỳ lời bình luận nào khác.
Dưới đây là nội dung Markdown cần xử lý:
""" + text

        # Count tokens in prompt
        prompt_tokens = count_tokens(prompt)
        logger.info(f"LLM Formatter - Prompt tokens: {prompt_tokens}")
        
        # Check if input exceeds maximum allowed tokens
        if prompt_tokens > MAX_INPUT_TOKENS:
            logger.warning(f"Input prompt ({prompt_tokens} tokens) exceeds maximum allowed input tokens ({MAX_INPUT_TOKENS}). This may cause API errors.")

        max_retries = 3
        base_delay = 2.0  # Base delay for exponential backoff  
        request_delay = 3.0  # Delay between requests to avoid rate limiting
        
        for attempt in range(max_retries + 1):
            try:
                # Add delay between requests to avoid rate limiting
                if attempt > 0:  # No delay on first attempt
                    time.sleep(request_delay)
                
                if self.provider == "groq":
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.0,
                        max_tokens=MAX_OUTPUT_TOKENS
                    )
                    output_text = response.choices[0].message.content.strip()
                    
                    # Count tokens in output and log
                    output_tokens = count_tokens(output_text)
                    logger.info(f"LLM Formatter - Output tokens: {output_tokens}")
                    
                    # Check if output is near token limit
                    if output_tokens > MAX_OUTPUT_TOKENS - BUFFER_TOKENS:
                        logger.warning(f"Output tokens ({output_tokens}) are close to maximum allowed output tokens ({MAX_OUTPUT_TOKENS}). Output may be truncated.")
                    
                    return output_text
                
                elif self.provider == "gemini":
                    response = self.model.generate_content(prompt)
                    output_text = response.text.strip()
                    
                    # Count tokens in output and log
                    output_tokens = count_tokens(output_text)
                    logger.info(f"LLM Formatter - Output tokens: {output_tokens}")
                    
                    # Check if output is near token limit
                    if output_tokens > MAX_OUTPUT_TOKENS - BUFFER_TOKENS:
                        logger.warning(f"Output tokens ({output_tokens}) are close to maximum allowed output tokens ({MAX_OUTPUT_TOKENS}). Output may be truncated.")
                    
                    return output_text
                    
            except Exception as e:
                error_type = type(e).__name__
                
                # Check if it's a retryable error
                is_retryable = (
                    "timeout" in str(e).lower() or
                    "429" in str(e) or  # Rate limit
                    "rate" in str(e).lower() or
                    "connection" in str(e).lower() or
                    "network" in str(e).lower() or
                    "503" in str(e) or  # Service unavailable
                    "502" in str(e) or  # Bad gateway
                    "500" in str(e)     # Internal server error
                )
                
                if attempt < max_retries and is_retryable:
                    # Calculate exponential backoff with jitter
                    backoff_delay = (base_delay * (2 ** attempt)) + random.uniform(0, 0.5)
                    logger.warning(f"LLM formatting attempt {attempt + 1} failed ({self.provider}): {error_type} - {e}")
                    logger.info(f"Retrying in {backoff_delay:.2f} seconds... (attempt {attempt + 2}/{max_retries + 1})")
                    time.sleep(backoff_delay)
                    continue
                else:
                    # Final failure or non-retryable error
                    if attempt == max_retries:
                        logger.error(f"LLM formatting failed after {max_retries + 1} attempts ({self.provider}): {error_type} - {e}")
                    else:
                        logger.error(f"LLM formatting failed with non-retryable error ({self.provider}): {error_type} - {e}")
                    logger.info("Fallback: returning original content without LLM formatting")
                    return text  # Return original text as fallback
        
        return text