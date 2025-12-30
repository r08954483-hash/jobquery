try:
    from langgraph.prebuilt import create_react_agent
    print("Found create_react_agent in langgraph.prebuilt")
except ImportError:
    print("Could not find create_react_agent")
