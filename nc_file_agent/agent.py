import json
import os
from typing import List, Literal

from dotenv import load_dotenv
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from typing_extensions import TypedDict

from nc_file_agent.constants import ENV_VAR_OPENAI_API_KEY
from nc_file_agent.logging_utils import setup_logger
from nc_file_agent.tools import get_tools

load_dotenv(".env")

NODE_ANSWER_USER_QUERY: str = "answer_user_query"
NODE_CALL_TOOLS: str = "call_tools"


logger = setup_logger(__name__)


class MyState(TypedDict):
    user_query: str
    chat_history: List[BaseMessage]
    response: str


TOOLS: List[BaseTool] = get_tools()
NAME_2_TOOL = {t.name: t for t in TOOLS}


def get_gpt_model() -> ChatOpenAI:
    return ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        max_tokens=None,
        timeout=None,
        max_retries=2,
        api_key=os.environ[ENV_VAR_OPENAI_API_KEY],
    )


def answer_user_query(state: MyState):
    user_query = state["user_query"]
    messages = state.get("chat_history", [])
    if not messages:
        messages = [
            SystemMessage("You are a helpful assistant."),
            HumanMessage(user_query),
        ]
    llm = get_gpt_model().bind_tools(tools=TOOLS)
    ai_message = llm.invoke(messages)
    response = ai_message.content
    messages.append(ai_message)
    return {"response": response, "chat_history": messages}


def call_tools(state: MyState) -> dict:
    messages = state["chat_history"]
    last_message = messages[-1]
    tool_calls = last_message.tool_calls
    for tool_call in tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_call_id = tool_call["id"]
        tool_to_invoke = NAME_2_TOOL[tool_name]
        logger.info(
            f"calling tool {tool_name} with args {json.dumps(tool_args, indent=2)}"
        )
        try:
            output = tool_to_invoke.invoke(tool_args)
        except Exception as e:
            output = (
                f"error occured when calling tool: '{tool_name}' with args: {tool_args} \n"
                f"error details: {str(e)}"
            )
            logger.warning(output)
        tool_message = ToolMessage(output, tool_call_id=tool_call_id)
        messages.append(tool_message)
    return {"messages": messages}


def what_should_you_do(state: MyState) -> Literal["tool_calls", "finish"]:
    messages = state["chat_history"]
    last_message = messages[-1]
    res: Literal["tool_calls", "finish"] = "finish"
    if isinstance(last_message, AIMessage):
        if last_message.tool_calls:
            res = "tool_calls"

    return res


def build_graph() -> CompiledStateGraph:
    workflow = StateGraph(MyState)
    workflow.add_node(NODE_ANSWER_USER_QUERY, answer_user_query)
    workflow.add_node(NODE_CALL_TOOLS, call_tools)
    workflow.add_edge(START, NODE_ANSWER_USER_QUERY)
    workflow.add_edge(NODE_CALL_TOOLS, NODE_ANSWER_USER_QUERY)
    workflow.add_conditional_edges(
        NODE_ANSWER_USER_QUERY,
        what_should_you_do,
        path_map={"finish": END, "tool_calls": NODE_CALL_TOOLS},
    )
    workflow.add_edge(NODE_ANSWER_USER_QUERY, END)
    return workflow.compile()


graph = build_graph()
