import requests
import json

url = "http://localhost:8000/api/v1/query"
data = {
    "question": "cách khởi tạo volume",
    "user_id": "test_chunks_new_001",
    "session_id": "test_chunks_session_001"
}

print("Sending request...")
response = requests.post(url, json=data)
result = response.json()

print("\n" + "="*60)
print(f"Answer:\n{result.get('answer', 'No answer')}")
print("="*60)
print(f"\nSource: {result.get('source')}")
print(f"Context count: {result.get('context_count')}")
print(f"Cached: {result.get('cached')}")
print(f"Processing time: {result.get('processing_time_ms')}ms")
