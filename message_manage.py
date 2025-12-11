import time
import threading
import queue
from chat import chat_with_memory  
from common import config_file, response, record_audio
import json 

message_queue = queue.Queue()
last_message_time = time.time()

def message_collector():
    try:
        global last_message_time
        message_buffer = []

        while True:
            try:
                msg = message_queue.get(timeout=1)
                message_buffer.append(msg)
                last_message_time = time.time()
            except queue.Empty:
                pass  
            
            now = time.time()
            time_diff = now - last_message_time

            with open(config_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                max_messages = data["max_messages"]
                max_wait_time = data["max_wait_time"]   

            if len(message_buffer) >= max_messages or (message_buffer and time_diff >= max_wait_time):
                while response.is_set() or record_audio.is_set():
                    time.sleep(0.1) 
                    
                text_block = "\n".join(message_buffer)
                print(text_block)
                threading.Thread(target=chat_with_memory, args=(text_block,), daemon=True).start()
                message_buffer.clear()
    except Exception as e:
        print(f"message collector error: {e}")

def add_message(user: str, text: str):
    try:
        formatted = f"{user}: {text}"
        message_queue.put(formatted)
    except Exception as e:
        print(f"add message error: {e}")

threading.Thread(target=message_collector, daemon=True).start()