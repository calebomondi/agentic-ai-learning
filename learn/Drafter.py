#!/home/mokuaxv/agentia/learn/venv/bin/python3

import re
import json
from typing import Annotated, Sequence, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, ToolMessage, SystemMessage, AIMessage, HumanMessage
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END

load_dotenv()

document_content = ""

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

@tool
def update(content: str) -> str:
    """Updates the document with the provided content."""

    global document_content
    document_content = content
    return f"Document has been updated successfully! The current content is: \n{document_content}"

@tool
def save(filename: str) -> str:
    """Save the current document to a text file and finish the process.
    
    Args:
        filename: Name for the text file.
    """

    global document_content

    if not filename.endswith('.txt'):
        filename = f"{filename}.txt"

    try:
        with open(filename, 'w') as file:
            file.write(document_content)
        print(f"Document has been saved to: {filename}")
        return f"Document has been saved successfully to {filename}"
    
    except Exception as e:
        return f"Error saving document: {str(e)}"


tools = {"update": update, "save": save}
agent = ChatGroq(model="llama-3.3-70b-versatile")


def agent_node(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content=f"""
        You are Drafter, a helpful writing assistant. You help users create, update, and save documents.
        You have tools available to call by outputting a function call in your response.
        
        When you need to update the document content, output this exact format:
        FUNCTION_CALL: update | {{"content": "the full updated content here"}}
        
        When the user wants to save and finish, output this exact format:
        FUNCTION_CALL: save | {{"filename": "desired_filename"}}
        
        Current document content: {document_content}
    """)

    if not state["messages"]:
        print("\n📝 Welcome to Drafter! What would you like to create?")

    user_input = input("\nWhat would you like to do with this document? ")
    print(f"\n👤 USER: {user_input}")
    user_message = HumanMessage(content=user_input)

    all_messages = [system_prompt] + list(state["messages"]) + [user_message]
    response = agent.invoke(all_messages)

    content = response.content
    print(f"\n🤖 AI: {content}")

    func_match = re.search(
        r'FUNCTION_CALL:\s*(\w+)\s*\|\s*(\{.*?\})',
        content,
        re.DOTALL
    )

    if func_match:
        func_name = func_match.group(1)
        try:
            func_args = json.loads(func_match.group(2))
        except json.JSONDecodeError as e:
            tool_message = ToolMessage(content=f"Error parsing arguments: {e}", tool_call_id=func_name)
            return {"messages": [user_message, response, tool_message]}

        if func_name in tools:
            result = tools[func_name].invoke(func_args)
            print(f"\n⛏️ TOOL RESULT: {result}")
            tool_message = ToolMessage(content=result, tool_call_id=func_name)
            return {"messages": [user_message, response, tool_message]}
        else:
            tool_message = ToolMessage(content=f"Unknown tool: {func_name}", tool_call_id=func_name)
            return {"messages": [user_message, response, tool_message]}

    return {"messages": [user_message, response]}


def should_continue(state: AgentState) -> AgentState:
    messages = state["messages"]

    if not messages:
        return "continue"
    
    for message in reversed(messages):
        if (isinstance(message, ToolMessage) and 
            "saved" in message.content.lower() and
            "document" in message.content.lower()):
            return "end"
    
    return "continue"


def print_messages(messages):
    if not messages:
        return
    
    for message in messages[-3:]:
        if isinstance(message, ToolMessage):
            print(f"\n⛏️ TOOL RESULT: {message.content}")


graph = StateGraph(AgentState)

graph.add_node("agent", agent_node)

graph.set_entry_point("agent")

graph.add_conditional_edges(
    "agent",
    should_continue,
    {
        "continue": "agent",
        "end": END
    }
)

app = graph.compile()

def run_document_agent():
    print("\n ===== DRAFTER =====")
    
    state = {"messages": []}
    
    for step in app.stream(state, stream_mode="values"):
        if "messages" in step:
            print_messages(step["messages"])
    
    print("\n ===== DRAFTER FINISHED =====")

if __name__ == "__main__":
    run_document_agent()
