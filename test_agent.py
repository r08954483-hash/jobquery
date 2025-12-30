from agent_backend import get_agent_executor

def test_connection():
    print("1. Initializing Agent...")
    try:
        agent = get_agent_executor()
        print("   -> Agent Initialized Successfully.")
    except Exception as e:
        print(f"   -> FAILED to initialize agent: {e}")
        return

    print("\n2. Testing Connectivity (Simple Query)...")
    try:
        # asking a simple question to check LLM and Search
        response = agent.invoke({"input": "What is the CEO name of Zoho?"})
        print(f"   -> Response received: {response['output']}")
        print("   -> SUCCESS: The app should work correctly.")
    except Exception as e:
        print(f"   -> FAILED to get response: {e}")

if __name__ == "__main__":
    test_connection()
