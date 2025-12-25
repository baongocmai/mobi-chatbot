import os, io
import re
import sys
import json
import time
import random
import logging
import warnings
import numpy as np  # ADDED: For averaging embeddings
from pathlib import Path
from typing import List, Dict

# ADDED: Import MarkdownChunker for optimized chunking
_scripts_path = Path(__file__).parent / "scripts"
if str(_scripts_path) not in sys.path:
    sys.path.insert(0, str(_scripts_path))
try:
    from markdown_chunker import MarkdownChunker, ChunkMetadata
    MARKDOWN_CHUNKER_AVAILABLE = True
    print("✅ MarkdownChunker imported successfully")
except ImportError as e:
    print(f"⚠️  Warning: Could not import MarkdownChunker: {e}")
    print(f"   Searched in: {_scripts_path}")
    MARKDOWN_CHUNKER_AVAILABLE = False

import weaviate
from weaviate.config import AdditionalConfig, Timeout
from weaviate.classes.config import Configure, Property, DataType
import google.generativeai as genai  # RESTORED - using Google AI again

import unicodedata

# Suppress warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*ALTS.*")
logging.getLogger("absl").setLevel(logging.ERROR)

# Thiết lập đường dẫn động
PROJECT_ROOT = Path(__file__).parent
DATA_PATH = PROJECT_ROOT / "data"

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


from dotenv import load_dotenv
load_dotenv()  # Load biến môi trường từ file .env

genai.configure(api_key=os.getenv("GENAI_API_KEY"))
client = weaviate.connect_to_custom(
    http_host="localhost",
    http_port=8080,
    http_secure=False,
    grpc_host="localhost",
    grpc_port=50051,
    grpc_secure=False,
    additional_config=AdditionalConfig(timeout=Timeout(init=10))
)

# SCHEMA 
def ensure_schema():
    collections = client.collections.list_all()
    if "DocumentChunk" not in collections:
        from weaviate.classes.config import Tokenization
        client.collections.create(
            name="DocumentChunk",
            # Không cần vector_config cho manual embeddings
            properties=[
                Property(name="subIndex", data_type=DataType.TEXT),
                Property(name="contentType", data_type=DataType.TEXT),
                Property(name="fileName", data_type=DataType.TEXT),
                Property(name="chunkIndex", data_type=DataType.INT),
                Property(name="text", data_type=DataType.TEXT),
                # ADDED: Title/subtitle fields for keyword search optimization
                Property(name="title", data_type=DataType.TEXT),
                Property(name="sub_title", data_type=DataType.TEXT),
                Property(name="title_exact", data_type=DataType.TEXT, tokenization=Tokenization.FIELD),
                Property(name="sub_title_exact", data_type=DataType.TEXT, tokenization=Tokenization.FIELD),
                # Metadata fields
                Property(name="serviceType", data_type=DataType.TEXT),
                Property(name="term", data_type=DataType.TEXT),
                Property(name="storageType", data_type=DataType.TEXT),
                Property(name="cpu", data_type=DataType.TEXT),
                Property(name="ram", data_type=DataType.TEXT),
                Property(name="storage", data_type=DataType.TEXT),
                Property(name="ssd_1m", data_type=DataType.NUMBER),
                Property(name="ssd_6m", data_type=DataType.NUMBER),
                Property(name="ssd_12m", data_type=DataType.NUMBER),
                Property(name="hdd_1m", data_type=DataType.NUMBER),
                Property(name="hdd_6m", data_type=DataType.NUMBER),
                Property(name="hdd_12m", data_type=DataType.NUMBER),

            ]
        )

