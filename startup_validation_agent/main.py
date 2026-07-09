import os 
from typing import TypedDict, Annotated, Any
import psycopg
from tools.tavily_tool import tavily_search
import operator
from langgraph.graph import StateGraph, START, END  
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_core.messages import (
    AnyMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
)

from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


llm = ChatGroq(
    model="llama-3.3-70b-versatile"
)



class StartupState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    startup_idea:str
    problem_validation: str
    market_research:str
    target_audience: str
    competitor_analysis:str
    final_report:str
    tool_calls: int
    llm_calls:int

def market_agent(state: StartupState):
    startup = state["startup_idea"]
    market_research = tavily_search(f"Analyze the market for the startup idea: {startup}. Include market trends, demand, target industries, growth opportunities, customer pain points, and current market outlook.")
    return {
        "market_research": market_research,
        "messages":[
            AIMessage(content=f"Market research fetched")
        ],
        "tool_calls": state.get("tool_calls", 0) + 1
    }

def competitor_agent(state: StartupState):
    startup = state["startup_idea"]
    competitor_analysis = tavily_search(f"Top competitors for {startup}, market leaders, strengths, weaknesses, unique selling points")
    return {
        "competitor_analysis": competitor_analysis,
        "messages":[
            AIMessage(content=f"Competitor Analysis Fetched")
        ], 
        "tool_calls": state.get("tool_calls", 0) + 1
    }

def startup_validation_agent(state: StartupState):
    startup = state["startup_idea"]
    market = state["market_research"]
    competitor = state["competitor_analysis"]
    startup_validation = f"""
    Analyze this startup idea: {startup}
    Market research: {market}
    Competitor Analysis: {competitor}

    Is it solving a real problem?

    Is the market demand sufficient?

    Is there a market gap?

    Should the founder pursue this idea?

    Explain your reasoning.
    
    """
    response = llm.invoke([
        SystemMessage(
            content = "You are an experienced startup advisor."
        ),
        HumanMessage(content=startup_validation)
    ])
    return {
        "problem_validation": response.content,
        "messages":[response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

def target_audience(state: StartupState):
    startup = state["startup_idea"]
    market = state["market_research"]
    validation = state["problem_validation"]
    target_aud = f"""
    Analyze this startup idea: {startup}
    Market research: {market}
    startup validation point: {validation}
    Identify the primary and secondary target audiences.

    For each audience explain:

    - Why they need this product
    - Their biggest pain points
    - Their willingness to pay
    """
    response = llm.invoke([
        SystemMessage(
            content = "You are a target audience expert. List the ideal customer demographics, psychographics, and top 3 pain points for the user's product in short bullets."
        ),
        HumanMessage(content=target_aud)
    ])
    return {
        "target_audience": response.content,
        "messages":[response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

def final_report_agent(state: StartupState):
    startup = state["startup_idea"]
    market = state["market_research"]
    competitor = state["competitor_analysis"]
    validation = state["problem_validation"]
    target_aud = state["target_audience"]
    final_prompt = f"""
    You are an experienced startup consultant.

    Using all the information below, generate a professional startup validation report.

    Startup Idea: {startup}

    Market Research: {market}

    Competitor Analysis: {competitor}

    Problem Validation:  {validation}

    Target Audience: {target_aud}

    Generate the report using the following sections:

    1. Executive Summary

    2. Market Overview

    3. Competitor Analysis Summary

    4. Problem Validation

    5. Target Audience

    6. Final Recommendation

    7. Startup Score (out of 10)
    """
    response = llm.invoke([
    SystemMessage(
        content = """You are an experienced startup consultant. Using the provided information (Idea, Research, Competitors, Validation, Audience), generate a professional validation report.
    Structure it strictly into these sections: 1. Executive Summary, 2. Market Overview, 3. Competitor Analysis Summary, 4. Problem Validation, 5. Target Audience, 6. Final Recommendation, 7. Startup Score (out of 10)."""
    ),
    HumanMessage(content=final_prompt)
])
    return {
        "final_report": response.content,
        "messages":[response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }

graph = StateGraph(StartupState)
graph.add_node("market_agent", market_agent)
graph.add_node("competitor_agent", competitor_agent)
graph.add_node("startup_validation_agent", startup_validation_agent)
graph.add_node("target_audience", target_audience)
graph.add_node("final_report_agent", final_report_agent)

graph.add_edge(START, "market_agent")
graph.add_edge("market_agent", "competitor_agent")
graph.add_edge("competitor_agent", "startup_validation_agent")
graph.add_edge("startup_validation_agent", "target_audience")
graph.add_edge("target_audience", "final_report_agent")
graph.add_edge("final_report_agent", END) 

_conn = psycopg.connect(DATABASE_URL, autocommit=True)
checkpointer = PostgresSaver(_conn)
checkpointer.setup()
app = graph.compile(checkpointer=checkpointer)

if __name__ =="__main__":
    config = {
        "configurable":{
            "thread_id": "user_ayush12"
        }
    }
    user_input = input("Enter startup idea: ")
    result = app.invoke(
        {
            "messages":[
                HumanMessage(content=user_input)
            ],
            "startup_idea": user_input,
            "market_research": "",
            "competitor_analysis": "",
            "problem_validation": "",
            "target_audience": "",
            "final_report": "",
            "llm_calls": 0,
            "tool_calls": 0 
        },
        config = config
    )
    print("\nFINAL RESPONSE:\n")
    print(result["final_report"])