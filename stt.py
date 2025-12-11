import os
import requests
import json
from dotenv import load_dotenv
from chat import chat_with_memory
from typing import Union
from common import config_file
import threading

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {OPENAI_API_KEY}"                 
}

def process_audio_file(filepath: str) -> Union[str, None]:
    try:
        transcript = transcription(filepath)
        if transcript:
            print(f"Voice Input Detected: {transcript}")
            threading.Thread(target=chat_with_memory, args=(transcript,), daemon=True).start()
            return transcript
    except Exception as e:
        print(f"process audio file error: {e}")
        
    return None

def transcription(filepath: str) -> Union[str, None]:
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            language =  json.load(f)["language"]
        
        with open(filepath, "rb") as f:
            files = {
                "file": (os.path.basename(filepath), f, "audio/webm") 
            }
            data = {
                "model": "whisper-1",
                "language": language
            }
            url = "https://api.openai.com/v1/audio/transcriptions"
            response_req = requests.post(url, headers=HEADERS, files=files, data=data) 

        if response_req.status_code != 200:
            print(f"transcription error {response_req.status_code}: {response_req.text}")
        else:
            text = response_req.json().get("text", "")
            return text
    except Exception as e:
        print(f"transcription error: {e}")

    return None