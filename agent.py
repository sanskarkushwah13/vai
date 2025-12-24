import os
import json
import operator
from typing import Annotated, List, TypedDict, Dict, Union
from dotenv import load_dotenv

# Core LangChain & Graph
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, ToolMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END

load_dotenv()

# --- 1. LOCAL DATA & SAFE PERSISTENT MEMORY ---
MEMORY_FILE = "user_memory.json"

LOCAL_SCHEME_DB = {
    "Uttar Pradesh": {
        "Women": ["Kanya Sumangala Yojana", "Bhagya Laxmi Yojana"],
        "Farmers": ["UP Kisan Karj Rahat Yojana"],
        "General": ["UP Ration Card"]
    },
    "Maharashtra": {
        "Women": ["Majhi Ladki Bahin Yojana"],
        "Seniors": ["Sanjay Gandhi Niradhar Anudan"],
        "General": ["Maharashtra Employment Guarantee"]
    },
    "Central": {
        "Health": ["Ayushman Bharat PM-JAY"],
        "Pension": ["Atal Pension Yojana", "PM Vaya Vandana"],
        "Farmers": ["PM-KISAN Samman Nidhi"]
    }
}

def get_memory():
    if not os.path.exists(MEMORY_FILE) or os.stat(MEMORY_FILE).st_size == 0:
        initial_data = {"age": None, "income": None, "state": "General", "category": "General"}
        with open(MEMORY_FILE, "w", encoding='utf-8') as f:
            json.dump(initial_data, f, indent=4)
        return initial_data
    try:
        with open(MEMORY_FILE, "r", encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        initial_data = {"age": None, "income": None, "state": "General", "category": "General"}
        with open(MEMORY_FILE, "w", encoding='utf-8') as f:
            json.dump(initial_data, f, indent=4)
        return initial_data

def save_memory(data):
    current = get_memory()
    for key, value in data.items():
        if value is not None and value != "" and value != "आपकी आयु":
            current[key] = value
    with open(MEMORY_FILE, "w", encoding='utf-8') as f:
        json.dump(current, f, indent=4)

# --- 2. TOOLS ---
@tool
def check_eligibility(income: int, age: int, state_name: str, category: str = "General"):
    """
    सरकारी योजनाओं की पात्रता जांचता है।
    नोट: 'income' और 'age' केवल नंबर होने चाहिए।
    """
    eligible = []
    # Logic for Central and Local Data
    if age >= 60: eligible.extend(LOCAL_SCHEME_DB["Central"]["Pension"])
    if income < 300000: eligible.extend(LOCAL_SCHEME_DB["Central"]["Health"])
    
    state_data = LOCAL_SCHEME_DB.get(state_name, LOCAL_SCHEME_DB["Uttar Pradesh"])
    eligible.extend(state_data.get(category, state_data.get("General", [])))
    
    res = list(set(eligible))
    return f"पात्र योजनाएं: {', '.join(res)}" if res else "कोई योजना नहीं मिली।"

# --- 3. AGENT STATE ---
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]

# --- 4. NODES ---
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
llm_with_tools = llm.bind_tools([check_eligibility])



def planner(state: AgentState):
    mem = get_memory()
    # Fixed variable name and improved instructions
    sys_prompt = SystemMessage(content=f"""
    आप एक सरकारी सहायक हैं। वर्तमान स्मृति: {mem}
    नियम:
    1. हमेशा हिंदी में उत्तर दें।
    2. 'check_eligibility' तभी कॉल करें जब 'age' और 'income' असली नंबर हों।
    3. यदि आयु गायब है, तो टूल कॉल न करें, बल्कि पूछें: "आपकी आयु क्या है?"
    """)
    try:
        response = llm_with_tools.invoke([sys_prompt] + state['messages'])
        return {"messages": [response]}
    except Exception as e:
        print(f"!!! DEBUG ERROR: {e}")
        return {"messages": [AIMessage(content="तकनीकी समस्या है। कृपया फिर से बोलें।")]}

def executor(state: AgentState):
    last_msg = state['messages'][-1]
    tool_msgs = []
    if hasattr(last_msg, 'tool_calls'):
        for t in last_msg.tool_calls:
            # Data Type Validation
            args = t['args']
            if isinstance(args.get('age'), int) and isinstance(args.get('income'), int):
                save_memory(args)
                result = check_eligibility.invoke(args)
                tool_msgs.append(ToolMessage(tool_call_id=t['id'], content=str(result)))
            else:
                tool_msgs.append(ToolMessage(tool_call_id=t['id'], content="Error: Age/Income must be numbers."))
    return {"messages": tool_msgs}

def evaluator(state: AgentState):
    return state

# --- 5. GRAPH ---
workflow = StateGraph(AgentState)
workflow.add_node("planner", planner)
workflow.add_node("executor", executor)
workflow.add_node("evaluator", evaluator)
workflow.set_entry_point("planner")
workflow.add_conditional_edges("planner", lambda x: "executor" if x["messages"][-1].tool_calls else "evaluator")
workflow.add_edge("executor", "planner")
workflow.add_edge("evaluator", END)
agent_app = workflow.compile()