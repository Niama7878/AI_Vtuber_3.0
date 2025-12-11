import json
from dotenv import load_dotenv 
import os
from common import config_file
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
import threading
import time
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
import zlib
import struct
import base64
import brotli 
from message_manage import add_message

load_dotenv() 
SESSDATA = os.getenv("SESSDATA") 

driver = None
stop_event = threading.Event()
is_running = False

def setup_driver():
    try:
        global driver
        caps = DesiredCapabilities.CHROME
        caps["goog:loggingPrefs"] = {"performance": "ALL"}
    
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument('--blink-settings=imagesEnabled=false')
    
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_cdp_cmd("Network.enable", {})
    except Exception as e:
        print(f"setup driver error: {e}")

def stop_bili():
    try:
        global is_running, driver
        print("Stopping Bilibili Crawler...")
        stop_event.set()
        is_running = False
        if driver:
            try:
                driver.quit()
            except:
                pass
            driver = None
    except Exception as e:
        print(f"stop bili error: {e}")

def start_bili_thread():
    try:
        global is_running
        if is_running:
            print("Bilibili crawler is already running.")
            return
    
        stop_event.clear()
        is_running = True
        threading.Thread(target=login_live_room, daemon=True).start()
    except Exception as e:
        print(f"start bili thread error: {e}")

def login_live_room():
    global driver
    try:
        print("Initializing Bilibili Driver...")
        setup_driver()
        
        with open(config_file, "r", encoding="utf-8") as f:
            url = json.load(f)["bili_live_url"]
            
        driver.get("https://www.bilibili.com")
        driver.add_cookie({
            "name": "SESSDATA",
            "value": SESSDATA,
            "domain": ".bilibili.com",
            "path": "/"
        })
        driver.refresh()
        driver.get(url)
        print(f"Connected to Bilibili Room: {url}")
        crawler_danmu()
    except Exception as e:
        print(f"login live room error: {e}")
        stop_bili()

def parse_payload(payload_base64: str) -> list:
    try:
        payload = base64.b64decode(payload_base64)
        results = []
        offset = 0

        while offset + 16 <= len(payload): 
            packet_len, header_len, proto_ver, op, seq = struct.unpack_from('>IHHII', payload, offset)

            if packet_len < header_len or packet_len <= 0:
                break

            body = payload[offset + header_len: offset + packet_len]
            offset += packet_len

            if proto_ver == 0 or proto_ver == 1:
                if op == 3:
                    continue
                try:
                    data = json.loads(body.decode("utf-8"))
                    results.append(data)
                except Exception as e:
                    pass
            elif proto_ver == 2:
                try:
                    decompressed = zlib.decompress(body)
                    inner_results = parse_payload(base64.b64encode(decompressed).decode())
                    results.extend(inner_results)
                except Exception as e:
                    pass
            elif proto_ver == 3:
                try:
                    decompressed = brotli.decompress(body)
                    inner_results = parse_payload(base64.b64encode(decompressed).decode())
                    results.extend(inner_results)
                except Exception as e:
                    pass
    except Exception as e:
        print(f"parse payload error: {e}")

    return results

def danmu_event(event: dict):
    try:
        if event["method"] == "Network.webSocketFrameReceived":
            payload = event["params"]["response"]["payloadData"]
            
            for danmu_data in parse_payload(payload):
                cmd = danmu_data.get("cmd")

                if cmd == "DANMU_MSG":
                    info = danmu_data["info"]
                    user = info[2][1]
                    text = info[1]
                    print(f"[Bili] {user}: {text}")
                    add_message(user, text)

                elif cmd == "SEND_GIFT":
                    data = danmu_data["data"]
                    user = data["uname"]
                    gift = data["giftName"]
                    num = data["num"]
                    print(f"[Bili Gift] {user} sent {num} {gift}")
                    add_message(user, f"送出 {num} 个 {gift}")
    except Exception as e:
        print(f"danmu event error: {e}")

def crawler_danmu():
    try:
        print("Start scraping Bilibili live stream comments...")
        while not stop_event.is_set():
            try:
                logs = driver.get_log("performance")
                for entry in logs:
                    msg = json.loads(entry["message"])["message"]
                    danmu_event(msg)
            except Exception:
                pass 
            time.sleep(1)
    except Exception as e:
        print(f"crawler danmu error: {e}")
    finally:
        print("Bilibili Scraper Stopped.")