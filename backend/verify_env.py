import os
from dotenv import load_dotenv
from pathlib import Path

# Get the absolute path to the .env file
env_path = Path(__file__).parent / '.env'

# Print the content of the .env file
print("=== Content of .env file ===")
try:
    with open(env_path, 'r') as f:
        print(f.read())
except Exception as e:
    print(f"Error reading .env file: {e}")

# Load the environment variables
load_dotenv(dotenv_path=env_path, override=True)

# Print all environment variables
print("\n=== Environment Variables ===")
print(f"Current working directory: {os.getcwd()}")
print(f"Using .env file: {env_path}")
print(f"File exists: {env_path.exists()}")
print("\nKey environment variables:")
print(f"TRANSLATOR_API_KEY: '{os.getenv('TRANSLATOR_API_KEY')}'")
print(f"TRANSLATOR_LOCATION: '{os.getenv('TRANSLATOR_LOCATION')}'")
print(f"OPENAI_API_KEY: '{os.getenv('OPENAI_API_KEY')}'")
print(f"OPENAI_MODEL: '{os.getenv('OPENAI_MODEL')}'")
