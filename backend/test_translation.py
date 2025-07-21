import asyncio
from translation import translate_text

async def test_translation():
    try:
        # Test with a simple English to Spanish translation
        text = "Hello, how are you?"
        print(f"Translating: {text}")
        
        # Test translation to Spanish
        translated = await translate_text(text, target_lang='es')
        print(f"Translated (es): {translated}")
        
        # Test translation to French
        translated = await translate_text(text, target_lang='fr')
        print(f"Translated (fr): {translated}")
        
    except Exception as e:
        print(f"Error during translation test: {str(e)}")
        print("Make sure TRANSLATOR_API_KEY and TRANSLATOR_LOCATION are properly set in your environment variables.")
        print("If you're using a .env file, make sure it's in the backend directory and contains:")
        print("TRANSLATOR_API_KEY=your_key_here")
        print("TRANSLATOR_LOCATION=your_region_here")
        print("OPENAI_API_KEY=your_openai_key_here")

if __name__ == "__main__":
    asyncio.run(test_translation())