# XỬ LÝ TEXT 
def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def split_large_text_for_embedding(text: str, max_chars: int = 30000, chunk_size: int = 9000) -> List[str]:
    """
    Chia văn bản lớn thành các phần nhỏ hơn để embedding
    
    Args:
        text: Văn bản cần chia
        max_chars: Độ dài tối đa cho phép (30,000 ký tự)
        chunk_size: Kích thước mỗi chunk nhỏ (8,000-10,000 ký tự)
    
    Returns:
        List các chunk văn bản nhỏ hơn
    """
    if len(text) <= max_chars:
        return [text]
    
    print(f" Large text detected: {len(text)} chars > {max_chars}, splitting into chunks...")
    
    chunks = []
    # Chia theo câu để giữ nguyên ý nghĩa
    sentences = re.split(r'(?<=[.!?])\s+', text)
    current_chunk = ""
    
    for sentence in sentences:
        # Nếu thêm câu này vào chunk hiện tại mà vẫn < chunk_size
        if len(current_chunk + sentence) <= chunk_size:
            current_chunk += sentence + " "
        else:
            # Lưu chunk hiện tại và bắt đầu chunk mới
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            current_chunk = sentence + " "
    
    # Thêm chunk cuối cùng
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    print(f"Split into {len(chunks)} chunks (avg: {sum(len(c) for c in chunks) // len(chunks)} chars each)")
    return chunks

def create_embedding_with_chunking(text: str, max_retries=7, initial_delay=0.5) -> List[float]:
    """
    Tạo embedding với khả năng xử lý văn bản dài bằng cách chia nhỏ và lấy trung bình
    
    Args:
        text: Text to embed
        max_retries: Maximum number of retries
        initial_delay: Initial delay in seconds
    
    Returns:
        List of embeddings or None if failed
    """
    if not text or not text.strip():
        print("Skipping empty text")
        return None
    
    #ADDED: Kiểm tra độ dài và chia nhỏ nếu cần
    text_chunks = split_large_text_for_embedding(text)
    
    if len(text_chunks) == 1:
        # Văn bản nhỏ, xử lý bình thường
        return create_embedding_single(text, max_retries, initial_delay)
    else:
        # Văn bản lớn, xử lý từng phần và lấy trung bình
        return create_embedding_averaged(text_chunks, max_retries, initial_delay)

def create_embedding_averaged(text_chunks: List[str], max_retries=7, initial_delay=0.5) -> List[float]:
    """
    Tạo embedding cho nhiều chunks và lấy trung bình
    """
    all_embeddings = []
    successful_chunks = 0
    
    print(f"Processing {len(text_chunks)} chunks for averaged embedding...")
    
    for i, chunk in enumerate(text_chunks):
        print(f" Chunk {i+1}/{len(text_chunks)}: {len(chunk)} chars")
        embedding = create_embedding_single(chunk, max_retries, initial_delay)
        
        if embedding is not None:
            all_embeddings.append(embedding)
            successful_chunks += 1
        else:
            print(f" Failed to embed chunk {i+1}, continuing with others...")
    
    if not all_embeddings:
        print(f"  No chunks could be embedded successfully")
        return None
    
    if successful_chunks < len(text_chunks):
        print(f" Only {successful_chunks}/{len(text_chunks)} chunks embedded successfully")
    
    # Tính trung bình của tất cả embeddings
    averaged_embedding = np.mean(all_embeddings, axis=0).tolist()
    
    print(f" Averaged embedding: {len(averaged_embedding)}D from {successful_chunks} chunks")
    return averaged_embedding

