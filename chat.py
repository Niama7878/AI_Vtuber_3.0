from dotenv import load_dotenv
from typing import Iterator, List, Dict, Union
import os
import requests
import json
from tts import stream_speech
from tools import TOOL_DEFINITIONS, execute_tool
from common import config_file, role_file, response
from send_to_unity import chat

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") 

HEADERS = {
    "Authorization": f"Bearer {OPENAI_API_KEY}",
    "Content-Type": "application/json"
}

conversation_history = []
conversation_turns = 0
tool_messages = []

def response_api(messages: List[Dict[str, Union[str, list]]]) -> Iterator[str]:
    global tool_messages
    try:
        url = "https://api.openai.com/v1/responses"
        data = {
            "model": "gpt-4.1-mini",
            "input": messages,
            "tools": TOOL_DEFINITIONS,
            "stream": True
        }

        with requests.post(url, headers=HEADERS, json=data, stream=True) as response:
            if response.status_code != 200:
                print(f"response api error {response.status_code}: {response.text}")
                return

            for line in response.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data: "):
                    continue

                content = line[len("data: "):]
                event = json.loads(content)

                if event.get("type") == "response.output_item.added":
                    item = event["item"]
                    call_id = item.get("call_id")
                    name = item.get("name")

                if event.get("type") == "response.function_call_arguments.done":
                    arguments = json.loads(event["arguments"]) 
        
                    if name == "memory_tool":
                        tool_name = arguments["name"]
                        args = arguments["text"]
                    elif name == "message_selection_tool":
                        tool_name = name
                        args = {
                            "decision": arguments["decision"], 
                            "selected_message": arguments["selected_message"]
                        }
                    elif name == "reply_with_emotion_tool":
                        tool_name = name
                        args = arguments["emotion"]
                    
                    print(f"Model request invokes the tool: {tool_name} - {args}")
                    result = execute_tool(tool_name, args)
                    print(f"Tool execution result: {result}")
                    
                    tool_call = {
                        "type": "custom_tool_call",
                        "input": str(arguments),
                        "call_id": call_id,
                        "name": name
                     
                    }
                    tool_call_output = {
                        "type": "custom_tool_call_output",
                        "call_id": call_id,
                        "output": result
                    }
                    tool_messages.append(tool_call)
                    tool_messages.append(tool_call_output)
                 
                    yield "function_call"
                    break

                elif event.get("type") == "response.output_text.done":
                    break

                elif event.get("type") == "response.output_text.delta":
                    yield event.get("delta", "")
    except Exception as e:
        print(f"response api error: {e}")

def chat_with_memory(user_text: str):
    try:
        global conversation_history, conversation_turns
        response.set()

        with open(config_file, "r", encoding="utf-8") as f:
            conversation_limit = json.load(f)["conversation_limit"]

        with open(role_file, "r", encoding="utf-8") as f:
            role = f.read() 

        system_prompt = {
            "role": "system",
            "content": [{
                "type": "input_text",
                "text": role
            }]
        }
        
        if user_text == "function_call":
            user_message = None
            messages = [system_prompt] + conversation_history
        else:
            user_message = {"role": "user", "content": [{"type": "input_text", "text": user_text}]}
            messages = [system_prompt] + conversation_history + [user_message]

        response_text = ""
        text_buffer = ""

        for chunk in response_api(messages):
            response_text += chunk
            if response_text == "function_call":
                break
            text_buffer += chunk
            if chunk.endswith(('.', '!', '?', '\n')):
                print(text_buffer) 
                chat(text_buffer)
                stream_speech(text_buffer)
                text_buffer = ""

        if not response_text:
            return
        
        if user_message:
            conversation_history.append(user_message)

        if response_text != "function_call":
            conversation_history.append({"role": "assistant", "content": [{"type": "output_text", "text": response_text}]})
            conversation_turns += 1

            if conversation_turns >= conversation_limit:
                print("The conversation limit has been reached, so the session has been reset.")
                conversation_history.clear()
                conversation_turns = 0

            response.clear()
        else:
            conversation_history.extend(tool_messages)

            if conversation_history[-1]["output"] != "No reply message selected":
                chat_with_memory(response_text)
            else:
                response.clear()
    except Exception as e:
        print(f"chat with memory error: {e}")