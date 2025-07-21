import asyncio
import httpx
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_translation():
    url = "http://localhost:8000/api/translate/"
    headers = {
        "Content-Type": "application/json"
    }
    
    # Test with a simple Mandarin phrase
    data = {
        "text": "你好，世界！这是一个测试。",
        "target_lang": "en"
    }
    
    try:
        async with httpx.AsyncClient() as client:
            print("Sending test translation request...")
            response = await client.post(url, json=data, headers=headers, timeout=30.0)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            
            if response.status_code == 200:
                print("\n✅ Translation successful!")
                print(f"Translated text: {response.json().get('translated_text')}")
            else:
                print("\n❌ Translation failed")
                print(f"Error: {response.text}")
                
    except Exception as e:
        print(f"\n❌ Error during translation test: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("=== Testing Translation Endpoint ===")
    print(f"API Key: {'*' * 8}{os.getenv('TRANSLATOR_API_KEY', '')[-4:] if os.getenv('TRANSLATOR_API_KEY') else 'None'}")
    print(f"Location: {os.getenv('TRANSLATOR_LOCATION', 'Not set')}")
    print("==================================")
    
    asyncio.run(test_translation())
