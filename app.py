import threading
import sys
import json
import queue
import time
import crawler_bili
import crawler_yt
import stt
from common import config_file, role_file, temp_audio_file, response, record_audio
from flask import Flask, render_template, request, jsonify, Response

event_queue = queue.Queue(maxsize=1000)

class StreamLogger(object):
    def __init__(self, original_stdout):
        try:
            self.original_stdout = original_stdout
        except Exception as e:
            print(f"[StreamLogger] __init__ error: {e}")

    def write(self, message):
        try:
            if isinstance(message, bytes):
                message = message.decode("utf-8", errors="replace")

            self.original_stdout.write(message)
            self.original_stdout.flush()
            
            if message.strip(): 
                try:
                    event_queue.put_nowait({"type": "log", "data": message.strip()})
                except queue.Full:
                    pass
        except Exception as e:
            print(f"write error: {e}")

    def flush(self):
        try:
            self.original_stdout.flush()
        except Exception as e:
            print(f"flush error: {e}")

sys.stdout = StreamLogger(sys.stdout)
app = Flask(__name__, static_folder="static", template_folder="templates")

def monitor_status():
    try:
        last_status = {"bili": False, "yt": False, "ai_busy": False}
        while True:
            current_status = {
                "bili": getattr(crawler_bili, "is_running", False),
                "yt": getattr(crawler_yt, "is_running", False),
                "ai_busy": response.is_set()
            }
        
            if current_status != last_status:
                try:
                    event_queue.put_nowait({"type": "status", "data": json.dumps(current_status)})
                    last_status = current_status
                except queue.Full:
                    pass
        
            if int(time.time()) % 5 == 0:
                try:
                    event_queue.put_nowait({"type": "status", "data": json.dumps(current_status)})
                except queue.Full: 
                    pass

            time.sleep(0.5)
    except Exception as e:
        print(f"monitor status error: {e}")

threading.Thread(target=monitor_status, daemon=True).start()

@app.route("/")
def index() -> Response:
    try:
        return render_template("index.html")
    except Exception as e:
        print(f"index error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/config", methods=["GET", "POST"])
def config_handler() -> Response:
    try:
        if request.method == "GET":
            with open(config_file, "r", encoding="utf-8") as f:
                config = json.load(f)
            with open(role_file, "r", encoding="utf-8") as f:
                role = f.read()
            return jsonify({"config": config, "role": role})
        
        elif request.method == "POST":
            data = request.json
       
            if "config" in data:
                with open(config_file, "w", encoding="utf-8") as f:
                    json.dump(data["config"], f, indent=4, ensure_ascii=False)
            if "role" in data:
                with open(role_file, "w", encoding="utf-8") as f:
                    f.write(data["role"])
            return jsonify({"status": "success"})
    except Exception as e:
        print(f"config handler error: {e}")
        return jsonify({"error": str(e)}), 500
    
@app.route("/api/control", methods=["POST"])
def control_service() -> Response:
    try:
        action = request.json.get("action")
        service = request.json.get("service")
    
        if service == "bili":
            if action == "start":
                crawler_bili.start_bili_thread()
            elif action == "stop":
                crawler_bili.stop_bili()
        
        elif service == "yt":
            if action == "start":
                crawler_yt.start_yt_thread()
            elif action == "stop":
                crawler_yt.stop_yt()
                
        time.sleep(0.5)
        return jsonify({"status": "success", "service": service, "action": action})
    except Exception as e:
        print(f"control service error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/record/state", methods=["POST"])
def record_state() -> Response:
    try:
        action = request.json.get("action")
        if action == "lock":
            record_audio.set() 
            print("Audio Record Locked (Listening...)")
        elif action == "unlock":
            record_audio.clear() 
            print("Audio Record Unlocked")
        
        return jsonify({"status": "success", "state": action})
    except Exception as e:
        print(f"record state error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/chat/audio", methods=["POST"])
def handle_audio() -> Response:
    try:
        if "audio_file" not in request.files:
            return jsonify({"error": "No file"}), 400
    
        file = request.files["audio_file"]
        if file.filename == "":
            return jsonify({"error": "No filename"}), 400

        file.save(temp_audio_file)
        transcript = stt.process_audio_file(temp_audio_file)
        record_audio.clear()

        return jsonify({"status": "success", "transcript": transcript})
    except Exception as e:
        record_audio.clear() 
        print(f"handle audio error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/events")
def stream_events() -> Response:
    try:
        def generate():
            while True:
                try:
                    event = event_queue.get(timeout=5)
                    yield f"event: {event['type']}\ndata: {event['data']}\n\n"
                except queue.Empty:
                    yield ": keep-alive\n\n"
        return Response(generate(), mimetype="text/event-stream")
    except Exception as e:
        print(f"stream events error: {e}")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)