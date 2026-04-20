from langgraph.graph import StateGraph

from Nodes.Extract_Tables_Node  import extract_node
from Nodes.Execution_Plan_node import Execution_Plan_node
from Config.Types import State
from Tools.Join_Finder import load_graph

# ✅ Correct    
builder = StateGraph(State)

builder.add_node("extract", extract_node)
builder.add_node("join_planner", Execution_Plan_node)

builder.add_edge("extract", "join_planner")

builder.set_entry_point("extract")
builder.set_finish_point("join_planner")

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke({
        "UserQuery": "Population density per country"
    })
