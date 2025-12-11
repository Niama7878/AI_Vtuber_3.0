import os
import time
import requests
from dotenv import load_dotenv 
from typing import Union
from common import config_file
import json
from message_manage import add_message
import threading

load_dotenv()  
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY") 

next_page_token = ""
stop_event = threading.Event()
is_running = False

def chat_room_id() -> Union[str, None]:
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            live_id = json.load(f)["yt_live_id"]
            
        url = f"https://www.googleapis.com/youtube/v3/videos?id={live_id}&part=liveStreamingDetails&key={YOUTUBE_API_KEY}"
        response = requests.get(url)
        
        if response.status_code != 200:
            print(f"chat room id error {response.status_code}: {response.text}")
        else:
            items = response.json().get("items", [])
            if items:
                return items[0]["liveStreamingDetails"]["activeLiveChatId"]
    except Exception as e:
        print(f"chat room id error: {e}")

    return None

def channel_info(channel_id: str) -> Union[str, None]:
    try:
        url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet&id={channel_id}&key={YOUTUBE_API_KEY}"
        response = requests.get(url)
        
        if response.status_code != 200:
            return "Unknown"
        else:
            return response.json()["items"][0]["snippet"]["title"]
    except Exception as e:
        print(f"channel info error: {e}")
    return "Unknown"

def stop_yt():
    try:
        global is_running
        print("Stopping YouTube Crawler...")
        stop_event.set()
        is_running = False
    except Exception as e:
        print(f"stop yt error: {e}")

def start_yt_thread():
    try:
        global is_running
        if is_running:
            print("YouTube crawler is already running.")
            return
        
        stop_event.clear()
        is_running = True
        threading.Thread(target=yt_live, daemon=True).start()
    except Exception as e:
        print(f"start yt thread error: {e}")

def yt_live():
    global next_page_token, is_running
    try:
        room_id = chat_room_id()
        if room_id:
            print(f"Start scraping YouTube live stream (Chat ID: {room_id})...")
            while not stop_event.is_set():
                url = f"https://www.googleapis.com/youtube/v3/liveChat/messages?liveChatId={room_id}&part=snippet&key={YOUTUBE_API_KEY}"
                if next_page_token:
                    url += f"&pageToken={next_page_token}" 

                response = requests.get(url)

                if response.status_code != 200:
                    print(f"yt live error {response.status_code}: {response.text}")
                else:
                    data = response.json()
                    for items in data.get("items", []): 
                        snippet = items.get("snippet", {})
                        message_type = snippet.get("type")
   
                        if message_type == "textMessageEvent":
                            message = snippet["displayMessage"]
                            author_id = snippet["authorChannelId"]
                            name = channel_info(author_id)
                            print(f"[YT] {name}: {message}")
                            add_message(name, message)
       
                    next_page_token = data.get("nextPageToken", "")
                    poll_interval = data.get("pollingIntervalMillis", 2000) / 1000
                    steps = int(poll_interval * 10)
                
                for _ in range(steps): 
                    if stop_event.is_set(): 
                        break
                    time.sleep(0.1)
        else:
            print("Could not find active YouTube Live Chat ID.")
            is_running = False
    except Exception as e:
        print(f"yt live error: {e}")
        is_running = False
    finally:
        print("YouTube Scraper Stopped.")