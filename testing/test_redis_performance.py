"""
Test Redis Performance - Kiểm tra Redis có tối ưu với nhiều người dùng không
"""
import requests
import json
import time
import threading
from collections import defaultdict
from datetime import datetime

# Config
API_URL = "http://localhost:8000/api/v1/query"
REDIS_STATS_URL = "http://localhost:8000/api/v1/stats"
TEST_QUESTION = "Hướng dẫn tạo máy ảo"

# Results tracking
results = {
    "total_requests": 0,
    "cache_hits": 0,
    "cache_misses": 0,
    "response_times": [],
    "errors": 0
}
lock = threading.Lock()

def test_single_request(user_id):
    """Test một request và track cache hit/miss"""
    try:
        start = time.time()
        response = requests.post(
            API_URL,
            json={
                "question": TEST_QUESTION,
                "history": [],
                "user_id": f"test_user_{user_id}"
            },
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response_time = (time.time() - start) * 1000
        
        with lock:
            results["total_requests"] += 1
            results["response_times"].append(response_time)
            
            if response.status_code == 200:
                data = response.json()
                # Check if from cache (response time < 100ms thường là cache)
                if response_time < 200:
                    results["cache_hits"] += 1
                else:
                    results["cache_misses"] += 1
            else:
                results["errors"] += 1
                
    except Exception as e:
        with lock:
            results["errors"] += 1
            print(f"Error: {str(e)}")

def test_concurrent_users(num_users, requests_per_user):
    """Test với nhiều người dùng đồng thời"""
    print(f"\n{'='*80}")
    print(f"TEST: {num_users} users x {requests_per_user} requests = {num_users * requests_per_user} total")
    print(f"{'='*80}")
    
    # Reset results
    results["total_requests"] = 0
    results["cache_hits"] = 0
    results["cache_misses"] = 0
    results["response_times"] = []
    results["errors"] = 0
    
    # Get Redis stats before
    try:
        before_stats = requests.get(REDIS_STATS_URL, timeout=5).json()
        redis_before = before_stats.get("cache_stats", {})
    except:
        redis_before = {}
    
    start_time = time.time()
    
    # Create threads for concurrent users
    threads = []
    for user_id in range(num_users):
        for req in range(requests_per_user):
            thread = threading.Thread(target=test_single_request, args=(user_id,))
            threads.append(thread)
            thread.start()
            time.sleep(0.01)  # Small delay to avoid overwhelming
    
    # Wait for all threads
    for thread in threads:
        thread.join()
    
    total_time = time.time() - start_time
    
    # Get Redis stats after
    try:
        after_stats = requests.get(REDIS_STATS_URL, timeout=5).json()
        redis_after = after_stats.get("cache_stats", {})
    except:
        redis_after = {}
    
    # Calculate metrics
    if results["response_times"]:
        avg_response = sum(results["response_times"]) / len(results["response_times"])
        min_response = min(results["response_times"])
        max_response = max(results["response_times"])
        p95_index = int(len(results["response_times"]) * 0.95)
        sorted_times = sorted(results["response_times"])
        p95_response = sorted_times[p95_index] if p95_index < len(sorted_times) else max_response
    else:
        avg_response = min_response = max_response = p95_response = 0
    
    cache_hit_rate = (results["cache_hits"] / results["total_requests"] * 100) if results["total_requests"] > 0 else 0
    requests_per_sec = results["total_requests"] / total_time if total_time > 0 else 0
    
    # Print results
    print(f"\nRESULTS:")
    print(f"{'─'*80}")
    print(f"Total requests:      {results['total_requests']}")
    print(f"Total time:          {total_time:.2f}s")
    print(f"Requests/sec:        {requests_per_sec:.2f}")
    print(f"Errors:              {results['errors']}")
    print(f"\nRESPONSE TIME:")
    print(f"   Average:             {avg_response:.0f}ms")
    print(f"   Min:                 {min_response:.0f}ms")
    print(f"   Max:                 {max_response:.0f}ms")
    print(f"   P95:                 {p95_response:.0f}ms")
    
    print(f"\nCACHE PERFORMANCE:")
    print(f"   Cache hits:          {results['cache_hits']}")
    print(f"   Cache misses:        {results['cache_misses']}")
    print(f"   Hit rate:            {cache_hit_rate:.1f}%")
    
    if redis_before and redis_after:
        print(f"\nREDIS STATS CHANGE:")
        hits_change = redis_after.get("hits", 0) - redis_before.get("hits", 0)
        misses_change = redis_after.get("misses", 0) - redis_before.get("misses", 0)
        print(f"   Hits increased:      +{hits_change}")
        print(f"   Misses increased:    +{misses_change}")
        print(f"   Total keys:          {redis_after.get('total_keys', 0)}")
        print(f"   Memory used:         {redis_after.get('memory_used', 'N/A')}")
    
    # Assessment
    print(f"\n{'─'*80}")
    print(f"ASSESSMENT:")
    
    if results["errors"] > 0:
        print(f"   CẢNH BÁO: Có {results['errors']} lỗi!")
    
    if cache_hit_rate > 70:
        print(f"   Cache hit rate XUẤT SẮC ({cache_hit_rate:.1f}%)")
    elif cache_hit_rate > 50:
        print(f"   Cache hit rate TỐT ({cache_hit_rate:.1f}%)")
    elif cache_hit_rate > 30:
        print(f"   Cache hit rate TRUNG BÌNH ({cache_hit_rate:.1f}%)")
    else:
        print(f"   Cache hit rate THẤP ({cache_hit_rate:.1f}%) - Cần kiểm tra!")
    
    if avg_response < 500:
        print(f"   Response time NHANH ({avg_response:.0f}ms)")
    elif avg_response < 1000:
        print(f"   Response time CHẤP NHẬN ĐƯỢC ({avg_response:.0f}ms)")
    else:
        print(f"   Response time CHẬM ({avg_response:.0f}ms) - Cần tối ưu!")
    
    if requests_per_sec > 20:
        print(f"   Throughput CAO ({requests_per_sec:.1f} req/s)")
    elif requests_per_sec > 10:
        print(f"   Throughput TỐT ({requests_per_sec:.1f} req/s)")
    else:
        print(f"   Throughput THẤP ({requests_per_sec:.1f} req/s)")
    
    print(f"{'─'*80}\n")
    
    return {
        "cache_hit_rate": cache_hit_rate,
        "avg_response": avg_response,
        "errors": results["errors"],
        "throughput": requests_per_sec
    }

def main():
    print(f"\n{'='*80}")
    print(f"REDIS PERFORMANCE TEST - Kiểm tra tối ưu với nhiều người dùng")
    print(f"{'='*80}")
    print(f"API: {API_URL}")
    print(f"Test question: {TEST_QUESTION}")
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test scenarios
    scenarios = [
        (5, 2),    # 5 users x 2 requests = 10 requests (warm-up)
        (10, 3),   # 10 users x 3 requests = 30 requests
        (20, 3),   # 20 users x 3 requests = 60 requests
        (50, 2),   # 50 users x 2 requests = 100 requests
    ]
    
    all_results = []
    for num_users, requests_per_user in scenarios:
        result = test_concurrent_users(num_users, requests_per_user)
        all_results.append({
            "users": num_users,
            "requests_per_user": requests_per_user,
            "total_requests": num_users * requests_per_user,
            **result
        })
        time.sleep(2)  # Pause between scenarios
    
    # Summary
    print(f"\n{'='*80}")
    print(f"SUMMARY - Tổng kết tất cả scenarios:")
    print(f"{'='*80}\n")
    
    print(f"{'Users':<10} {'Total Req':<12} {'Hit Rate':<12} {'Avg Time':<12} {'Throughput':<15} {'Errors':<10} {'Status'}")
    print(f"{'─'*100}")
    
    for result in all_results:
        status = "GOOD" if result["errors"] == 0 and result["cache_hit_rate"] > 50 else "CHECK"
        print(
            f"{result['users']:<10} "
            f"{result['total_requests']:<12} "
            f"{result['cache_hit_rate']:>6.1f}%     "
            f"{result['avg_response']:>6.0f}ms     "
            f"{result['throughput']:>6.1f} req/s    "
            f"{result['errors']:<10} "
            f"{status}"
        )
    
    print(f"\n{'='*80}")
    print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    main()
