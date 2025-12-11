from threading import Event

config_file = "config.json"
role_file = "role.txt"
temp_audio_file = "temp_web_input.webm"
memory_file = "memory.json"

response = Event()
record_audio = Event()