"""
Test Groq API connectivity and response
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_groq_api():
    """Test Groq API with a simple question"""
    
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_base_url = os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1")
    groq_model = os.getenv("GROQ_MODEL_ANSWER", "llama-3.3-70b-versatile")
    
    print(f"🔑 API Key: {groq_api_key[:20]}..." if groq_api_key else "❌ No API key found")
    print(f"🌐 Base URL: {groq_base_url}")
    print(f"🤖 Model: {groq_model}")
    print("\n" + "="*60)
    
    if not groq_api_key:
        print("❌ ERROR: GROQ_API_KEY not found in .env file")
        return False
    
    try:
        client = OpenAI(
            api_key=groq_api_key,
            base_url=groq_base_url
        )
        
        print("\n📤 Sending test question to Groq API...")
        
        response = client.chat.completions.create(
            model=groq_model,
            messages=[
                {"role": "user", "content": "Hãy giới thiệu ngắn gọn về dịch vụ MobiFone Cloud Server trong 2-3 câu."}
            ],
            temperature=0.4,
            max_tokens=200,
            top_p=0.85
        )
        
        answer = response.choices[0].message.content
        
        print("\n✅ SUCCESS! Groq API is working!")
        print("\n📥 Response:")
        print("-" * 60)
        print(answer)
        print("-" * 60)
        
        print(f"\n📊 Stats:")
        print(f"   - Model: {response.model}")
        print(f"   - Tokens: {response.usage.total_tokens} (prompt: {response.usage.prompt_tokens}, completion: {response.usage.completion_tokens})")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: Groq API failed!")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error message: {str(e)}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("🧪 TESTING GROQ API CONNECTION")
    print("="*60)
    
    success = test_groq_api()
    
    print("\n" + "="*60)
    if success:
        print("✅ Test PASSED - Groq API is ready to use as fallback!")
    else:
        print("❌ Test FAILED - Check your GROQ_API_KEY and network")
    print("="*60)
