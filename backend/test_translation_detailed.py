import os
import asyncio
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

TRANSLATOR_API_KEY = os.getenv("TRANSLATOR_API_KEY")
TRANSLATOR_LOCATION = os.getenv("TRANSLATOR_LOCATION", "global")
TRANSLATOR_ENDPOINT = "https://api.cognitive.microsofttranslator.com/"

async def test_translation():
    if not TRANSLATOR_API_KEY:
        print("Error: TRANSLATOR_API_KEY is not set in environment variables")
        return

    text = "Hello, how are you?"
    target_lang = 'es'  # Spanish
    
    headers = {
        'Ocp-Apim-Subscription-Key': TRANSLATOR_API_KEY,
        'Ocp-Apim-Subscription-Region': TRANSLATOR_LOCATION,
        'Content-type': 'application/json',
    }
    
    params = {
        'api-version': '3.0',
        'to': target_lang
    }
    
    body = [{'text': text}]
    
    try:
        print(f"Sending request to Microsoft Translator API...")
        print(f"Endpoint: {TRANSLATOR_ENDPOINT}translate")
        print(f"Headers: {headers}")
        print(f"Params: {params}")
        print(f"Body: {body}")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{TRANSLATOR_ENDPOINT}translate",
                headers=headers,
                params=params,
                json=body
            )
            
            print(f"\nResponse Status: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            print(f"Response Body: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                if result and len(result) > 0 and 'translations' in result[0]:
                    translated_text = result[0]['translations'][0]['text']
                    print(f"\n✅ Translation successful!")
                    print(f"Original: {text}")
                    print(f"Translated: {translated_text}")
                else:
                    print("\n❌ Unexpected response format:", result)
            else:
                print(f"\n❌ Error response: {response.status_code} - {response.text}")
                
    except Exception as e:
        print(f"\n❌ Exception occurred: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("=== Starting Translation Test ===")
    print(f"TRANSLATOR_API_KEY: {'Set' if TRANSLATOR_API_KEY else 'Not Set'}")
    print(f"TRANSLATOR_LOCATION: {TRANSLATOR_LOCATION}")
    print("================================")
    
    asyncio.run(test_translation())
