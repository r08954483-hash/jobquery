try:
    from duckduckgo_search import DDGS
    print("Import success")
    results = DDGS().text("hello world", max_results=1)
    print(results)
except Exception as e:
    print(f"Error: {e}")
