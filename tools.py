from memory import retrieve_memory, add_memory
from send_to_unity import emotion

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "name": "message_selection_tool",
        "description": (
            "CRITICAL: This is the FIRST step for ANY interaction involving chat logs. "
            "You are a streamer receiving a batch of comments. You CANNOT reply to the batch directly. "
            "You MUST use this tool to filter noise and select ONE specific message to focus on. "
            "1. Analyze all input messages. "
            "2. Ignore spam, emojis, or nonsense (e.g., 'aaa', '???'). "
            "3. Decision: 'reply' if there is a meaningful question/interaction, otherwise 'no_reply'. "
            "4. If 'reply', copy the EXACT content of the chosen message to 'selected_message'."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "decision": {
                    "type": "string",
                    "enum": ["reply", "no_reply"],
                    "description": "Set to 'reply' to respond to a user. Set to 'no_reply' if inputs are just noise."
                },
                "selected_message": {
                    "type": "string",
                    "description": "The exact text content of the user message you decided to reply to. Empty if no_reply."
                }
            },
            "required": ["decision", "selected_message"]
        }
    },
    {
        "type": "function",
        "name": "memory_tool",
        "description": (
            "Long-term memory interface. Use this to simulate a human brain. "
            "Usage Rules: "
            "1. 'memory_save': Call this IMMEDIATELY when the user tells you a new fact about themselves (e.g., 'I have a cat', 'My name is Bob'). "
            "2. 'memory_retrieve': Call this when the user asks a question requiring context you might have forgotten (e.g., 'Do you remember my pet?', 'What did we talk about?')."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "enum": ["memory_retrieve", "memory_save"],
                    "description": "Action type."
                },
                "text": {
                    "type": "string",
                    "description": "For 'save': The fact to store. For 'retrieve': The keyword/topic to search."
                }
            },
            "required": ["name", "text"]
        }
    },
    {
        "type": "function",
        "name": "reply_with_emotion_tool",
        "description": (
            "MANDATORY: You are an animated avatar. You cannot speak without showing an expression. "
            "EVERY time you generate a text response to the user, you MUST call this tool simultaneously to set your face animation. "
            "Choose the emotion that best matches the tone of your reply."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "emotion": {
                    "type": "string",
                    "enum": ["Unhappy", "Nervous", "Excited", "Shy", "Sad", "Love"],
                    "description": "The facial expression trigger."
                }
            },
            "required": ["emotion"]
        }
    }
]

def execute_tool(tool_name: str, args: any) -> str:
    try:
        
        if tool_name == "memory_retrieve":
            results = retrieve_memory(args)
            if isinstance(results, list):
                results = "\n".join(results)
                return f"[Memory Search Result]: {results}"
            
        elif tool_name == "memory_save":
            return add_memory(args)

        elif tool_name == "message_selection_tool":
            if args["decision"] == "reply":
                return f"User message selected: '{args['selected_message']}'. Now, generate a response to this specific message."
            else:
                return "No reply message selected"
            
        elif tool_name == "reply_with_emotion_tool":
            return emotion(args)
        
        else:
            return f"Unknown tool {tool_name}"
    except Exception as e:
        return f"execute tool error: {e}"