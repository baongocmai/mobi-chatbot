from fastapi import FastAPI, Request, APIRouter
import weaviate
import google.generativeai as genai
import json
import re, os
from rapidfuzz import process, fuzz
from typing import List, Optional
from weaviate.classes.query import Filter
import unicodedata
import string
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from dotenv import load_dotenv
load_dotenv()  # Load biến môi trường từ file .env

# ========== CẤU HÌNH ==========
genai.configure(api_key=os.getenv("GENAI_API_KEY"))
class QueryRequest(BaseModel):
    question: str
    history: Optional[List[dict]] = []

# Thêm ngay sau khi khởi tạo app = FastAPI()
router = APIRouter()

# Cho phép frontend trên localhost:5173 truy cập API backend
origins = [
    "http://localhost:5173",
    # Nếu bạn có frontend trên các domain khác, thêm vào đây
]

# router.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,      # hoặc ["*"] để cho phép tất cả (chỉ dev)
#     allow_credentials=True,
#     allow_methods=["*"],        # Cho phép mọi phương thức GET, POST,...
#     allow_headers=["*"],        # Cho phép mọi header
# )


# Load dữ liệu FAQ khi server khởi động
with open("E:/VHC/cloudserver/data/faq_data.json", "r", encoding="utf-8") as f:
    FAQ_DATA = json.load(f)

# CẤU HÌNH GEMINI + WEAVIATE
def get_weaviate_client():
    import weaviate
    return weaviate.connect_to_custom(
        http_host="localhost",
        http_port=8080,
        http_secure=False,
        grpc_host="localhost",
        grpc_port=50051,
        grpc_secure=False
    )
weaviate_client = None

def get_weaviate_client_lazy():
    global weaviate_client
    if weaviate_client is None:
        weaviate_client = weaviate.connect_to_custom(
            http_host="localhost",
            http_port=8080,
            http_secure=False,
            grpc_host="localhost",
            grpc_port=50051,
            grpc_secure=False
        )
    return weaviate_client

def configure_gemini():
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GENAI_API_KEY"))
    return genai

ADDON_ITEMS = {
    "cpu": "CPU",
    "ram": "RAM",
    "ssd": "Ổ cứng SSD",
    "hdd": "Ổ cứng HDD",
    "ip": "IP public",
    "ip công cộng": "IP public",
    "backup": "Backup",
}

# def clean_multiline_text(text: str) -> str:
    # # B1: Loại bỏ khoảng trắng dư thừa ở đầu/cuối mỗi dòng
    # lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    
    # cleaned = []
    # bullet_buffer = []
    
    # # B2: Gom các bullet nhiều dòng thành một dòng
    # for line in lines:
    #     if line.startswith("•") or re.match(r"^[-*+]", line):
    #         if bullet_buffer:
    #             cleaned.append(" ".join(bullet_buffer))
    #             bullet_buffer = []
    #         bullet_buffer.append(line)
    #     elif bullet_buffer:
    #         bullet_buffer.append(line)
    #     else:
    #         cleaned.append(line)
    
    # if bullet_buffer:
    #     cleaned.append("\n".join(bullet_buffer))
    
    # # B3: Tách câu sau giá tiền VNĐ
    # result = []
    # for c in cleaned:
    #     # Tách khi sau giá tiền là: khoảng trắng + chữ cái hoặc ký tự bất kỳ
    #     parts = re.split(r"(\d[\d\.]*\s*VNĐ)(?=\s*\S)", c)
    #     for p in parts:
    #         if p.strip():
    #             result.append(p.strip())
    
    # return "\n".join(result).strip()
    

def check_for_addon_prices(contexts: List[str]) -> Optional[str]:
    """
    Tìm đoạn context có chứa bảng giá hoặc nội dung cấu hình mua thêm
    """
    for ctx in contexts:
        if any(keyword in ctx.lower() for keyword in ["cấu hình mua thêm", "cpu", "ram", "ssd", "hdd", "backup", "ip public", "ip", "phí bổ sung"]):
            return ctx.strip()
    return None

