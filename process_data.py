import os, io
import re
import sys
import json
from pathlib import Path
from typing import List, Dict

import weaviate
from weaviate.config import AdditionalConfig, Timeout
from weaviate.classes.config import Configure, Property, DataType
import google.generativeai as genai

import unicodedata

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


from dotenv import load_dotenv
load_dotenv()  # Load biến môi trường từ file .env

# ========== CẤU HÌNH ==========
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

# ========== SCHEMA ==========
def ensure_schema():
    collections = client.collections.list_all()
    if "DocumentChunk" not in collections:
        client.collections.create(
            name="DocumentChunk",
            vectorizer_config=Configure.Vectorizer.none(),
            properties=[
                Property(name="subIndex", data_type=DataType.TEXT),
                Property(name="contentType", data_type=DataType.TEXT),
                Property(name="fileName", data_type=DataType.TEXT),
                Property(name="chunkIndex", data_type=DataType.INT),
                Property(name="text", data_type=DataType.TEXT),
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

# ========== XỮda LÝ TEXT ==========
def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def create_embedding(text: str) -> List[float]:
    response = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="retrieval_query"
    )
    return response["embedding"]

def save_vector(vec: List[float], meta: Dict):
    collection = client.collections.get("DocumentChunk")
    collection.data.insert(properties=meta, vector=vec)

# ========== TRÍCH XUẤT METADATA ==========
def extract_price_metadata_single(text: str) -> dict:
    meta = {}
    if m := re.search(r"CPU[:：]?\s*(\d+)", text, re.IGNORECASE): meta["cpu"] = int(m.group(1))
    if m := re.search(r"RAM[:：]?\s*(\d+)(?:\s*GB)?", text, re.IGNORECASE): meta["ram"] = int(m.group(1))
    if m := re.search(r"(Lưu trữ|Ổ cứng)[:：]?\s*(\d+)(?:\s*GB)?", text, re.IGNORECASE): meta["storage"] = int(m.group(2))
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
                print(f"🔍 Đang xử lý dòng cấu hình: {line}")
                vec = create_embedding(line)
                meta = {
                    "fileName": file_name,
                    "chunkIndex": chunk_index,
                    "subIndex": str(i),
                    "text": line.strip(),
                    "contentType": "price",
                    "cpu": re.sub(r"[^\d]", "", cpu),
                    "ram": re.sub(r"[^\d]", "", ram),
                    "storage": re.sub(r"[^\d]", "", storage),
                    # Giá SSD
                    "ssd_1m": ssd_1m.strip(),
                    "ssd_6m": ssd_6m.strip(),
                    "ssd_12m": ssd_12m.strip(),
                    # Giá HDD
                    "hdd_1m": hdd_1m.strip(),
                    "hdd_6m": hdd_6m.strip(),
                    "hdd_12m": hdd_12m.strip()
                }
                save_vector(vec, meta)
                print(f"Saved PRICE sub-block {chunk_index}.{i} in file {file_name}")
            except Exception as e:
                print(f"Lỗi khi embedding dòng: {line.strip()} → {e}")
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

def process_markdown_file(file_path: Path) -> List[Dict]:
    print(f"Đang xử lý file: {file_path.name}")
    chunks = []
    current_heading = ""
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
                    safe_create_embeddings_and_save(
                        chunk_text,
                        file_name=file_path.name,
                        chunk_index=len(chunks),
                        content_type="faq"  # hoặc "guide"
                    )
                    chunks.append({
                        "chunk_id": f"{chunk_id_base}_{normalize_text(current_heading)}",
                        "heading": current_heading,
                        "content": chunk_text
                    })
                    current_chunk = []

                heading_level = len(heading_match.group(1))
                current_heading = heading_match.group(2).strip()
            elif line.strip() != "":
                current_chunk.append(line.strip())

        if current_chunk:
            chunk_text = "\n".join(current_chunk).strip()
            print(f"Heading CUỐI: {current_heading} - Dài {len(chunk_text)} ký tự")
            safe_create_embeddings_and_save(
                chunk_text,
                file_name=file_path.name,
                chunk_index=len(chunks),
                content_type="faq"  # hoặc "guide"
            )
            chunks.append({
                "chunk_id": f"{chunk_id_base}_{normalize_text(current_heading)}",
                "heading": current_heading,
                "content": chunk_text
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
def process_all_markdown(folder: Path):
    if "DocumentChunk" in client.collections.list_all():
        print("Đang xóa toàn bộ dữ liệu cũ trong class DocumentChunk...")
        client.collections.delete("DocumentChunk")
    ensure_schema()
    try:
        for file in folder.iterdir():
            if file.suffix.lower() == ".md":
                print(f"Đang xử lý file: {file.name}")
                chunks = process_markdown_file(file)

                for idx, chunk in enumerate(chunks):
                    text = chunk["content"]
                    content_type = "price" if "cloud" in chunk["heading"].lower() else "faq"
                    safe_create_embeddings_and_save(
                        text_block=text,
                        file_name=file.name,
                        chunk_index=idx,
                        content_type=content_type
                    )
    finally:
        client.close()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "process":
        input_dir = Path("E:/VHC/cloudserver/data/markdown/formatted")
        process_all_markdown(input_dir)
    else:
        print("Dùng: python process_data.py process")
