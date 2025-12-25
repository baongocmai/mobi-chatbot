import logging
from pathlib import Path
from processor.token_config import MAX_INPUT_TOKENS, get_tokenizer, count_tokens
from processor.llm_formatter import LLMFormatter

# Define project root
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler("formatter_pipeline.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def split_text_by_token(text: str, max_tokens: int = MAX_INPUT_TOKENS) -> list:
    """Chia nhỏ văn bản theo token limit"""
    lines = text.split('\n')
    chunks = []
    current_chunk = ""
    tokenizer = get_tokenizer()

    for line in lines:
        test_chunk = current_chunk + "\n" + line if current_chunk else line
        if tokenizer:
            token_count = len(tokenizer.encode(test_chunk, add_special_tokens=True))
        else:
            token_count = count_tokens(test_chunk)

        if token_count > max_tokens:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = line
        else:
            current_chunk = test_chunk

    if current_chunk:
        chunks.append(current_chunk)
    return chunks


def format_all_markdown(input_dir: Path, output_dir: Path, provider: str = "groq"):
    formatter = LLMFormatter(provider)
    output_dir.mkdir(parents=True, exist_ok=True)

    md_files = list(input_dir.glob("*.md"))
    logger.info(f"Tìm thấy {len(md_files)} file markdown trong thư mục {input_dir}")

    for md_file in md_files:
        logger.info(f"--- Bắt đầu format file: {md_file.name} ---")
        raw_content = md_file.read_text(encoding="utf-8")
        max_tokens_per_part = 9000 if provider == "groq" else MAX_INPUT_TOKENS
        parts = split_text_by_token(raw_content, max_tokens=max_tokens_per_part)

        formatted_parts = []
        for idx, part in enumerate(parts):
            logger.info(f"Format phần {idx+1}/{len(parts)} của {md_file.name}")
            formatted_part = formatter.format_markdown(part)
            formatted_parts.append(formatted_part)

        formatted_content = "\n\n".join(formatted_parts)

        output_path = output_dir / md_file.name
        output_path.write_text(formatted_content, encoding="utf-8")
        logger.info(f"Đã lưu file đã format: {output_path}")

if __name__ == "__main__":
    import sys
    
    output_dir = PROJECT_ROOT / "data" / "markdown/formatted"
    
    # Check if single file argument provided
    if len(sys.argv) > 1:
        # Process single file
        md_file = Path(sys.argv[1])
        if not md_file.exists():
            logger.error(f"File not found: {md_file}")
            sys.exit(1)
        
        logger.info(f"Processing single file: {md_file}")
        format_single_markdown(md_file, output_dir, provider="groq")
    else:
        # Process entire folder
        input_dir = PROJECT_ROOT / "data" / "markdown/cleaned"
        logger.info("=== Bắt đầu quá trình format markdown ===")
        format_all_markdown(input_dir, output_dir, provider="groq")
        logger.info("=== Kết thúc quá trình format markdown ===")