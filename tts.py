from dotenv import load_dotenv
import os
import requests
import pyaudio
import json
from common import config_file

load_dotenv()
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

HEADERS = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json"
}

def stream_speech(text: str):
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            tts_id = json.load(f)["tts_id"]

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{tts_id}/stream?output_format=pcm_24000"
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2"
        }

        with requests.post(url, headers=HEADERS, json=data, stream=True) as response:
            if response.status_code != 200:
                print(f"stream speech error {response.status_code}: {response.text}")
            else:
                p = pyaudio.PyAudio()
                stream = p.open(format=pyaudio.paInt16, channels=1, rate=24000, output=True)

                buffer = b""
            
                for chunk in response.iter_content(chunk_size=4096):
                    if chunk:
                        buffer += chunk
                        if len(buffer) >= 2:
                            to_play = buffer[:len(buffer) - len(buffer) % 2]
                            stream.write(to_play)
                            buffer = buffer[len(buffer) - len(buffer) % 2:]
                stream.stop_stream()
                stream.close()
                p.terminate()
    except Exception as e:
        print(f"stream speech error: {e}")