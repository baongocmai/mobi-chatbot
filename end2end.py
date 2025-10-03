import weaviate
import google.generativeai as genai
import pandas as pd
import os
from typing import List, Dict
from dotenv import load_dotenv
import json
import numpy as np
import time
import re

load_dotenv()
genai.configure(api_key=os.getenv("GENAI_API_KEY"))

# ================== Kết nối Weaviate ==================
def connect_weaviate():
    client = weaviate.connect_to_custom(
        http_host="localhost",
        http_port=8080,
        http_secure=False,
        grpc_host="localhost",
        grpc_port=50051,
        grpc_secure=False,
    )
    return client

# ================== Embedding ==================
def create_embedding(text: str) -> List[float]:
    response = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="retrieval_query"
    )
    return response["embedding"]

# ================== Kiểm tra schema ==================
def ensure_schema(client):
    collections = client.collections.list_all()
    if "DocumentChunk" not in collections:
        raise RuntimeError("Schema 'DocumentChunk' chưa tồn tại, bạn cần tạo schema trước.")

# ================== Câu hỏi hardcode ==================
def load_test_questions() -> List[Dict]:
    return [
        {"question": "Cloud 1 có CPU bao nhiêu core?", "ground_truth": ["CPU: 4 Core"]},
        {"question": "RAM của CLOUD 2 là bao nhiêu?", "ground_truth": ["RAM: 8 GB"]},
        {"question": "Ổ cứng của Cloud 3 dung lượng bao nhiêu?", "ground_truth": ["Disk: 100 GB"]},
        {"question": "Cloud 4 dùng hệ điều hành gì?", "ground_truth": ["OS: Ubuntu 22.04"]},
        {"question": "Cloud 5 hỗ trợ loại ổ cứng nào?", "ground_truth": ["SSD NVMe"]},
        {"question": "Cloud 6 có dung lượng RAM bao nhiêu?", "ground_truth": ["RAM: 16 GB"]},
        {"question": "Cloud 7 dùng CPU gì?", "ground_truth": ["CPU: 8 Core"]},
        {"question": "Cloud 8 chạy hệ điều hành nào?", "ground_truth": ["OS: Windows Server 2019"]},
    ]

# ================== Query Weaviate ==================
def query_weaviate(client, query_text: str, top_k=5):
    embedding = create_embedding(query_text)
    collection = client.collections.get("DocumentChunk")
    results = collection.query.near_vector(
        near_vector=embedding,
        limit=top_k,
        return_metadata=["distance"],
        return_properties=["text", "fileName", "chunkIndex"]
    )
    return results.objects if results and results.objects else []

# ================== Semantic Matching ==================
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9áàảãạăâđêôơưíìỉĩịúùủũụýỳỷỹỵ]+", " ", text.lower())

def is_match_keyword(text: str, ground_truth: str) -> bool:
    text_norm = normalize_text(text).split()
    gt_norm = normalize_text(ground_truth).split()
    common = set(text_norm) & set(gt_norm)
    return len(common) > 0

def precision_at_k(retrieved_texts: List[str], ground_truths: List[str], k: int) -> float:
    retrieved_k = retrieved_texts[:k]
    relevant_retrieved = sum(
        any(is_match_keyword(doc, gt) for gt in ground_truths) for doc in retrieved_k
    )
    return relevant_retrieved / k if k > 0 else 0.0

def recall_at_k(retrieved_texts: List[str], ground_truths: List[str], k: int) -> float:
    retrieved_k = retrieved_texts[:k]
    relevant_retrieved = sum(
        any(is_match_keyword(doc, gt) for gt in ground_truths) for doc in retrieved_k
    )
    total_relevant = len(ground_truths)
    recall = relevant_retrieved / total_relevant if total_relevant > 0 else 0.0
    return min(recall, 1.0)

# ================== Load câu hỏi từ file JSON ==================
def load_test_questions_from_file(filepath="E:/VHC/cloudserver/data/test/test.json") -> List[Dict]:
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"❌ Không tìm thấy file {filepath}")
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

# ================== Pipeline chính ==================
def run_pipeline(use_auto_questions: bool = True):
    client = connect_weaviate()
    ensure_schema(client)

    # Chọn nguồn câu hỏi
    if use_auto_questions:
        questions = load_test_questions_from_file("E:/VHC/cloudserver/data/test/test.json")
        print(f"✅ Dùng bộ câu hỏi từ file JSON: {len(questions)} câu")
    else:
        questions = load_test_questions()
        print(f"✅ Dùng bộ câu hỏi hardcode: {len(questions)} câu")

    k = 3  
    prec_list, rec_list, faith_list, rel_list = [], [], [], []
    wrong_questions = []
    response_times = []

    total_start = time.time()  # Tổng thời gian pipeline

    for q_idx, q in enumerate(questions):
        question_text = q["question"]
        ground_truths = q["ground_truth"] if isinstance(q["ground_truth"], list) else [q["ground_truth"]]

        print(f"▶️ Đang truy vấn: {question_text}")
        start_time = time.time()

        results = query_weaviate(client, question_text, top_k=k)
        retrieved_texts = [r.properties.get("text", "") for r in results]

        prec = precision_at_k(retrieved_texts, ground_truths, k)
        rec = recall_at_k(retrieved_texts, ground_truths, k)
        prec_list.append(prec)
        rec_list.append(rec)

        if retrieved_texts:
            sim = cosine_similarity(
                create_embedding(retrieved_texts[0]),
                create_embedding(ground_truths[0])
            )
            faith_list.append(sim)
            rel_list.append(sim)
        else:
            faith_list.append(0)
            rel_list.append(0)

        end_time = time.time()
        elapsed = end_time - start_time
        response_times.append(elapsed)
        print(f"⏱ Thời gian trả lời câu hỏi: {elapsed:.3f} giây")

        if prec < 1.0 or rec < 1.0:
            wrong_questions.append({
                "question": question_text,
                "ground_truth": ground_truths,
                "retrieved": retrieved_texts,
                "precision_at_k": prec,
                "recall_at_k": rec,
                "response_time_sec": elapsed
            })

    total_end = time.time()
    print(f"\n⏱ Tổng thời gian pipeline: {total_end - total_start:.3f} giây")

    # Tính trung bình
    def safe_mean(values):
        nums = [v for v in values if isinstance(v, (int, float))]
        return sum(nums) / len(nums) if nums else 0.0

    aggregate = {
        "mean_precision_at_k": safe_mean(prec_list),
        "mean_recall_at_k": safe_mean(rec_list),
        "mean_faithfulness": safe_mean(faith_list),
        "mean_relevance": safe_mean(rel_list),
        "mean_response_time_sec": safe_mean(response_times),
    }

    pd.DataFrame([aggregate]).to_csv("aggregate_results.csv", index=False, encoding="utf-8")
    print(f"\n✅ Kết quả aggregate đã lưu vào aggregate_results.csv")
    print(aggregate)

    if wrong_questions:
        pd.DataFrame(wrong_questions).to_csv("wrong_questions.csv", index=False, encoding="utf-8")
        print(f"⚠️ Có {len(wrong_questions)} câu sai, đã lưu vào wrong_questions.csv")
    else:
        print("✅ Tất cả câu truy vấn đều chính xác")

    client.close()

# ================== Chạy pipeline ==================
if __name__ == "__main__":
    run_pipeline(use_auto_questions=True)
