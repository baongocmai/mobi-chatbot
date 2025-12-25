import requests
import json
import time

def test_bot_response(question, max_retries=3):
    url = "http://localhost:8000/api/v1/query"
    headers = {"Content-Type": "application/json; charset=utf-8"}
    data = {
        "question": question,
        "history": [],
        "user_id": "test_user_123"
    }
    
    for attempt in range(max_retries):
        try:
            print(f"\n{'='*80}")
            print(f"QUESTION: {question}")
            print(f"{'='*80}\n")
            
            response = requests.post(url, json=data, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            answer = result.get('answer', 'No answer found')
            
            print(f"ANSWER:\n{answer}\n")
            print(f"{'='*80}")
            print(f"Processing time: {result.get('processing_steps', {}).get('total_ms', 'N/A')}ms")
            print(f"Context count: {result.get('context_count', 'N/A')}")
            print(f"Source: {result.get('source', 'N/A')}")
            print(f"{'='*80}\n")
            
            return answer
            
        except requests.exceptions.ConnectionError:
            print(f"Attempt {attempt + 1}/{max_retries}: Backend not ready, waiting...")
            time.sleep(3)
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    print("Failed to connect after retries")
    return None

if __name__ == "__main__":
    print("Waiting for backend to start...")
    time.sleep(3)
    
    questions = [
        "Các bước tạo máy ảo như thế nào?",
        "Giá gói Cloud 1 bao nhiêu?",
        "Làm thế nào để tắt máy ảo?"
    ]
    
    for q in questions:
        test_bot_response(q)
        time.sleep(1)
