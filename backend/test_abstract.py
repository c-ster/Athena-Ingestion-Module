import os
import asyncio
import aiohttp
import tempfile
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

async def print_header(text):
    print(f"\n{Colors.HEADER}{'='*80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{text.upper():^80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{'='*80}{Colors.ENDC}")

async def print_section(text):
    print(f"\n{Colors.BLUE}{'»'*3} {text} {'«'*3}{Colors.ENDC}")

async def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")

async def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.ENDC}")

async def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.ENDC}")

async def print_metadata(metadata, indent=0):
    if not isinstance(metadata, dict):
        print(" " * indent + "No metadata available")
        return
        
    for key, value in metadata.items():
        if isinstance(value, (str, int, float, bool)) or value is None:
            print(f"{'  ' * indent}{key}: {value}")
        elif isinstance(value, list):
            print(f"{'  ' * indent}{key}:")
            for i, item in enumerate(value, 1):
                if isinstance(item, dict):
                    print(f"{'  ' * (indent + 1)}{i}.")
                    await print_metadata(item, indent + 2)
                else:
                    print(f"{'  ' * (indent + 1)}{i}. {item}")
        elif isinstance(value, dict):
            print(f"{'  ' * indent}{key}:")
            await print_metadata(value, indent + 1)

async def test_abstract():
    # Sample text for testing
    test_text = """
    Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to natural intelligence displayed by animals including humans. 
    AI research has been defined as the field of study of intelligent agents, which refers to any system that perceives its environment and takes actions that maximize its chance of achieving its goals.
    The field was founded on the assumption that human intelligence can be described so precisely that a machine can be made to simulate it.
    This raises philosophical arguments about the mind and the ethics of creating artificial beings endowed with human-like intelligence.
    """
    
    await print_header("Testing Abstract Generation")
    
    # Create a temporary file with the test text
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as temp_file:
        temp_file.write(test_text.encode('utf-8'))
        temp_file_path = temp_file.name
    
    try:
        await print_section("1. Uploading test file")
        url = "http://localhost:8000/api/upload/"
        data = aiohttp.FormData()
        data.add_field('files', 
                      open(temp_file_path, 'rb'),
                      filename="test_ai_document.txt",
                      content_type='text/plain')
        
        async with aiohttp.ClientSession() as session:
            # Upload the file
            async with session.post(url, data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    await print_success(f"File uploaded successfully: {result.get('message', '')}")
                    
                    # Wait for processing to complete
                    await print_section("2. Waiting for processing to complete")
                    max_retries = 5
                    retry_delay = 2  # seconds
                    
                    for attempt in range(1, max_retries + 1):
                        await asyncio.sleep(retry_delay)
                        print(f"  Checking processing status (attempt {attempt}/{max_retries})...")
                        
                        # Check the files endpoint for the uploaded file
                        files_url = "http://localhost:8000/api/files/"
                        async with session.get(files_url) as files_response:
                            if files_response.status == 200:
                                response_data = await files_response.json()
                                files = response_data.get('files', [])
                                
                                # Find our test file
                                test_file = next((f for f in files if f.get('filename') == 'test_ai_document.txt'), None)
                                
                                if test_file:
                                    metadata = test_file.get('metadata', {})
                                    if metadata.get('abstract') and metadata['abstract'] != 'Abstract could not be generated due to an error.':
                                        await print_section("3. Processing Complete - Results")
                                        print(f"File: {test_file.get('filename')}")
                                        if 'translated_filename' in test_file:
                                            print(f"Translated file: {test_file['translated_filename']}")
                                        
                                        print("\nMetadata:")
                                        await print_metadata(metadata)
                                        break
                                    else:
                                        if attempt == max_retries:
                                            await print_error("Abstract generation failed after maximum retries")
                                            print("Raw response:", json.dumps(response_data, indent=2))
                                else:
                                    if attempt == max_retries:
                                        await print_error("Test file not found in the response after maximum retries")
                                        print("Available files:", [f.get('filename') for f in files])
                            else:
                                error = await files_response.text()
                                if attempt == max_retries:
                                    await print_error(f"Failed to get files list: {files_response.status} - {error}")
                    
                    if attempt == max_retries and ('test_file' not in locals() or 'metadata' not in locals() or not metadata.get('abstract')):
                        await print_error("Abstract generation test failed. Check server logs for details.")
                        return False
                    
                    return True
                else:
                    error = await response.text()
                    await print_error(f"File upload failed: {response.status} - {error}")
                    return False
    except Exception as e:
        await print_error(f"Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Clean up the temporary file
        try:
            os.unlink(temp_file_path)
        except Exception as e:
            await print_warning(f"Failed to clean up temporary file: {str(e)}")

if __name__ == "__main__":
    start_time = datetime.now()
    print(f"\n{Colors.BOLD}Starting abstract generation test at {start_time.strftime('%Y-%m-%d %H:%M:%S')}{Colors.ENDC}")
    
    result = asyncio.run(test_abstract())
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print(f"\n{Colors.BOLD}Test completed in {duration:.2f} seconds{Colors.ENDC}")
    if result:
        print(f"{Colors.GREEN}{'✓'*3} TEST PASSED {'✓'*3}{Colors.ENDC}")
    else:
        print(f"{Colors.RED}{'✗'*3} TEST FAILED {'✗'*3}{Colors.ENDC}")
    print()