def create_embedding_single(text: str, max_retries=7, initial_delay=0.5) -> List[float]:
    """
    Tạo embedding cho một đoạn văn bản đơn (hàm gốc được đổi tên)
    """
    for attempt in range(max_retries):
        try:
            attempt_start = time.time()
            
            # Optimized jitter and backoff strategy
            if attempt > 0:
                # Different backoff strategies based on error patterns
                jitter = random.uniform(0.05, 0.15)  # Reduced jitter for faster recovery
                wait_time = (initial_delay * (1.6 ** attempt)) + jitter  # Less aggressive than 2^n
                print(f"Retry {attempt}/{max_retries} - backoff {wait_time:.1f}s")
                time.sleep(wait_time)
            
            # Create embedding
            response = genai.embed_content(
                model="models/text-embedding-004",
                content=text,
                task_type="retrieval_document"
            )
            
            # Handle different response formats
            embedding = None
            if response and "embedding" in response:
                embedding = response["embedding"]
            elif hasattr(response, 'embedding'):
                embedding = response.embedding
            else:
                print(f"No embedding in response (attempt {attempt + 1})")
                continue
                
            attempt_time = time.time() - attempt_start
            print(f"Embedding: {len(embedding)}D in {attempt_time:.2f}s")
            return embedding
                
        except Exception as e:
            attempt_time = time.time() - attempt_start
            error_msg = str(e).lower()
            
            # Intelligent error categorization and handling
            if any(keyword in error_msg for keyword in ['quota', 'resource_exhausted', 'exceeded']):
                backoff = min(1.8 ** attempt + random.uniform(0, 0.3), 60)  # Quota errors get longer backoff
                print(f"Quota issue (attempt {attempt + 1}) - backoff {backoff:.1f}s")
                time.sleep(backoff)
            elif any(keyword in error_msg for keyword in ['rate limit', 'too many requests', '429']):
                backoff = min(1.5 ** attempt + random.uniform(0, 0.2), 30)  # Rate limits get medium backoff
                print(f"Rate limit (attempt {attempt + 1}) - backoff {backoff:.1f}s")
                time.sleep(backoff)
            elif any(keyword in error_msg for keyword in ['connection', 'network', 'timeout']):
                backoff = min(1.2 ** attempt, 15)  # Network issues get short backoff
                print(f"Network error (attempt {attempt + 1}) - backoff {backoff:.1f}s")
                time.sleep(backoff)
            elif 'invalid' in error_msg:
                print(f"Invalid input (attempt {attempt + 1}): {str(e)[:80]}")
                if attempt >= 2:  # Don't retry invalid input too many times
                    return None
                time.sleep(0.3)
            else:
                backoff = min(1.4 ** attempt + random.uniform(0, 0.2), 20)
                print(f"Unknown error (attempt {attempt + 1}): {str(e)[:60]} - backoff {backoff:.1f}s")
                time.sleep(backoff)
    
    print(f"Failed after {max_retries} attempts - skipping chunk")
    return None

# ADDED: Hàm wrapper để duy trì backward compatibility
def create_embedding(text: str, max_retries=7, initial_delay=0.5) -> List[float]:
    """
    Main embedding function với automatic chunking cho văn bản lớn
    
    Args:
        text: Text to embed
        max_retries: Maximum number of retries
        initial_delay: Initial delay in seconds
    
    Returns:
        List of embeddings or None if failed
        
    Features:
        - Tự động chia nhỏ văn bản > 30,000 ký tự
        - Lấy trung bình các embedding con
        - Intelligent retry với exponential backoff
        - Backward compatible với code hiện tại
    """
    return create_embedding_with_chunking(text, max_retries, initial_delay)


def save_vector(vec: List[float], meta: Dict):
    collection = client.collections.get("DocumentChunk")
    collection.data.insert(properties=meta, vector=vec)

# TRÍCH XUẤT METADATA
def extract_price_metadata_single(text: str) -> dict:
    meta = {}
    # FIXED: Safe int conversion để tránh ValueError nếu regex match nhưng không phải số
    try:
        if m := re.search(r"CPU[:：]?\s*(\d+)", text, re.IGNORECASE): 
            meta["cpu"] = int(m.group(1))
    except (ValueError, AttributeError):
        meta["cpu"] = 0
    
    try:
        if m := re.search(r"RAM[:：]?\s*(\d+)(?:\s*GB)?", text, re.IGNORECASE): 
            meta["ram"] = int(m.group(1))
    except (ValueError, AttributeError):
        meta["ram"] = 0
    
    try:
        if m := re.search(r"(Lưu trữ|Ổ cứng)[:：]?\s*(\d+)(?:\s*GB)?", text, re.IGNORECASE): 
            meta["storage"] = int(m.group(2))
    except (ValueError, AttributeError):
        meta["storage"] = 0
    
    return meta

def split_large_block(text: str, max_size: int = 1500, max_bytes: int = 35000) -> List[str]:
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks = []
    chunk = ""

    for sentence in sentences:
        if len((chunk + sentence).encode("utf-8")) <= max_bytes and len(chunk) + len(sentence) < max_size:
            chunk += sentence + " "
        else:
            if chunk:
                chunks.append(chunk.strip())
            if len(sentence.encode("utf-8")) > max_bytes:
                words = sentence.split()
                sub_chunk = ""
                for word in words:
                    if len((sub_chunk + word).encode("utf-8")) > max_bytes:
                        chunks.append(sub_chunk.strip())
                        sub_chunk = word + " "
                    else:
                        sub_chunk += word + " "
                if sub_chunk:
                    chunks.append(sub_chunk.strip())
            else:
                chunk = sentence + " "
    if chunk:
        chunks.append(chunk.strip())

    return chunks