def infer_missing_addons(question: str, context_texts: List[str]) -> Optional[str]:
    normalized_q = normalize_text(question)
    main_context = " ".join(context_texts).lower()
    addon_context = check_for_addon_prices(context_texts)
    if not addon_context:
        return None

    result_lines = []
    for keyword, display_name in ADDON_ITEMS.items():
        if keyword in normalized_q:
            if keyword not in main_context:
                pattern = re.compile(rf"{display_name}.*?(\d[\d\.]*)", re.IGNORECASE)
                match = pattern.search(addon_context)
                if match:
                    price = match.group(1)
                    result_lines.append( f"Giá các gói Cloud Server hiện nay đều chưa bao gồm chi phí **{display_name}** ạ.\n\nAnh/chị có thể đăng ký thêm khi cần sử dụng với mức phí là **{price} VNĐ/tháng** (chưa gồm VAT).\n")
                else:
                    result_lines.append(f"Giá gói Cloud Server hiện nay chưa bao gồm chi phí**{display_name}** ạ.\n\n")

    if result_lines:
        return "\n".join(result_lines)
    return None


# Định nghĩa hàm phát hiện loại ổ cứng từ nội dung
def detect_storage_type(text: str):
    text = text.lower()
    if "ssd" in text:
        return "ssd"
    elif "hdd" in text:
        return "hdd"
    return None

# UTILS
def parse_query(question: str):
    service = term = storage = content_type = None
    q = normalize_text(question)

    match = re.search(r"\bcloud\s*(\d{1,2})\b", q)
    if match:
        service = f"CLOUD{match.group(1)}"

    if "1 tháng" in q or "1 thang" in q:
        term = "1 tháng"
    elif "6 tháng" in q or "6 thang" in q:
        term = "6 tháng"
    elif "12 tháng" in q or "12 thang" in q:
        term = "12 tháng"

    if "ssd" in q:
        storage = "ssd"
    elif "hdd" in q:
        storage = "hdd"

    if any(k in q for k in [
        "mua them", "cau hinh mua them", "them cau hinh", "tang dung luong", "them o cung",
        "mo rong o cung", "backup", "ip", "cpu", "ram", "cau hinh mo rong", "addon", "mo rong"
    ]):
        content_type = "addon"
    elif any(k in q for k in ["gia", "phi", "bao nhieu", "tinh phi", "chi phi", "cuoc"]):
        content_type = "price"
    return service, term, storage, content_type

def normalize_text(text):
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    text = text.lower().translate(str.maketrans('', '', string.punctuation))
    text = text.replace("thang", "tháng")
    return text.strip()

def find_faq_answer(question, faq_data, threshold=85, min_question_length=3):
    question_norm = normalize_text(question)
    if len(question_norm) < min_question_length:
        return None

    # Bước 1: keyword matching
    matched_indexes = []
    for i, faq in enumerate(faq_data):
        keywords = faq.get("keywords", [])
        for kw in keywords:
            kw_norm = normalize_text(kw)
            if kw_norm in question_norm:
                matched_indexes.append(i)
                break

    # Nếu có FAQ match từ khóa → chỉ fuzzy match trên subset này
    if matched_indexes:
        subset_questions = [normalize_text(faq_data[i]["question"]) for i in matched_indexes]
        match = process.extractOne(
            question_norm,
            subset_questions,
            scorer=fuzz.token_set_ratio
        )
        if match:
            matched_question, score, idx_in_subset = match
            idx = matched_indexes[idx_in_subset]
            print(f"FAQ keyword matched: '{matched_question}' (score={score}) → input: {question}")
            if score >= threshold:
                return faq_data[idx]["answer"]
        return None

    # Nếu không có keyword nào match → fuzzy toàn bộ FAQ
    questions_norm = [normalize_text(item["question"]) for item in faq_data]
    match = process.extractOne(
        question_norm,
        questions_norm,
        scorer=fuzz.token_set_ratio
    )
    if match:
        matched_question, score, idx = match
        print(f"FAQ fallback matched: '{matched_question}' (score={score}) → input: {question}")
        if score >= threshold:
            return faq_data[idx]["answer"]
    return None

def query_embedding(text: str):
    response = genai.embed_content(
        model="models/embedding-001",
        content=text,
        task_type="retrieval_query"
    )
    return response['embedding']
def search_similar_hybrid(question, embedding, filters=None, top_k=20):
    client = get_weaviate_client_lazy()  # reuse client
    if client is None:
        return []  # fallback nếu Weaviate chưa chạy
    collection = client.collections.get("DocumentChunk")
    return collection.query.hybrid(
        query=question,
        vector=embedding,
        limit=top_k,
        alpha=0.8,
        filters=filters,
        return_properties=["fileName", "chunkIndex", "text", "serviceType", "term", "storageType", "contentType"]
    ).objects


