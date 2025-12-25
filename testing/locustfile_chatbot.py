"""
LOCUST LOAD TESTING FOR MOBIFONE CLOUD CHATBOT
------------------------------------------------
Load test toàn diện cho chatbot MobiFone Cloud sử dụng Locust.

Features:
    - Mô phỏng người dùng thật với nhiều loại câu hỏi (simple/medium/complex)
    - Giám sát real-time qua Web UI Locust Dashboard
    - Phân tách 2 loại user: User bình thường + Stress user
    - Thu thập custom metrics (cache hit, processing time, sources count)
    - Hỗ trợ distributed load testing (Master/Worker)
"""

import json
import random
import time
from datetime import datetime
from locust import HttpUser, task, between, events
from locust.runners import MasterRunner, WorkerRunner
import logging
import redis.asyncio as redis
import asyncio
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatbotUser(HttpUser):
    """
    User mô phỏng hành vi tự nhiên:
        - Gửi câu hỏi đơn giản (phổ biến → dễ cache)
        - Gửi câu hỏi trung bình (tốn tài nguyên)
        - Gửi câu hỏi phức tạp (ít cache, heavy RAG)
        - Lặp lại câu hỏi phổ biến để đo cache-hit hiệu quả
    """
    wait_time = between(1, 5)  # Thời gian chờ giữa các requests (1-5 giây)
    
    def on_start(self):
        """Khởi tạo khi user bắt đầu"""
        self.user_id = f"locust_user_{random.randint(1000, 9999)}"
        self.conversation_history = []
        self.question_count = 0
        
        # Load test questions
        self.test_questions = self.get_test_questions()
        logger.info(f"User {self.user_id} started with {len(self.test_questions)} test questions")
    
    def get_test_questions(self):
        """Lấy danh sách câu hỏi test với độ phức tạp khác nhau"""
        questions = [
            # Simple questions (dễ cache, trả lời nhanh)
            {"question": "MobiFone Cloud là gì?", "weight": 40, "complexity": "simple"},
            {"question": "Giá cước Cloud Server như thế nào?", "weight": 35, "complexity": "simple"},
            {"question": "Cách đăng ký dịch vụ Cloud Storage?", "weight": 30, "complexity": "simple"},
            {"question": "MobiFone Cloud có những dịch vụ nào?", "weight": 25, "complexity": "simple"},
            {"question": "Hướng dẫn tạo tài khoản Cloud?", "weight": 20, "complexity": "simple"},
            
            # Medium complexity questions
            {"question": "So sánh giữa Cloud VPS và Cloud Server", "weight": 15, "complexity": "medium"},
            {"question": "Cách backup và restore dữ liệu trên Cloud", "weight": 12, "complexity": "medium"},
            {"question": "Hướng dẫn cấu hình Load Balancer", "weight": 10, "complexity": "medium"},
            {"question": "Thiết lập VPN kết nối đến Cloud Server", "weight": 8, "complexity": "medium"},
            {"question": "Monitoring và alerting cho Cloud services", "weight": 6, "complexity": "medium"},
            
            # Complex questions (tốn tài nguyên, ít cache)
            {"question": "Thiết kế kiến trúc microservices trên MobiFone Cloud với high availability và auto-scaling", "weight": 3, "complexity": "complex"},
            {"question": "Ước tính chi phí triển khai hệ thống e-commerce 100,000 users/day với database clustering", "weight": 2, "complexity": "complex"},
            {"question": "Hướng dẫn setup CI/CD pipeline với Kubernetes, Docker Registry và monitoring stack", "weight": 1, "complexity": "complex"},
        ]
        
        # Weighted random selection để mô phỏng thực tế
        # Simple questions xuất hiện nhiều hơn
        weighted_questions = []
        for q in questions:
            weighted_questions.extend([q] * q["weight"])
        
        return weighted_questions
    
    @task(70)  # 70% requests là chat thông thường
    def chat_query(self):
        """Task chính: Gửi câu hỏi đến chatbot"""
        question_data = random.choice(self.test_questions)
        question = question_data["question"]
        complexity = question_data["complexity"]
        
        # Payload request
        payload = {
            "question": question,
            "user_id": self.user_id,
            "history": self.conversation_history[-5:]  # Giữ 5 tin nhắn gần nhất
        }
        
        # Headers
        headers = {
            "Content-Type": "application/json",
            "User-Agent": f"LocustChatbotTester/{self.user_id}",
            "X-BYPASS-RATE-LIMIT": "1"  # Bypass rate limiting for load testing
        }
        
        start_time = time.time()
        
        with self.client.post(
            "/api/v1/query", 
            json=payload, 
            headers=headers,
            catch_response=True,
            name=f"chat_query_{complexity}"
        ) as response:
            
            response_time = (time.time() - start_time) * 1000  # Convert to ms
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    answer = data.get("answer", "")
                    cache_hit = data.get("cached", False)
                    processing_time = data.get("processing_time_ms", 0) / 1000  # Convert ms to seconds
                    sources_count = data.get("context_count", 0)
                    
                    # Update conversation history
                    self.conversation_history.append({
                        "question": question,
                        "answer": answer[:100] + "..." if len(answer) > 100 else answer
                    })
                    
                    self.question_count += 1
                    
                    # Custom metrics gửi về Locust (do not count as failures)
                    events.request.fire(
                        request_type="CUSTOM",
                        name=f"cache_hit_{complexity}",
                        response_time=0,
                        response_length=1 if cache_hit else 0,
                        exception=None
                    )
                    
                    events.request.fire(
                        request_type="CUSTOM", 
                        name=f"processing_time_{complexity}",
                        response_time=processing_time * 1000,  # Convert to ms
                        response_length=0,
                        exception=None
                    )
                    
                    events.request.fire(
                        request_type="CUSTOM",
                        name=f"sources_found_{complexity}",
                        response_time=sources_count,
                        response_length=0,
                        exception=None
                    )
                    
                    # Log để debug
                    logger.debug(f"User {self.user_id}: Q{self.question_count} - {complexity} - "
                               f"{response_time:.0f}ms - Cache: {cache_hit} - Sources: {sources_count}")
                    
                    response.success()
                    
                except Exception as e:
                    logger.error(f"Failed to parse response: {e}")
                    response.failure(f"Response parsing failed: {e}")
            
            else:
                response.failure(f"HTTP {response.status_code}: {response.text}")
    
    @task(10)  # 10% requests check health
    def health_check(self):
        """Task kiểm tra health của service"""
        with self.client.get("/api/v1/health", catch_response=True, name="health_check") as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Health check failed: {response.status_code}")
    
    @task(5)  # 5% requests test cache clear (admin function)
    def test_cache_operations(self):
        """Test các operations liên quan đến cache"""
        operations = [
            {"endpoint": "/api/v1/cache/stats", "name": "cache_stats"},
            {"endpoint": "/api/v1/cache/stats", "name": "cache_stats"},
        ]
        
        operation = random.choice(operations)
        
        with self.client.get(
            operation["endpoint"], 
            catch_response=True, 
            name=operation["name"]
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Cache operation failed: {response.status_code}")
    
    @task(15)  # 15% requests là repeat questions (test cache effectiveness)
    def repeat_popular_questions(self):
        """Task gửi lại câu hỏi phổ biến để test cache hit rate"""
        popular_questions = [
            "MobiFone Cloud là gì?",
            "Giá cước Cloud Server như thế nào?", 
            "Cách đăng ký dịch vụ?",
            "Hướng dẫn tạo tài khoản",
            "Cloud có những dịch vụ nào?"
        ]
        
        question = random.choice(popular_questions)
        
        # Use shared user_id for popular questions to exercise cross-user cache
        payload = {
            "question": question,
            "user_id": "popular_shared",
            "history": []
        }
        
        with self.client.post(
            "/api/v1/query",
            json=payload,
            catch_response=True,
            name="repeat_popular_question"
        ) as response:
            if response.status_code == 200:
                try:
                    data = response.json()
                    cache_hit = data.get("cached", False)
                    
                    # Track cache effectiveness (no failures)
                    events.request.fire(
                        request_type="CUSTOM",
                        name="popular_question_cache_hit",
                        response_time=0,
                        response_length=1 if cache_hit else 0,
                        exception=None
                    )
                    
                    response.success()
                except Exception as e:
                    response.failure(f"Response parsing failed: {e}")
            else:
                response.failure(f"HTTP {response.status_code}")

class ChatbotStressUser(HttpUser):
    """
    User chuyên để stress-test server:
        - Gửi request liên tục (0.1–0.5s)
        - Câu hỏi ngắn, không cần context
    """
    wait_time = between(0.1, 0.5)  # Very short wait time
    weight = 1  # trọng số thấp để không ảnh hưởng test chính
    
    def on_start(self):
        self.user_id = f"stress_user_{random.randint(10000, 99999)}"
        self.stress_questions = [
            "Quick test",
            "Fast query", 
            "Speed test",
            "Load test question",
            "Stress test query"
        ]
    
    @task
    def stress_test_query(self):
        """Stress test với câu hỏi ngắn"""
        question = random.choice(self.stress_questions)
        
        payload = {
            "question": question,
            "user_id": self.user_id,
            "history": []
        }
        
        with self.client.post(
            "/api/v1/query",
            json=payload, 
            catch_response=True,
            name="stress_query"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Stress test failed: {response.status_code}")

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Khi test bắt đầu"""
    print("Locust Load Test Started!")
    print(f"Target: {environment.host}")
    print(f"Users: {environment.runner.target_user_count if hasattr(environment.runner, 'target_user_count') else 'N/A'}")

@events.test_stop.add_listener  
def on_test_stop(environment, **kwargs):
    """Khi test kết thúc"""
    print("Locust Load Test Completed!")
    
    # Generate summary report
    stats = environment.runner.stats
    print(f"\nTEST SUMMARY:")
    print(f"┣━━ Total Requests: {stats.total.num_requests:,}")
    print(f"┣━━ Failed Requests: {stats.total.num_failures:,}")
    print(f"┣━━ Success Rate: {((stats.total.num_requests - stats.total.num_failures) / stats.total.num_requests * 100):.1f}%")
    print(f"┣━━ Average Response Time: {stats.total.avg_response_time:.0f}ms")
    print(f"┣━━ Max Response Time: {stats.total.max_response_time:.0f}ms")
    print(f"┗━━ Requests/sec: {stats.total.current_rps:.2f}")

@events.request.add_listener
def on_request(request_type=None, name=None, response_time=None, response_length=None, exception=None, **kwargs):
    """Log custom metrics (robust signature)"""
    if request_type == "CUSTOM":
        return

redis_client = None

async def get_redis_stats():
    """Lấy Redis stats trong quá trình test"""
    global redis_client
    try:
        if not redis_client:
            redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
        
        info = await redis_client.info()
        return {
            "keyspace_hits": info.get("keyspace_hits", 0),
            "keyspace_misses": info.get("keyspace_misses", 0), 
            "used_memory": info.get("used_memory", 0),
            "connected_clients": info.get("connected_clients", 0)
        }
    except Exception as e:
        logger.error(f"Failed to get Redis stats: {e}")
        return None

if __name__ == "__main__":
    """
    Chạy Locust từ command line:
    
    # Web UI mode (recommended) - Docker backend on port 8000
    locust -f locustfile_chatbot.py --host=http://localhost:8000
    
    # Headless mode
    locust -f locustfile_chatbot.py --host=http://localhost:8000 --users 50 --spawn-rate 5 --run-time 300s --headless
    
    # Distributed mode (multiple machines)
    # Master:
    locust -f locustfile_chatbot.py --host=http://localhost:8000 --master
    # Worker:
    locust -f locustfile_chatbot.py --host=http://localhost:8000 --worker --master-host=192.168.1.100
    """
    print("""
MOBIFONE CLOUD CHATBOT - LOCUST LOAD TESTING

Cách sử dụng:

1. Web UI Mode (Recommended):
   locust -f locustfile_chatbot.py --host=http://localhost:8000
   
   Mở browser: http://localhost:8089
   Set number of users, spawn rate và bấm Start

2. Headless Mode:
   locust -f locustfile_chatbot.py --host=http://localhost:8080 --users 50 --spawn-rate 5 --run-time 300s --headless

3. Distributed Mode:
   Master: locust -f locustfile_chatbot.py --host=http://localhost:8080 --master
   Worker: locust -f locustfile_chatbot.py --host=http://localhost:8080 --worker --master-host=MASTER_IP

Features:
Realistic user behavior simulation
Cache hit rate monitoring  
Response time tracking by complexity
Web dashboard với real-time metrics
Multiple user types (normal + stress)
Conversation history simulation
Custom metrics collection
    """)