def chunk_text(text: str, max_words=600, overlap=150, max_chars=35000) -> List[str]:
    lines = text.split('\n') if '\n' in text else [text]
    chunks, current_chunk = [], []
    cur_words, cur_chars = 0, 0

    def finalize_chunk(chunk_lines):
        chunk = '\n'.join(chunk_lines).strip()
        if chunk:
            encoded_size = len(chunk.encode("utf-8"))
            if encoded_size <= max_chars:
                return [chunk]
            else:
                return split_large_block(chunk, max_size=1500, max_bytes=max_chars)
        return []

    for line in lines:
        words = line.split()
        line_chars = len(line) + 1
        if cur_words + len(words) <= max_words and cur_chars + line_chars <= max_chars:
            current_chunk.append(line)
            cur_words += len(words)
            cur_chars += line_chars
        else:
            chunks.extend(finalize_chunk(current_chunk))
            overlap_chunk = []
            words_keep, chars_keep = 0, 0
            for l in reversed(current_chunk):
                words_keep += len(l.split())
                chars_keep += len(l) + 1
                overlap_chunk.insert(0, l)
                if words_keep >= overlap or chars_keep >= max_chars:
                    break
            current_chunk = overlap_chunk + [line]
            cur_words = sum(len(l.split()) for l in current_chunk)
            cur_chars = sum(len(l) + 1 for l in current_chunk)

    if current_chunk:
        chunks.extend(finalize_chunk(current_chunk))
    return chunks

def split_if_needed(text: str, max_bytes: int = 35000) -> List[str]:
    if len(text.encode("utf-8")) <= max_bytes:
        return [text]
    return chunk_text(text, max_words=300, overlap=50, max_chars=max_bytes)
def safe_create_embeddings_and_save_enhanced(
    text_block: str, 
    file_name: str, 
    chunk_index: int, 
    content_type: str = "faq",
    title: str = "",
    sub_title: str = "",
    title_exact: str = "",
    sub_title_exact: str = ""
) -> bool:
    """
    Enhanced version with title/subtitle support for keyword search optimization
    FIXED: Sử dụng save_vector thống nhất thay vì DataObject để tránh schema conflict
    """
    try:
        # Create embedding
        embedding = create_embedding(text_block)
        
        if embedding is None:
            return False
        
        # Build metadata with title/subtitle fields
        meta = {
            "text": text_block,
            "fileName": file_name,
            "chunkIndex": chunk_index,
            "contentType": content_type,
            "subIndex": "0",
            # NEW: Title/subtitle for keyword search
            "title": title or "Untitled",
            "sub_title": sub_title or "",
            "title_exact": title_exact or title or "Untitled",
            "sub_title_exact": sub_title_exact or sub_title or ""
        }
        
        save_vector(embedding, meta)
        print(f"Saved chunk {chunk_index} to Weaviate successfully")
        return True
        
    except Exception as e:
        print(f"Error processing chunk {chunk_index}: {e}")
        return False

import re

