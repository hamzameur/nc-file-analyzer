from typing import List

import streamlit as st
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from nc_file_agent.agent import MyState, graph
from nc_file_agent.logging_utils import setup_logger

st.set_page_config(page_title="NC File Analyzer")
st.title("NC File Analysis Agent")

logger = setup_logger(__name__)

if "messages" not in st.session_state:
    st.session_state.messages = []


def display_messages(messages: List[BaseMessage]):
    for message in messages:
        if isinstance(message, HumanMessage):
            st.chat_message("human").markdown(message.content)
        elif isinstance(message, AIMessage):
            if not message.tool_calls:
                st.chat_message("ai").markdown(message.content)


if st.session_state.messages:
    display_messages(messages=st.session_state.messages)

if prompt := st.chat_input("What is up?"):
    st.chat_message("user").markdown(prompt)

    with st.spinner("Thinking..."):
        chat_history = None
        if st.session_state.messages:
            chat_history = st.session_state.messages
        if chat_history:
            chat_history.append(HumanMessage(prompt))
        agent_input = MyState(
            user_query=prompt,
            chat_history=chat_history.copy() if chat_history else None,
        )
        agent_response = graph.invoke(agent_input)
        updated_chat_history = agent_response["chat_history"]
        if chat_history:
            new_messages = updated_chat_history[len(chat_history) :]
        else:
            new_messages = updated_chat_history[2:]
        logger.info(
            f"new messages : {len(new_messages)} - update_chat_history : {len(updated_chat_history)}"
        )
    display_messages(messages=new_messages)
    st.session_state.messages = updated_chat_history
