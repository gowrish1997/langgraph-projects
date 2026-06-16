import uuid
from dotenv import load_dotenv

from supervisor import create_supervisor_agent

load_dotenv()

def stream_response(agent,query,config):
    for event in agent.stream({"messages": [{"role": "user", "content": query}]}, config=config):
        for update in event.values():
            if isinstance(update,dict):
                for message in update.get("messages", []):
                    # Check and print tool call
                    if hasattr(message, "tool_calls") and message.tool_calls:
                        for tool_call in message.tool_calls:
                            print(f"\n🔧 Calling: {tool_call['name']}")
                    elif hasattr(message, "text") and message.text:
                        if message.__class__.__name__ == "AIMessage":
                            print(f"\n🤖 Assistant:\n{message.text}")

def main():
    supervisor = create_supervisor_agent("openai:gpt-4o-mini")
    thread_id=str(uuid.uuid4())
    config={"configurable":{"thread_id":thread_id}}
    while True:
        user_input = input("You: ")
        if user_input.lower() == "exit":
            break
        if user_input=="new":
            thread_id=str(uuid.uuid4())
            config={"configurable":{"thread_id":thread_id}}
            continue
        if not user_input:
            continue
        stream_response(supervisor,user_input,config)


if __name__ == "__main__":
    main()
