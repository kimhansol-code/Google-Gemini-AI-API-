"""
LangGraph 순환 그래프 에이전트
사용자 질문에 따라 툴을 실행하거나 답변을 생성하는 순환 그래프를 구현합니다.
"""

from typing import TypedDict, Annotated, Sequence, Literal
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import operator

from app.services.llm import get_chat_model
from app.services.tools import get_tools


class AgentState(TypedDict):
    """에이전트 상태 정의"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    tool_calls_made: list  # 실행된 툴 목록 추적


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """
    에이전트가 계속해야 하는지 결정합니다.
    
    마지막 메시지에 툴 호출이 있으면 "tools"를 반환하고,
    그렇지 않으면 "end"를 반환합니다.
    
    Args:
        state: 현재 에이전트 상태
        
    Returns:
        다음 노드 이름 ("tools" 또는 "end")
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    # AI 메시지에 툴 호출이 있는지 확인
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    
    return "end"


def call_model(state: AgentState) -> dict:
    """
    GPT 모델을 호출하여 응답을 생성합니다.
    
    Args:
        state: 현재 에이전트 상태
        
    Returns:
        업데이트된 상태 딕셔너리
    """
    messages = state["messages"]
    
    # 툴이 바인딩된 모델 가져오기
    tools = get_tools()
    model = get_chat_model()
    model_with_tools = model.bind_tools(tools)
    
    # 모델 호출
    response = model_with_tools.invoke(messages)
    
    # 툴 호출 추적
    tool_calls_made = state.get("tool_calls_made", [])
    if hasattr(response, "tool_calls") and response.tool_calls:
        for tool_call in response.tool_calls:
            tool_calls_made.append(tool_call["name"])
    
    return {
        "messages": [response],
        "tool_calls_made": tool_calls_made
    }


def create_agent_graph():
    """
    LangGraph 에이전트 그래프를 생성합니다.
    
    그래프 구조:
    1. agent: GPT 모델이 사용자 입력을 처리
    2. tools: 필요시 툴 실행
    3. agent로 순환하여 툴 결과 처리
    4. 최종 응답 생성 후 종료
    
    Returns:
        CompiledGraph: 컴파일된 에이전트 그래프
    """
    # 툴 노드 생성
    tools = get_tools()
    tool_node = ToolNode(tools)
    
    # 그래프 정의
    workflow = StateGraph(AgentState)
    
    # 노드 추가
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", tool_node)
    
    # 시작 노드 설정
    workflow.set_entry_point("agent")
    
    # 조건부 엣지 추가: agent -> tools 또는 END
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )
    
    # tools -> agent (순환)
    workflow.add_edge("tools", "agent")
    
    # 그래프 컴파일
    app = workflow.compile()
    
    return app


async def run_agent(user_message: str) -> dict:
    """
    에이전트를 실행하여 사용자 메시지에 응답합니다.
    
    Args:
        user_message: 사용자 입력 메시지
        
    Returns:
        dict: 응답과 실행된 툴 정보
    """
    graph = create_agent_graph()
    
    # 초기 상태 설정
    initial_state = {
        "messages": [HumanMessage(content=user_message)],
        "tool_calls_made": []
    }
    
    # 그래프 실행
    final_state = await graph.ainvoke(initial_state)
    
    # 마지막 AI 메시지 추출
    messages = final_state["messages"]
    last_ai_message = None
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and msg.content:
            last_ai_message = msg
            break
    
    response_text = last_ai_message.content if last_ai_message else "응답을 생성할 수 없습니다."
    
    return {
        "response": response_text,
        "tool_calls": final_state.get("tool_calls_made", [])
    }


def run_agent_sync(user_message: str) -> dict:
    """
    에이전트를 동기적으로 실행합니다.
    
    Args:
        user_message: 사용자 입력 메시지
        
    Returns:
        dict: 응답과 실행된 툴 정보
    """
    graph = create_agent_graph()
    
    # 초기 상태 설정
    initial_state = {
        "messages": [HumanMessage(content=user_message)],
        "tool_calls_made": []
    }
    
    # 그래프 실행
    final_state = graph.invoke(initial_state)
    
    # 마지막 AI 메시지 추출
    messages = final_state["messages"]
    last_ai_message = None
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and msg.content:
            last_ai_message = msg
            break
    
    response_text = last_ai_message.content if last_ai_message else "응답을 생성할 수 없습니다."
    
    return {
        "response": response_text,
        "tool_calls": final_state.get("tool_calls_made", [])
    }
