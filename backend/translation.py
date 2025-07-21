import os
import httpx
import uuid
import asyncio
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get API key and endpoint from environment variables
TRANSLATOR_API_KEY = os.environ.get("TRANSLATOR_API_KEY")
TRANSLATOR_ENDPOINT = "https://api.cognitive.microsofttranslator.com/"
TRANSLATOR_LOCATION = os.environ.get("TRANSLATOR_LOCATION", "global")

async def translate_text(text: str, target_lang: str = 'en') -> str:
    """
    Translates text to the target language using Microsoft Translator API.
    
    Args:
        text: The text to translate
        target_lang: Target language code (default: 'en' for English)
        
    Returns:
        Translated text as a string
    """
    logger.info(f"Starting translation to {target_lang}")
    logger.debug(f"Input text length: {len(text)} characters")
    logger.debug(f"First 100 chars: {text[:100]}...")
    
    if not TRANSLATOR_API_KEY:
        error_msg = "TRANSLATOR_API_KEY environment variable not set."
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    if not text or not text.strip():
        warning_msg = "Empty or whitespace-only text provided for translation"
        logger.warning(warning_msg)
        return text
        
    if not TRANSLATOR_LOCATION:
        error_msg = "TRANSLATOR_LOCATION environment variable not set."
        logger.error(error_msg)
        raise ValueError(error_msg)

    # Increased chunk size to reduce the number of requests
    CHUNK_SIZE = 4800
    text_chunks = [text[i:i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]
    
    logger.info(f"Split text into {len(text_chunks)} chunks for translation")
    
    translated_chunks = []
    MAX_RETRIES = 3
    
    # Log API endpoint and credentials (masking the actual key)
    logger.info(f"Using translator endpoint: {TRANSLATOR_ENDPOINT}translate")
    logger.info(f"Using translator location: {TRANSLATOR_LOCATION}")
    logger.info(f"Translator API key: {'*' * 8}{TRANSLATOR_API_KEY[-4:] if TRANSLATOR_API_KEY else 'None'}")

    async with httpx.AsyncClient() as client:
        for chunk in text_chunks:
            headers = {
                'Ocp-Apim-Subscription-Key': TRANSLATOR_API_KEY,
                'Ocp-Apim-Subscription-Region': TRANSLATOR_LOCATION,
                'Content-type': 'application/json',
                'X-ClientTraceId': str(uuid.uuid4())
            }
            params = {
                'api-version': '3.0',
                'to': target_lang
            }
            body = [{'text': chunk}]

            for attempt in range(MAX_RETRIES):
                try:
                    logger.info(f"Attempt {attempt + 1}/{MAX_RETRIES} - Sending request to translator API")
                    logger.debug(f"Chunk size: {len(chunk)} characters")
                    logger.debug(f"Chunk content start: {chunk[:100]}...")
                    logger.debug(f"Request URL: {TRANSLATOR_ENDPOINT}translate")
                    logger.debug(f"Headers: { {k: v for k, v in headers.items() if k != 'Ocp-Apim-Subscription-Key'} }")
                    logger.debug(f"Params: {params}")
                    logger.debug(f"Body: {body}")
                    
                    response = await client.post(
                        f"{TRANSLATOR_ENDPOINT}translate",
                        params=params,
                        headers=headers,
                        json=body,
                        timeout=30.0
                    )
                    
                    logger.info(f"Response status: {response.status_code}")
                    logger.debug(f"Response headers: {dict(response.headers)}")
                    
                    response.raise_for_status()
                    
                    translation_result = response.json()
                    logger.debug(f"Raw translation response: {translation_result}")
                    
                    if not translation_result or not isinstance(translation_result, list) or not translation_result[0].get('translations'):
                        error_msg = f"Unexpected response format: {translation_result}"
                        logger.error(error_msg)
                        raise ValueError(error_msg)
                    
                    translated_text = translation_result[0]['translations'][0]['text']
                    logger.info(f"Successfully translated chunk {len(translated_chunks) + 1}/{len(text_chunks)}")
                    logger.debug(f"Translated text length: {len(translated_text)} characters")
                    logger.debug(f"Translated text start: {translated_text[:100]}...")
                    translated_chunks.append(translated_text)
                    logger.info(f"Successfully translated chunk {len(translated_chunks)}/{len(text_chunks)}")
                    
                    # Add a small delay between chunks to avoid rate limiting
                    await asyncio.sleep(0.5)
                    break
                    
                except httpx.HTTPStatusError as e:
                    error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
                    logger.error(error_msg)
                    
                    if e.response.status_code == 429 and attempt < MAX_RETRIES - 1:
                        wait_time = 2 ** (attempt + 1)
                        logger.warning(f"Rate limited. Waiting {wait_time} seconds before retry...")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"Translation failed after {attempt + 1} attempts")
                        raise Exception(f"Translation failed: {error_msg}")
                        
                except Exception as e:
                    logger.error(f"Unexpected error during translation: {str(e)}", exc_info=True)
                    if attempt == MAX_RETRIES - 1:  # If this was the last attempt
                        raise Exception(f"Translation failed after {MAX_RETRIES} attempts: {str(e)}")
                    await asyncio.sleep(1)  # Wait before retry
    
    if not translated_chunks:
        logger.error("No translations were generated")
        raise Exception("Translation failed: No translations were generated")
        
    result = "".join(translated_chunks)
    logger.info(f"Successfully translated {len(text_chunks)} chunks")
    return result
