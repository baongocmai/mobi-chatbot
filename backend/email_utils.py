# email_utils.py
import aiosmtplib
from email.message import EmailMessage

SMTP_HOST = "smtp.gmail.com"  # hoặc SMTP server khác
SMTP_PORT = 587
SMTP_USER = "maithibaongoc_t67@hus.edu.vn"        # email của bạn
SMTP_PASS = "kpdw yjpf plge ohdf"    

ADMIN_EMAIL = "oreooreo197@gmail.com"      # người nhận email (bạn hoặc người quản trị)
from datetime import datetime

async def send_update_email(username: str, message: str):
    email_message = EmailMessage()
    email_message["From"] = SMTP_USER
    email_message["To"] = ADMIN_EMAIL
    email_message["Subject"] = "📢 [Thông báo] Cập nhật dữ liệu từ người dùng"

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    email_message.set_content(f"""
Kính gửi Quản trị viên,

Hệ thống vừa ghi nhận một cập nhật dữ liệu từ người dùng:

👤 Người dùng: {username}  
🕒 Thời gian: {current_time}

📌 Nội dung cập nhật:  
{message}

🎯 Để hoàn tất quy trình xử lý, vui lòng thực hiện gửi webhook đến n8n để kích hoạt quá trình xử lý dữ liệu tự động.

🔗 Webhook cần gửi: http://localhost:5678/webhook/run-process-data

Rất mong Quản trị viên kiểm tra và thực hiện sớm để đảm bảo luồng dữ liệu được xử lý đầy đủ.

Trân trọng,  
Hệ thống Tự động – Data Processing
""")


    try:
        await aiosmtplib.send(
            email_message,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            start_tls=True,
            username=SMTP_USER,
            password=SMTP_PASS
        )
        return True
    except Exception as e:
        print(f"[Email Error] {e}")
        return False
