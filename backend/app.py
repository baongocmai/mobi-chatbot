from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from api_chatbot import router as chatbot_router
# Gửi email khi có thông báo cập nhật
from email_utils import send_update_email  

# Khởi tạo app FastAPI
app = FastAPI(title="Mobifone Cloud Backend")

origins = [
    "http://localhost:5173",   # dùng khi dev local
    "http://localhost:8000",   # backend local
    "https://myapp.com",       # frontend production
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mount router từ chatbot (file riêng)
app.include_router(chatbot_router)

# API kiểm tra hoạt động
@app.get("/")
def root():
    return {"message": "Backend đang chạy!"}
import httpx

# Run Weaviate
@app.post("/run-weaviate")
async def trigger_n8n():
    n8n_webhook_url = "http://localhost:5678/webhook/run-weaviate"  # đổi khi deploy
    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(n8n_webhook_url)
        return {"status": r.status_code, "detail": "Triggered n8n webhook"}
    except Exception as e:
        return {"error": str(e)}


# Trigger n8n webhook
@app.post("/trigger-n8n")
async def trigger_n8n():
    n8n_webhook_url = "http://localhost:5678/webhook/run-process-data"  # đổi khi deploy
    try:
        async with httpx.AsyncClient() as client:
            r = await client.post(n8n_webhook_url)
        return {"status": r.status_code, "detail": "Triggered n8n webhook"}
    except Exception as e:
        return {"error": str(e)}

# Gửi thông báo cập nhật
FIXED_USER = "Mobifone Staff"
FIXED_MESSAGE = "Dữ liệu đã được cập nhật"

@app.post("/notify-update")
async def notify_update():
    print(f"📢 {FIXED_USER} đã cập nhật dữ liệu: {FIXED_MESSAGE}")

    # Gửi email
    try:
        email_success = await send_update_email(FIXED_USER, FIXED_MESSAGE)
    except Exception as e:
        email_success = False
        print(f"[❌] Gửi email thất bại: {e}")

    return {
        "message": "Đã gửi thông báo tới bộ phận quản trị hệ thống!",
        "email_sent": email_success
    }