def build_graph():
    def work(state: State):
        return {"log": ["work"], "count": state["count"] + 1}

    def finish(state: State):
        return {"log": ["finish"]}

    def route(state: State):
        return "work" if state["count"] < 3 else "finish"

    graph = StateGraph(State)
    graph.add_node("work", work)
    graph.add_node("finish", finish)

    graph.add_edge(START, "work")
    graph.add_conditional_edges("work", route, {"work": "work", "finish": "finish"})
    graph.add_edge("finish", END)

    return graph.compile()
