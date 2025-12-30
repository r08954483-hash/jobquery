import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from agent_backend import get_agent_executor

st.set_page_config(page_title="Career Analyst Agent", page_icon="rocket")

st.title("🚀 Career & Company Guidance Assistant")
st.markdown("""
Ask me about companies like **Zoho, TCS, Infosys, Accenture**, or startups!
I can help with:
- Interview Processes
- Current Job Roles
- Preparation Strategies
""")

# Initialize Chat History
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Initialize Agent
try:
    if "agent" not in st.session_state:
        st.session_state.agent = get_agent_executor()
except ValueError as e:
    st.error(f"Configuration Error: {e}")
    st.stop()
except Exception as e:
    st.error(f"An error occurred initializing the agent: {e}")
    st.stop()

# Display Chat Messages
for message in st.session_state.chat_history:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.markdown(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(message.content)

# User Input
user_input = st.chat_input("Ask about a company (e.g., 'How to prepare for Zoho?')")

if user_input:
    # Display user message
    st.session_state.chat_history.append(HumanMessage(content=user_input))
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate Response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing company data..."):
            try:
                # Prepare history for the agent
                # Note: The agent's prompt expects 'chat_history'
                response = st.session_state.agent.invoke({
                    "input": user_input,
                    "chat_history": st.session_state.chat_history
                })
                output_text = response["output"]
                st.markdown(output_text)
                
                # Append to history
                st.session_state.chat_history.append(AIMessage(content=output_text))

            except Exception as e:
                st.error(f"I encountered an error: {e}")
