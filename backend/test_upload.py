import asyncio
import aiohttp
import os
from pathlib import Path

async def test_file_upload():
    url = "http://localhost:8000/api/upload/"
    
    # Use the pre-created test file
    test_file = "simple_test.txt"
    if not os.path.exists(test_file):
        # Create a simple test file if it doesn't exist
        with open(test_file, "w", encoding="utf-8") as f:
            f.write("This is a test file with some Mandarin text: 你好，世界！ (Hello, world!)")
    
    try:
        # Create form data
        data = aiohttp.FormData()
        data.add_field('files', open(test_file, 'rb'), filename=test_file)
        
        async with aiohttp.ClientSession() as session:
            print(f"Uploading test file: {test_file}")
            async with session.post(url, data=data) as response:
                print(f"Status: {response.status}")
                result = await response.json()
                print(f"Response: {result}")
                
                if response.status == 200:
                    print("\n✅ File uploaded successfully!")
                    print(f"Uploaded files: {result.get('files', [])}")
                    
                    # Check if the file was processed
                    files_url = "http://localhost:8000/api/files/"
                    async with session.get(files_url) as files_response:
                        files_data = await files_response.json()
                        print("\nUploaded files:")
                        for file in files_data.get('files', []):
                            print(f"- {file['filename']}")
                            if 'translated_filename' in file:
                                print(f"  Translated: {file['translated_filename']}")
                else:
                    print("\n❌ File upload failed")
                    print(f"Error: {result}")
                    
    except Exception as e:
        print(f"\n❌ Error during file upload test: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up test file if it was created
        test_file_path = "simple_test.txt"
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    print("=== Testing File Upload ===")
    asyncio.run(test_file_upload())