def postprocess_answer(answer: str, context_texts: List[str]) -> str:
    fallback = "Dạ, câu hỏi này hiện không nằm trong phạm vi hỗ trợ của em. Anh/chị vui lòng gọi (+84) 931.101.101 hoặc gửi mail về support.cloud@mobifone.vn giúp em để được tư vấn chi tiết nhé!"
    answer_lower = answer.lower()
    if len(answer.split()) < 5 and not any(verb in answer_lower for verb in ["là", "có", "gồm", "cho biết"]):
        return fallback
    bad_patterns = ["không có thông tin", "không tìm thấy", "chưa xác định", "chưa rõ"]
    if any(p in answer_lower for p in bad_patterns):
        return fallback
    return answer.strip()

def build_prompt(user_question: str, context_texts: List[str], history: Optional[List[dict]] = None):
    # Chuỗi hội thoại trước đó
    chat_history = ""
    if history:
        for turn in history[-4:]:  # lấy 4 lượt gần nhất
            chat_history += f"\nKhách hàng: {turn['user']}\nNhân viên: {turn['bot']}\n"

    return f"""
Bạn là một nhân viên tư vấn dịch vụ Cloud Server của MobiFone, có nhiệm vụ trả lời khách hàng một cách thân thiện, rõ ràng và chuyên nghiệp.

Đây là cuộc hội thoại trước đó:
{chat_history}

Khách hàng hỏi: \"{user_question}\"

Dưới đây là các thông tin nội bộ mà bạn có thể sử dụng để trả lời (nếu cần thiết):

{chr(10).join(context_texts)}

Yêu cầu:
- Nếu đã có hội thoại trước đó, **không cần lặp lại lời chào như "Chào anh/chị"**.
- Không bịa thông tin
- Tuyệt đối không trả lời dài dòng, ngắn gọn nhưng đủ ý.
- Nếu có con số cụ thể (ví dụ: số trung tâm dữ liệu, số lượng máy chủ, thông tư quy định...), hãy **trả lời chính xác và ngắn gọn**.
- Nếu có nhiều dữ kiện khác nhau, hãy tóm tắt chọn lọc, **không liệt kê dài dòng**.
- Nếu không đủ dữ liệu để trả lời rõ ràng, hãy gợi ý người dùng cung cấp thêm thông tin hoặc đề xuất liên hệ tư vấn thêm qua số điện thoại (+84) 931.101.101 hoặc mail support.cloud@mobifone.vn.
- Với các thông tin chung mà không có dữ liệu trả lời, gợi ý người dùng xem trên website https://cloud.mobifone.vn
Trả lời như một chuyên viên tư vấn nhiệt tình, chuyên nghiệp. Không viện dẫn \"ngữ cảnh\", \"dữ liệu không rõ\", hay nói theo kiểu máy móc.
- Chỉ đề xuất liên hệ tư vấn thêm qua số điện thoại hoặc email khi không trả lời được thôi.
"""


def generate_answer(question: str, context_texts: List[str], content_type: Optional[str] = None, history: Optional[List[dict]] = None) -> str:
    # ✅ Chỉ gọi addon inference nếu loại câu hỏi là addon
    if content_type == "addon":
        addon_info = infer_missing_addons(question, context_texts)
        if addon_info:
            return addon_info
    # Nếu không có suy luận addon thì mới gọi Gemini
    prompt = build_prompt(question, context_texts, history)
    model = genai.GenerativeModel("models/gemini-2.5-flash")
    try:
        response = model.generate_content(prompt)
        raw_answer = getattr(response, "text", "")
        print(f">>> Raw Gemini answer: {raw_answer}")
        return postprocess_answer(raw_answer, context_texts) if raw_answer.strip() else context_texts[0][:300]
    except Exception as e:
        print(f">>> Gemini error: {e}")
        return context_texts[0][:300] if context_texts else "Xin lỗi, hiện tôi không thể xử lý câu hỏi này."
import re

def split_price_and_followup(text: str) -> str:
    """
    Thêm xuống dòng sau khi kết thúc giá tiền VNĐ
    nếu phía sau là chữ cái (viết hoa hoặc thường, có dấu tiếng Việt).
    """
    return re.sub(
        r"(VNĐ)\s+(?=[A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯa-zàáâãèéêìíòóôõùúăđĩũơưẠ-ỹ])",
        r"\1\n",
        text
    )

# Hàm loại bỏ từ ssd, hdd khỏi câu hỏi
def remove_storage_terms(text: str) -> str:
    return re.sub(r"\b(ssd|hdd)\b", "", text, flags=re.IGNORECASE).strip()