def safe_create_embeddings_and_save(text_block: str, file_name: str, chunk_index: int, content_type="price"):
    if content_type == "price":
        # Regex lấy: CLOUD X | CPU | RAM | STORAGE | SSD 1M | SSD 6M | SSD 12M | HDD 1M | HDD 6M | HDD 12M
        cloud_blocks = re.findall(
            r"(CLOUD\s*\d+.*?)\|\s*(\d+\s*Core).*?(\d+\s*GB).*?(?:Lưu trữ|Luu tru|Ổ cứng).*?(\d+\s*GB)\s*\|"
            r"\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)",
            text_block,
            flags=re.DOTALL | re.IGNORECASE
        )

        for i, (g_name, cpu, ram, storage,
                ssd_1m, ssd_6m, ssd_12m,
                hdd_1m, hdd_6m, hdd_12m) in enumerate(cloud_blocks):
            line = f"{g_name.strip()} | CPU: {cpu.strip()} | RAM: {ram.strip()} | Lưu trữ: {storage.strip()}"
            try:
                print(f"Đang xử lý dòng cấu hình: {line}")
                vec = create_embedding(line)
                
                if vec is None:
                    print(f"Skipping chunk due to embedding failure")
                    continue
                    
                meta = {
                    "fileName": file_name,
                    "chunkIndex": chunk_index,
                    "subIndex": str(i),
                    "text": line.strip(),
                    "contentType": "price",
                    "cpu": re.sub(r"[^\d]", "", cpu),
                    "ram": re.sub(r"[^\d]", "", ram),
                    "storage": re.sub(r"[^\d]", "", storage),
                    # FIXED: Convert string to float để match schema NUMBER
                    "ssd_1m": float(ssd_1m.strip()) if ssd_1m.strip().replace('.', '').isdigit() else 0.0,
                    "ssd_6m": float(ssd_6m.strip()) if ssd_6m.strip().replace('.', '').isdigit() else 0.0,
                    "ssd_12m": float(ssd_12m.strip()) if ssd_12m.strip().replace('.', '').isdigit() else 0.0,
                    # Giá HDD
                    "hdd_1m": float(hdd_1m.strip()) if hdd_1m.strip().replace('.', '').isdigit() else 0.0,
                    "hdd_6m": float(hdd_6m.strip()) if hdd_6m.strip().replace('.', '').isdigit() else 0.0,
                    "hdd_12m": float(hdd_12m.strip()) if hdd_12m.strip().replace('.', '').isdigit() else 0.0
                }
                save_vector(vec, meta)
                print(f"Saved PRICE sub-block {chunk_index}.{i} in file {file_name}")
            except Exception as e:
                print(f"Lỗi khi embedding dòng: {line.strip()} → {e}")
                # Sleep để tránh spam API
                time.sleep(0.5)
        return  # Ngăn không cho xử lý phần default

    # Mặc định xử lý các nội dung không phải 'price'
    sub_blocks = split_if_needed(text_block)
    final_chunks = []
    for sb in sub_blocks:
        if len(sb.encode("utf-8")) <= 35000:
            final_chunks.append(sb)
        else:
            final_chunks.extend(split_if_needed(sb))

    for sub_index, sub_block in enumerate(final_chunks):
        if not sub_block.strip():
            continue
        try:
            vec = create_embedding(sub_block)
            
            if vec is None:
                print(f"Skipping chunk {chunk_index}.{sub_index} due to embedding failure")
                continue
                
            raw_meta = extract_price_metadata_single(sub_block) if content_type == "price" else {}
            meta = {
                "fileName": file_name,
                "chunkIndex": chunk_index,
                "subIndex": str(sub_index),
                "text": sub_block,
                "contentType": content_type,
                **{k: str(v) for k, v in raw_meta.items()}
            }
            save_vector(vec, meta)
            print(f"Saved {content_type.upper()} sub-block {chunk_index}.{sub_index} in file {file_name}")
        except Exception as e:
            print(f"Error embedding {content_type} sub-block {chunk_index}.{sub_index} in file {file_name}: {e}")
            # Sleep để tránh spam API
            time.sleep(0.5)

