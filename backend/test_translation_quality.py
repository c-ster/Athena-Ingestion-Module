import asyncio
import httpx
import json
from typing import Dict, List, Tuple

# Test cases with different languages and sample text
TEST_CASES = [
    {
        "language": "Mandarin",
        "text": "人工智能是未来科技发展的重要方向。",
        "expected_english": "Artificial intelligence is an important direction for future technological development."
    },
    {
        "language": "Spanish",
        "text": "El aprendizaje automático está transformando muchas industrias.",
        "expected_english": "Machine learning is transforming many industries."
    },
    {
        "language": "French",
        "text": "L'intelligence artificielle révolutionne notre façon de travailler.",
        "expected_english": "Artificial intelligence is revolutionizing the way we work."
    },
    {
        "language": "German",
        "text": "Datenanalyse ist entscheidend für geschäftliche Entscheidungen.",
        "expected_english": "Data analysis is crucial for business decisions."
    },
    {
        "language": "Japanese",
        "text": "ディープラーニングは画像認識の精度を大幅に向上させました。",
        "expected_english": "Deep learning has significantly improved the accuracy of image recognition."
    }
]

async def test_translation(text: str, target_lang: str = 'en') -> Tuple[bool, str, str]:
    """Test the translation of a single text."""
    url = "http://localhost:8000/api/translate/"
    headers = {"Content-Type": "application/json"}
    data = {"text": text, "target_lang": target_lang}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=data, headers=headers, timeout=30.0)
            
            if response.status_code != 200:
                return False, f"Error {response.status_code}", ""
                
            result = response.json()
            translated_text = result.get("translated_text", "")
            return True, translated_text, ""
            
    except Exception as e:
        return False, "", str(e)

async def run_tests():
    """Run all test cases and print results."""
    print("=== Starting Translation Quality Tests ===\n")
    
    total_tests = len(TEST_CASES)
    passed_tests = 0
    
    for i, test in enumerate(TEST_CASES, 1):
        print(f"Test {i}/{total_tests}: {test['language']}")
        print(f"Original: {test['text']}")
        
        success, result, error = await test_translation(test['text'])
        
        if not success:
            print(f"❌ Test failed: {error}")
        else:
            print(f"✅ Translation: {result}")
            print(f"   Expected: {test['expected_english']}")
            
            # Simple check if the translation makes sense
            if any(word.lower() in result.lower() for word in test['expected_english'].split()[:3]):
                print("   Quality: Good")
                passed_tests += 1
            else:
                print("   Quality: Check needed - translation might be inaccurate")
        
        print()
    
    # Print summary
    print("\n=== Test Summary ===")
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success rate: {(passed_tests/total_tests)*100:.1f}%")

if __name__ == "__main__":
    asyncio.run(run_tests())
