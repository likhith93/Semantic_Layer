import json
from Tools.MetaData_Gen import Get_MetaData, normalize_schema, generate_node_metadata, generate_edges, build_adjacency_map
from langchain.tools import tool

def Create_Graph_Data(dataBase):
    """Generates Graph Meta Data for the database schema and saves it to graph_metadata.json"""
    # Step 1: Extract schema
    Get_MetaData(dataBase)

    # Step 2: Load schema
    with open("schema.json", "r") as f:
        raw_schema = json.load(f)

    # Step 3: Normalize
    schema = normalize_schema(raw_schema)

    # Step 4: Generate graph components
    nodes = generate_node_metadata(schema)
    edges = generate_edges(schema)
    adjacency = build_adjacency_map(edges)

    # 🔥 Step 5: Combine everything
    graph_metadata = {
        "nodes": nodes,
        "edges": edges,
        "adjacency": adjacency
    }

    # 🔥 Step 6: Save to file
    with open("GraphData.json", "w") as f:
        json.dump(graph_metadata, f, indent=2)

    print("✅ Graph metadata saved to GraphData.json")
    return "GraphData.json"