def process_markdown_file(file_path: Path) -> List[Dict]:
    """
    Process markdown file with optimized chunking strategy
    Uses MarkdownChunker if available, falls back to legacy method
    """
    print(f"Đang xử lý file: {file_path.name}")
    
    if MARKDOWN_CHUNKER_AVAILABLE:
        # Use new MarkdownChunker with title/subtitle extraction
        chunker = MarkdownChunker(max_tokens=450, split_table_mode="auto")
        chunk_metadata_list = chunker.chunk_file(file_path)
        
        # Convert ChunkMetadata to dict format for compatibility
        chunks = []
        for chunk_meta in chunk_metadata_list:
            chunks.append({
                "chunk_id": chunk_meta.chunk_id,
                "heading": chunk_meta.title,  # Legacy compatibility
                "content": chunk_meta.raw_content,
                # NEW: Title/subtitle fields for keyword search
                "title": chunk_meta.title,
                "sub_title": chunk_meta.sub_title,
                "title_exact": chunk_meta.title_exact,
                "sub_title_exact": chunk_meta.sub_title_exact,
                "chunk_type": chunk_meta.chunk_type,
                "token_count": chunk_meta.token_count
            })
            print(f"  Chunk: {chunk_meta.title} / {chunk_meta.sub_title} ({chunk_meta.token_count} tokens)")
        
        return chunks
    
    else:
        # Legacy chunking method
        chunks = []
        current_heading = "Untitled"
        current_chunk = []
        heading_level = 0
        chunk_id_base = normalize_text(file_path.stem)

        with file_path.open("r", encoding="utf-8") as f:
            for line in f:
                heading_match = re.match(r"^(#{1,6})\s+(.*)", line)
                if heading_match:
                    if current_chunk:
                        chunk_text = "\n".join(current_chunk).strip()
                        print(f"Heading: {current_heading} - Dài {len(chunk_text)} ký tự")
                        chunks.append({
                            "chunk_id": f"{chunk_id_base}_{normalize_text(current_heading)}",
                            "heading": current_heading,
                            "content": chunk_text,
                            # Default values for new fields
                            "title": current_heading,
                            "sub_title": "",
                            "title_exact": current_heading,
                            "sub_title_exact": "",
                            "chunk_type": "text",
                            "token_count": len(chunk_text) // 4
                        })
                        current_chunk = []

                    heading_level = len(heading_match.group(1))
                    current_heading = heading_match.group(2).strip()
                elif line.strip() != "":
                    current_chunk.append(line.strip())

            if current_chunk:
                chunk_text = "\n".join(current_chunk).strip()
                print(f"Heading CUỐI: {current_heading} - Dài {len(chunk_text)} ký tự")
                chunks.append({
                    "chunk_id": f"{chunk_id_base}_{normalize_text(current_heading)}",
                    "heading": current_heading,
                    "content": chunk_text,
                    "title": current_heading,
                    "sub_title": "",
                    "title_exact": current_heading,
                    "sub_title_exact": "",
                    "chunk_type": "text",
                    "token_count": len(chunk_text) // 4
                })

        return chunks

def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("utf-8").lower()
    text = re.sub(r"[^\w\s]", "", text)
    return text.strip()

def extract_cloud_package_chunks(text: str) -> List[Dict]:
    pattern = re.compile(r"(CLOUD\s*\d+.*?)((?=\nCLOUD\s*\d+)|\Z)", re.DOTALL | re.IGNORECASE)
    matches = pattern.findall(text)

    results = []
    for idx, (block, _) in enumerate(matches):
        block_clean = block.strip()
        if not block_clean:
            continue

        # Xác định tên gói
        match_name = re.search(r"CLOUD\s*\d+", block_clean, re.IGNORECASE)
        name = match_name.group(0).strip() if match_name else f"cloud_{idx+1}"

        results.append({
            "chunk_id": f"banggia_{normalize_text(name)}",
            "heading": name,
            "content": block_clean
        })
    return results
def estimate_chunks(folder: Path) -> int:
    """Estimate total chunks before processing"""
    total_chunks = 0
    
    for file in folder.iterdir():
        if file.suffix.lower() == ".md":
            with file.open("r", encoding="utf-8") as f:
                content = f.read()
            
            # Count headings to estimate chunks
            headings = len([line for line in content.split('\n') if line.strip().startswith('#')])
            # If no headings, treat as 1 chunk
            file_chunk_count = max(1, headings)
            total_chunks += file_chunk_count
            print(f"{file.name}: ~{file_chunk_count} chunks")
    
    return total_chunks

def process_single_markdown_file(file_path: Path):
    """Process a single markdown file and index to Weaviate"""
    if not file_path.exists():
        print(f"File not found: {file_path}")
        return False
    
    print(f"\n{'='*80}")
    print(f"INDEXING FILE: {file_path.name}")
    print(f"{'='*80}")
    
    ensure_schema()
    
    chunks = process_markdown_file(file_path)
    total_chunks = len(chunks)
    success_count = 0
    failure_count = 0
    
    print(f"Found {total_chunks} chunks in {file_path.name}")
    
    for idx, chunk in enumerate(chunks):
        text = chunk["content"]
        content_type = "price" if "cloud" in chunk["heading"].lower() else "faq"
        
        print(f" [{idx+1}/{total_chunks}] Processing: {chunk['heading'][:60]}...")
        
        success = safe_create_embeddings_and_save_enhanced(
            text_block=text,
            file_name=file_path.name,
            chunk_index=idx,
            content_type=content_type,
            # NEW: Pass title/subtitle for keyword search
            title=chunk.get("title", ""),
            sub_title=chunk.get("sub_title", ""),
            title_exact=chunk.get("title_exact", ""),
            sub_title_exact=chunk.get("sub_title_exact", "")
        )
        
        if success:
            success_count += 1
            print(f"  ✅ Success | Total: {success_count}/{total_chunks}")
        else:
            failure_count += 1
            print(f"  ❌ Failed | Failures: {failure_count}")
        
        time.sleep(0.3)  # Rate limiting
    
    success_rate = success_count / total_chunks * 100 if total_chunks > 0 else 0
    print(f"\n{'='*80}")
    print(f"FILE PROCESSING COMPLETE")
    print(f"{'='*80}")
    print(f"Success: {success_count}/{total_chunks} ({success_rate:.1f}%)")
    print(f"Failed: {failure_count}")
    print(f"{'='*80}\n")
    
    return success_count > 0