@router.post("/query")
async def query_endpoint(data: QueryRequest):
    question = data.question.strip()
    history = data.history or []

    print(f"DEBUG: Received history = {history}")
    if not question:
        return {"error": "Missing question"}

    if not question.endswith("?"):
        question += "?"

    print(f">>> Original question = {question}")

    # Step 1: Tìm nhanh trong FAQ
    frag_answer = find_faq_answer(question, FAQ_DATA)
    print(f">>> Frag match = {frag_answer}")
    if frag_answer:
        return {"answer": frag_answer, "source": "frag"}

    # Step 2: Rewrite câu hỏi nếu có (nếu bạn có hàm rewrite_query)
    try:
        expanded_question = rewrite_query(question)
    except Exception:
        expanded_question = question

    # Step 3: Phân tích câu hỏi
    service_type, term, storage, content_type = parse_query(expanded_question)

    # Các từ khóa xác định câu hỏi về cấu hình (mở rộng hơn)
    config_keywords = [
        "cpu", "core", "cores", "ram", "ram bao nhiêu", "bộ nhớ",
        "cpu bao nhiêu", "core bao nhiêu", "số nhân", "số core",
        "thông số kỹ thuật", "cấu hình"
    ]

    question_lower = expanded_question.lower()
    is_config_question = any(kw in question_lower for kw in config_keywords)

    # Nếu là câu hỏi cấu hình, loại bỏ filter storageType và một số filter khác để rộng hơn
    if is_config_question:
        cleaned_question = remove_storage_terms(expanded_question)
        apply_storage_filter = False
        apply_term_filter = False
        apply_content_type_filter = False
    else:
        cleaned_question = expanded_question
        apply_storage_filter = True
        apply_term_filter = True
        apply_content_type_filter = True

    # Step 4: Tạo embedding với câu hỏi đã xử lý
    embedding = query_embedding(cleaned_question)

    # Step 5: Xây dựng filter dựa trên các điều kiện
    filters = []
    if service_type:
        filters.append(("serviceType", Filter.by_property("serviceType").equal(service_type)))
    if apply_term_filter and term:
        filters.append(("term", Filter.by_property("term").equal(term)))
    if apply_content_type_filter and content_type:
        filters.append(("contentType", Filter.by_property("contentType").equal(content_type)))
    if apply_storage_filter and storage:
        filters.append(("storageType", Filter.by_property("storageType").equal(storage)))

    # Kết hợp filter nếu có
    filter_combined = None
    if filters:
        filter_combined = filters[0][1]
        for _, f in filters[1:]:
            filter_combined &= f

    # Step 6: Tìm kiếm với filter hiện tại
    results = search_similar_hybrid(cleaned_question, embedding, filter_combined, top_k=20)
    print(f">>> Results count (full filter): {len(results)}")

    # Step 7: Fallback loại bỏ filter từng bước nếu không có kết quả
    def fallback_search(filters_list, question, embedding):
        for filter_name in filters_list:
            filtered = [(k,f) for (k,f) in filters if k != filter_name]
            if filtered:
                combined = filtered[0][1]
                for _, f in filtered[1:]:
                    combined &= f
            else:
                combined = None
            res = search_similar_hybrid(question, embedding, combined, top_k=20)
            print(f">>> Results count (without {filter_name}): {len(res)}")
            if res:
                return res
        return []

    if not results:
        # Thứ tự bỏ filter thử: storageType -> contentType -> term -> serviceType
        results = fallback_search(
            ["storageType", "contentType", "term", "serviceType"],
            cleaned_question,
            embedding
        )

    # Step 8: Nếu vẫn không có, fallback không filter
    if not results:
        print(">>> Fallback: search no filter")
        results = search_similar_hybrid(cleaned_question, embedding, None, top_k=20)

    # Step 9: Tạo câu trả lời hoặc fallback báo không có dữ liệu
    context_texts = [r.properties.get("text", "") for r in results]
    if not context_texts:
        return {
            "answer": "Dạ, câu hỏi này hiện không nằm trong phạm vi hỗ trợ. Anh/chị vui lòng gọi (+84) 931.101.101 hoặc gửi mail về support.cloud@mobifone.vn để được tư vấn chi tiết nhé!",
            "source": "rag"
        }

    # Tạo câu trả lời ưu tiên phần addon, nếu không gọi Gemini
    final_answer = generate_answer(expanded_question, context_texts, content_type, history)
    # final_answer = clean_multiline_text(final_answer)
    # final_answer = split_price_and_followup(final_answer)
    return {"answer": final_answer, "source": "rag"}

# @app.get("/")
# async def root():
#     return {"message": "API chatbot is running"}

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="localhost", port=8000)