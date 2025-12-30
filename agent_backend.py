import os
from dotenv import load_dotenv
from duckduckgo_search import DDGS
from langchain_core.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

load_dotenv()

# --- Configuration ---
LLM_PROVIDER = "openai" 

def get_llm():
    if LLM_PROVIDER == "google":
        if not os.getenv("GOOGLE_API_KEY"):
            return None
        return ChatGoogleGenerativeAI(model="gemini-pro", temperature=0.7)
    else:
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_API_BASE")
        if not api_key:
            pass
        return ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7, api_key=api_key, base_url=base_url)

@tool
def robust_search(query: str) -> str:
    """Use this tool to search for up-to-date information about companies, job roles, skills, and interview processes."""
    try:
        # returns list of dicts
        results = DDGS().text(query, max_results=3)
        if not results:
            return "No results found."
        return str(results)
    except Exception as e:
        return f"Search error: {e}"

class LangGraphAdapter:
    def __init__(self, graph, system_prompt=""):
        self.graph = graph
        self.system_prompt = system_prompt

    def invoke(self, inputs):
        # Prepare messages: convert chat_history and append current input
        # Dictionary input: {"input": "q", "chat_history": [...]}, but app.py sends raw chat_history list
        
        user_input = inputs.get("input")
        history = inputs.get("chat_history", [])
        
        # Ensure history is a list of messages
        messages = list(history)
        
        # Prepend System Prompt if meant to be here
        if self.system_prompt:
             messages.insert(0, SystemMessage(content=self.system_prompt))

        if user_input:
            messages.append(HumanMessage(content=user_input))
            
        # Run graph
        result = self.graph.invoke({"messages": messages})
        
        # Extract last message
        last_msg = result["messages"][-1]
        return {"output": last_msg.content}


def get_agent_executor():
    llm = get_llm()
    if not llm:
        raise ValueError("LLM API Key not found. Please check your .env file.")

    # --- Tools ---
    tools = []
    if os.getenv("TAVILY_API_KEY") and len(os.getenv("TAVILY_API_KEY")) > 5: 
        # Check logic slightly improved to avoid empty key
        search_tool = TavilySearchResults(max_results=3)
        tools.append(search_tool)
    else:
        # Use our custom fallback
        tools.append(robust_search)
    
    # --- System Prompt ---
    system_prompt = """You are an expert Career & Company Guidance Assistant. 
    Your goal is to act as an intelligent mentor for candidates preparing for jobs at companies like Zoho, TCS, Infosys, Accenture, and startups.
    
    When a user asks about a specific company, you MUST provide:
    1. **Expectations**: What the company values (culture, core skills).
    2. **Current Roles**: Recent hiring trends or open roles (use search to find real-time info).
    3. **Skills Required**: Technical and soft skills for those roles.
    4. **Interview Process**: Round-wise breakdown (Aptitude, Technical, HR, etc.).
    5. **Question Definitions**: Types of questions asked (give examples if possible).
    6. **Preparation Strategy**: tailored advice.

    **Crucial Instructions**:
    - ALWAYS use the search tool to fetch the latest information. Do not rely solely on internal knowledge for "Current Roles" or recent interview trends.
    - Be specific.
    """

    # --- LangGraph Agent ---
    # messages_modifier acts as system prompt
    graph = create_react_agent(llm, tools)
    
    return LangGraphAdapter(graph, system_prompt=system_prompt)

if __name__ == "__main__":
    try:
        agent = get_agent_executor()
        response = agent.invoke({"input": "What is the interview process for Zoho?"})
        print(response["output"])
    except Exception as e:
        print(f"Error: {e}")
