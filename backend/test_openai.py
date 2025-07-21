import os
import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set up the OpenAI client
client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

def test_openai():
    try:
        # Test the API key with a simple completion
        response = client.chat.completions.create(
            model=os.getenv('OPENAI_MODEL', 'gpt-4o'),
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'API test successful' in a creative way."}
            ],
            max_tokens=50
        )
        
        print("\n✅ OpenAI API Test Successful!")
        print(f"Model: {response.model}")
        print(f"Response: {response.choices[0].message.content}")
        return True
        
    except Exception as e:
        print("\n❌ OpenAI API Test Failed!")
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("Testing OpenAI API key...")
    test_openai()
