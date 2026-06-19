#!/home/mokuaxv/agentia/learn/venv/bin/python3

"""
ReAct (Reasoning + Acting) Agent

Implements the ReAct pattern using LangGraph: the LLM reasons about what
action to take, calls the appropriate tool, observes the result, then
reasons again — looping until it can answer the user directly.

Flow:
  User Input -> myAgent (LLM decides) -> tools (if tool_call) -> myAgent -> ...
                                                                   -> END (if no tool_call)
"""

from typing import Annotated, Sequence, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, ToolMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

"""Load environment variables from .env (e.g. GROQ_API_KEY)"""
load_dotenv()


class AgentState(TypedDict):
    """
    The shared state passed between graph nodes.
      messages: the full conversation history (human + AI + tool messages).
                `add_messages` tells LangGraph to append new messages rather
                than overwrite the list.
    """
    messages: Annotated[Sequence[BaseMessage], add_messages]


@tool
def add(a: int, b: int):
    """Adds two numbers together."""
    return a + b


@tool
def subtract(a: int, b: int):
    """Subtracts the second number from the first."""
    return a - b


@tool
def multiply(a: int, b: int):
    """Multiplies two numbers together."""
    return a * b


"""
Bind the tools to the LLM so it knows they exist and can request them.
  - `bind_tools(tools)` injects tool definitions into every LLM call.
  - The LLM may respond with a tool_call (function name + args) instead
    of a plain text answer.
"""
tools = [add, subtract, multiply]
agent = ChatGroq(model="llama-3.3-70b-versatile").bind_tools(tools)


def model_call(state: AgentState) -> AgentState:
    """
    Node: myAgent — the "brain" of the agent.

    Called every time the graph enters this node.
      1. Prepends a system prompt to set the LLM's behaviour.
      2. Invokes the bound LLM with the full conversation history.
      3. Returns the LLM's response (which may include tool_calls).
    """
    system_prompt = SystemMessage(content=
        "You are my AI assistant, please answer my query to the best of your ability"
    )
    response = agent.invoke([system_prompt] + state["messages"])
    return {"messages": [response]}


def should_continue(state: AgentState):
    """
    Edge condition that decides which node to go to NEXT after myAgent runs.

    Returns:
      "end"      if the LLM answered directly (no tool_calls)
      "continue" if the LLM wants to call a tool
    """
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:
        return "end"
    else:
        return "continue"


"""
Build the graph

Nodes:
  myAgent  — the LLM reasoning step
  tools    — executes whatever tool the LLM requested

Edges:
  START -> myAgent
  myAgent -> (conditional) -> tools  (if LLM requested a tool)
                           -> END    (if LLM answered directly)
  tools -> myAgent (loop back so LLM can see the tool result)
"""
graph = StateGraph(AgentState)

graph.add_node("myAgent", model_call)

tool_node = ToolNode(tools=tools)
graph.add_node("tools", tool_node)

graph.add_conditional_edges(
    "myAgent",
    should_continue,
    {
        "continue": "tools",
        "end": END
    }
)
graph.add_edge("tools", "myAgent")

graph.set_entry_point("myAgent")

app = graph.compile()


def print_stream(stream):
    """
    Iterates over the streamed graph execution and pretty-prints each
    message produced by the last node that ran.
    """
    for s in stream:
        message = s["messages"][-1]
        if isinstance(message, tuple):
            print(message)
        else:
            message.pretty_print()


"""
Entry point

Starts the agent with a user query. The graph will:
  1. myAgent: LLM reasons and decides to call multiply(_, _)
  2. tools:   executes multiply
  3. myAgent: LLM sees the result, reasons, and answers directly
  4. END
"""
inputs = {"messages": [("user", "Add 40 and 12, then multiply the result by 6")]}
print_stream(app.stream(inputs, stream_mode="values"))