def process_all_markdown(folder: Path):
    # Estimate total chunks first
    print("Estimating total chunks...")
    estimated_chunks = estimate_chunks(folder)
    
    print(f"\nESTIMATION:")
    print(f"  Total chunks: {estimated_chunks}")
    print(f"  UNLIMITED MODE - Processing all chunks with intelligent retry")
    
    if "DocumentChunk" in client.collections.list_all():
        print("\nĐang xóa toàn bộ dữ liệu cũ trong class DocumentChunk...")
        client.collections.delete("DocumentChunk")
    ensure_schema()
    
    total_chunks_processed = 0
    consecutive_failures = 0
    total_failures = 0
    base_delay = 0.3  # Optimized base delay
    start_time = time.time()
    
    # Logging và tracking
    print(f"Starting processing at {time.strftime('%H:%M:%S')}")
    print(f"Intelligent retry with exponential backoff enabled")
    
    try:
        for file_idx, file in enumerate(folder.iterdir()):
            if file.suffix.lower() == ".md":
                file_start = time.time()
                print(f"\n[{file_idx+1}] Processing file: {file.name}")
                chunks = process_markdown_file(file)
                
                file_chunks = len(chunks)
                file_success = 0
                file_failures = 0
                
                print(f"Found {file_chunks} chunks in {file.name}")

                for idx, chunk in enumerate(chunks):
                    chunk_start = time.time()
                    text = chunk["content"]
                    content_type = "price" if "cloud" in chunk["heading"].lower() else "faq"
                    
                    print(f" [{idx+1}/{file_chunks}] Processing: {chunk['heading'][:60]}...")
                    
                    # Attempt to process with enhanced retry
                    success = safe_create_embeddings_and_save_enhanced(
                        text_block=text,
                        file_name=file.name,
                        chunk_index=idx,
                        content_type=content_type,
                        # NEW: Pass title/subtitle for keyword search
                        title=chunk.get("title", ""),
                        sub_title=chunk.get("sub_title", ""),
                        title_exact=chunk.get("title_exact", ""),
                        sub_title_exact=chunk.get("sub_title_exact", "")
                    )
                    
                    chunk_time = time.time() - chunk_start
                    
                    if success:
                        total_chunks_processed += 1
                        file_success += 1
                        consecutive_failures = 0  # Reset failure counter
                        
                        # Dynamic delay optimization
                        time.sleep(base_delay)
                        print(f"Success in {chunk_time:.2f}s | Total: {total_chunks_processed}")
                    else:
                        consecutive_failures += 1
                        total_failures += 1
                        file_failures += 1
                        
                        print(f"Failed in {chunk_time:.2f}s | Consecutive: {consecutive_failures} | Total failures: {total_failures}")
                        
                        # Intelligent exponential backoff
                        if consecutive_failures >= 2:
                            backoff_time = min(base_delay * (1.5 ** consecutive_failures), 60)  # Max 1 minute
                            print(f"Backoff: {backoff_time:.1f}s (consecutive failures: {consecutive_failures})")
                            time.sleep(backoff_time)
                            
                            # Log pattern analysis for optimization
                            if consecutive_failures >= 5:
                                failure_rate = total_failures / (total_chunks_processed + total_failures) * 100
                                print(f" Pattern Analysis: {failure_rate:.1f}% failure rate")
                                
                                if consecutive_failures >= 8:
                                    print(f" High consecutive failures detected - possible quota/API issue")
                                    print(f" Consider checking API quota or trying again later")
                                    # Continue processing instead of stopping
                                    time.sleep(30)  # Longer backoff
                        else:
                            # Short delay for occasional failures
                            time.sleep(base_delay * 1.5)
                
                file_time = time.time() - file_start
                file_rate = file_success / file_chunks * 100 if file_chunks > 0 else 0
                
                print(f"  File completed: {file.name}")
                print(f"  Stats: {file_success}/{file_chunks} success ({file_rate:.1f}%) in {file_time:.1f}s")
        
        total_time = time.time() - start_time
        success_rate = total_chunks_processed / (total_chunks_processed + total_failures) * 100 if (total_chunks_processed + total_failures) > 0 else 0
        
        print(f"\nPROCESSING COMPLETED!")
        print(f"FINAL STATS:")
        print(f"Successfully processed: {total_chunks_processed} chunks")
        print(f"Total failures: {total_failures}")
        print(f"Success rate: {success_rate:.1f}%")
        print(f"Total time: {total_time/60:.1f} minutes")
        print(f"Avg speed: {total_chunks_processed/(total_time/60):.1f} chunks/min")
        
    except KeyboardInterrupt:
        total_time = time.time() - start_time
        print(f"\nProcess interrupted by user after {total_time/60:.1f} minutes")
        print(f"Progress: {total_chunks_processed} chunks processed, {total_failures} failures")
    except Exception as e:
        total_time = time.time() - start_time
        print(f"Unexpected error after {total_time/60:.1f} minutes: {e}")
        print(f"Progress: {total_chunks_processed} chunks processed, {total_failures} failures")
    
    finally:
        # FIXED: Safe client close để tránh lỗi nếu connection đã đóng
        try:
            if client and hasattr(client, 'close'):
                client.close()
                print("Connection closed safely")
        except Exception as close_error:
            print(f"Warning: Could not close client properly: {close_error}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "process":
        input_dir = DATA_PATH / "markdown" / "formatted"
        process_all_markdown(input_dir)
    elif len(sys.argv) > 1 and sys.argv[1] == "unlimited":
        print("UNLIMITED MODE - Processing all chunks with enhanced retry")
        input_dir = DATA_PATH / "markdown" / "formatted"
        process_all_markdown(input_dir)
    elif len(sys.argv) > 1 and sys.argv[1] == "file":
        # Index single file
        if len(sys.argv) < 3:
            print("❌ Error: Thiếu tên file")
            print("Usage: python process_data.py file <filename.md>")
            print("Example: python process_data.py file HDSD-Portal-Cloud.md")
            sys.exit(1)
        
        file_name = sys.argv[2]
        file_path = DATA_PATH / "markdown" / "formatted" / file_name
        
        if not file_path.exists():
            print(f"❌ File không tồn tại: {file_path}")
            print(f"\nCác file có sẵn:")
            formatted_dir = DATA_PATH / "markdown" / "formatted"
            if formatted_dir.exists():
                for f in sorted(formatted_dir.glob("*.md")):
                    print(f"  - {f.name}")
            sys.exit(1)
        
        print(f"\n🔄 Index lại file: {file_name}")
        success = process_single_markdown_file(file_path)
        
        if success:
            print(f"\n✅ Index thành công: {file_name}")
        else:
            print(f"\n❌ Index thất bại: {file_name}")
            sys.exit(1)
    else:
        print("Mobifone FAQ Processing - Enhanced with Intelligent Retry")
        print("\n📖 Sử dụng:")
        print("  python process_data.py process              # Index toàn bộ (xóa data cũ)")
        print("  python process_data.py unlimited            # Tương tự nhưng không cần xác nhận")
        print("  python process_data.py file <filename.md>  # Index lại 1 file cụ thể")
        print("\n✨ Features:")
        print("  • Không giới hạn chunks - xử lý tất cả")
        print("  • Retry thông minh với exponential backoff")
        print("  • Logging chi tiết để tối ưu hóa")
        print("  • Theo dõi thống kê real-time")
        print("\n📝 Ví dụ:")
        print("  python process_data.py file HDSD-Portal-Cloud.md")
