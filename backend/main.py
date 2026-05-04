from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from backend.chatbot import agent, system_message
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    history: list = []


def convert_history(history):
    messages = []

    for msg in history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "ai":
            messages.append(AIMessage(content=msg["content"]))
        elif msg["role"] == "system":
            messages.append(SystemMessage(content=msg["content"]))

    return messages


@app.post("/chat")
def chat(req: ChatRequest):
    messages = convert_history(req.history)

    # ensure system message exists
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages.insert(0, system_message)

    state = {
        "messages": messages,
        "user_input": req.message
    }

    result = agent.invoke(state)

    response_messages = []

    for msg in result["messages"]:
        if isinstance(msg, HumanMessage):
            role = "user"
        elif isinstance(msg, AIMessage):
            role = "ai"
        else:
            role = "system"

        response_messages.append({
            "role": role,
            "content": msg.content
        })

    return {"messages": response_messages}
