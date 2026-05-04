from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph.message import add_messages
import os
from dotenv import load_dotenv
from typing import Sequence, TypedDict, Annotated
from langchain_openai import ChatOpenAI

load_dotenv()

llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0
)


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user_input: str


def user_input_node(state: AgentState) -> AgentState:
    return {"messages": [HumanMessage(content=state["user_input"])]}


def answer_node(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]

    if last_message.content.lower() == "exit":
        return {"messages": [AIMessage(content="Thank you for interaction")]}

    response = llm.invoke(state["messages"])
    return {"messages": [AIMessage(content=response.content)]}


graph = StateGraph(AgentState)

graph.add_node("node", user_input_node)
graph.add_node("llm", answer_node)

graph.add_edge(START, "node")
graph.add_edge("node", "llm")
graph.add_edge("llm", END)

agent = graph.compile()

system_message = SystemMessage(content="""
You are Lia, a professional AI assistant.
Give clear, concise, and professional answers.
""")
