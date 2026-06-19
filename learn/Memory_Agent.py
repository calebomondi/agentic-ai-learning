#!/home/mokuaxv/agentia/learn/venv/bin/python3

# from typing import List, TypedDict, Union
# from langchain_core.messages import HumanMessage, AIMessage
# from langchain_groq import ChatGroq
# from langgraph.graph import StateGraph, END, START
# from dotenv import load_dotenv

# load_dotenv()

# class AgentState(TypedDict):
#     messages: List[Union[HumanMessage, AIMessage]]

# llm = ChatGroq(model="llama-3.1-8b-instant")

# def process(state: AgentState) -> AgentState:
#     response = llm.invoke(state["messages"])
#     state["messages"].append(AIMessage(content=response.content))
#     print(f"\nAI: {response.content}")
#     return state

# graph = StateGraph(AgentState)

# graph.add_node("process", process)
# graph.add_edge(START, "process")
# graph.add_edge("process", END)
# agent = graph.compile()

# conversation_history = []

# user_input = input("Enter: ")
# while user_input != "exit":
#     conversation_history.append(HumanMessage(content=user_input))
#     result = agent.invoke({"messages": conversation_history})
#     conversation_history = result["messages"]
#     user_input = input("Enter: ")

# with open("logging.txt", "w") as file:
#     file.write("Your Conversation History: \n")

#     for message in conversation_history:
#         if isinstance(message, HumanMessage):
#             file.write(f"You: {message.content}\n")
#         elif isinstance(message, AIMessage):
#             file.write(f"AI: {message.content}\n\n")
#     file.write("End of Conversation!")

# print("Conversation saved to logging.txt")

import os
from typing import TypedDict, List, Union
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv

load_dotenv()

class AgentState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]

llm = ChatGroq(model="llama-3.3-70b-versatile")

def process(state: AgentState) -> AgentState:
    """This node will solve the request you input"""
    response = llm.invoke(state["messages"])

    state["messages"].append(AIMessage(content=response.content)) 
    print(f"\nAI: {response.content}")
    print("CURRENT STATE: ", state["messages"])

    return state

graph = StateGraph(AgentState)
graph.add_node("process", process)
graph.add_edge(START, "process")
graph.add_edge("process", END) 
agent = graph.compile()


conversation_history = []

user_input = input("Enter: ")
while user_input.lower() != "exit":
    conversation_history.append(HumanMessage(content=user_input))
    try:
        result = agent.invoke({"messages": conversation_history})
    except Exception as e:
        print(f"Error: {e}")
        break
    conversation_history = result["messages"]
    user_input = input("Enter: ")


with open("logging.txt", "w") as file:
    file.write("Your Conversation Log:\n")
    
    for message in conversation_history:
        if isinstance(message, HumanMessage):
            file.write(f"You: {message.content}\n")
        elif isinstance(message, AIMessage):
            file.write(f"AI: {message.content}\n\n")
    file.write("End of Conversation\n")

print("Conversation saved to logging.txt")


# llama-3.3-70b-versatile	ChatGroq(model="llama-3.3-70b-versatile")
# llama-3.1-8b-instant	    ChatGroq(model="llama-3.1-8b-instant")
# mixtral-8x7b-32768	    ChatGroq(model="mixtral-8x7b-32768")
# gemma2-9b-it	            ChatGroq(model="gemma2-9b-it")