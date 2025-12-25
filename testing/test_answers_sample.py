"""
Test bot responses và xem câu trả lời chi tiết
"""
import requests
import json
import time

def test_question(question, user_id="sample_test"):
    """Test một câu hỏi và in ra câu trả lời"""
    url = "http://localhost:8000/api/v1/query"
    headers = {"Content-Type": "application/json; charset=utf-8"}
    data = {
        "question": question,
        "history": [],
        "user_id": user_id
    }
    
    print(f"\n{'='*80}")
    print(f"QUESTION: {question}")
    print(f"{'='*80}")
    
    try:
        start = time.time()
        response = requests.post(url, json=data, headers=headers, timeout=30)
        response_time = (time.time() - start) * 1000
        
        if response.status_code == 200:
            result = response.json()
            answer = result.get('answer', 'No answer')
            source = result.get('source', 'unknown')
            context_count = result.get('context_count', 0)
            cached = result.get('cached', False)
            
            print(f"\nANSWER ({source}):")
            print(f"{answer}\n")
            print(f"{'─'*80}")
            print(f"Response time: {response_time:.0f}ms")
            print(f"Context count: {context_count}")
            print(f"Cached: {'Yes' if cached else 'No'}")
            print(f"{'='*80}\n")
            
            return answer
        else:
            print(f"Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"Exception: {e}")
        return None

if __name__ == "__main__":
    print("TESTING BOT RESPONSES WITH SAMPLE QUESTIONS\n")
    
    # Sample questions từ Locust test
    questions = [
        "MobiFone Cloud là gì?",
        "Giá cước Cloud Server như thế nào?",
        "Các bước tạo máy ảo như thế nào?",
        "So sánh giữa Cloud VPS và Cloud Server",
        "Cách backup và restore dữ liệu trên Cloud",
    ]
    
    for i, q in enumerate(questions, 1):
        print(f"\n{'#'*80}")
        print(f"# TEST {i}/{len(questions)}")
        print(f"{'#'*80}")
        test_question(q)
        
        if i < len(questions):
            print("Waiting 2 seconds before next question...\n")
            time.sleep(2)
    
    print("\nAll tests completed!")
