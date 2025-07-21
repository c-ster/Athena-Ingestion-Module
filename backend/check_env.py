import os
from dotenv import load_dotenv
from pathlib import Path

# Get the absolute path to the .env file
env_path = Path(__file__).parent / '.env'

# Load the .env file
load_dotenv(dotenv_path=env_path)

# Print all environment variables
print("=== Environment Variables ===")
print(f"Current directory: {os.getcwd()}")
print(f"Using .env file: {env_path}")
print(f"File exists: {env_path.exists()}")
print("\nKey environment variables:")
print(f"TRANSLATOR_API_KEY: {'Set' if os.getenv('TRANSLATOR_API_KEY') else 'Not set'}")
print(f"TRANSLATOR_LOCATION: {os.getenv('TRANSLATOR_LOCATION')}")
print(f"OPENAI_API_KEY: {'Set' if os.getenv('OPENAI_API_KEY') else 'Not set'}")
print(f"OPENAI_MODEL: {os.getenv('OPENAI_MODEL')}")
