import requests

def emotion(emotion: str) -> str:
    try:
        url = "http://127.0.0.1:5005/animation"  
        payload = {"emotion": emotion}
        response = requests.post(url, json=payload)

        if response.status_code != 200:
            return f"send emotion error {response.status_code}: {response.text}"
        else:
            return response.json()["message"]
    except Exception as e:
        return f"send emotion error: {e}"

def chat(text: str):
    try:
        url = "http://127.0.0.1:5005/chat/"  
        payload = {"content": text}
        response = requests.post(url, json=payload)
        
        if response.status_code != 200:
            print(f"send chat error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"send chat error: {e}")