import json
from collections import deque
import os
from Tools.Graph_MetaData import Create_Graph_Data 
from Config.Types import JoinPlan, JoinStep
from typing import Union
    # =========================
    # LOAD GRAPH
    # =========================


def load_graph(file_path):
    # Case 1 & 2: file missing or path not provided
    if not file_path or not os.path.exists(file_path):
        Create_Graph_Data("world")

    # Case 3: file exists but empty or corrupted
    try:
        if os.path.getsize(file_path) == 0:
            raise ValueError("Empty file")

        with open(file_path, "r") as f:
            data = json.load(f)

    except (json.JSONDecodeError, ValueError):
        # regenerate file
        Create_Graph_Data("world")

        with open(file_path, "r") as f:
            data = json.load(f)
    return data["nodes"], data["edges"], data["adjacency"]

    # =========================
    # FIND ALL PATHS
    # =========================

def find_all_paths(adjacency, start, end, max_depth=6):
    paths = []
    queue = deque([(start, [start])])

    while queue:
        current, path = queue.popleft()

        if len(path) > max_depth:
            continue

        if current == end:
            paths.append(path)
            continue

        for neighbor in adjacency.get(current, []):
            next_table = neighbor["table"]

            if next_table not in path:
                queue.append((next_table, path + [next_table]))

    return paths

# =========================
# COST FUNCTION
# =========================

def compute_cost(path, nodes):
    join_count = len(path) - 1

    row_cost = 0
    for table in path:
        rc = nodes.get(table, {}).get("row_count")
        if rc is None:
            rc = 1000  # penalty
        row_cost += rc

    return join_count * 1000 + row_cost

# =========================
# BEST PATH
# =========================

def find_best_path(start, end, nodes, adjacency):
    all_paths = find_all_paths(adjacency, start, end)

    if not all_paths:
        return None, []

    scored_paths = [
        {
            "path": path,
            "cost": compute_cost(path, nodes)
        }
        for path in all_paths
    ]

    best = min(scored_paths, key=lambda x: x["cost"])

    return best["path"], scored_paths

# =========================
# BUILD JSON JOIN PLAN
# =========================

def build_join_json(path, adjacency):
    joins = []

    for i in range(len(path) - 1):
        src = path[i]
        tgt = path[i + 1]

        for edge in adjacency[src]:
            if edge["table"] == tgt:
                joins.append({
                    "step": i + 1,
                    "from_table": src,
                    "to_table": tgt,
                    "join_condition": {
                        "left": f"{src}.{edge['join']['source_column']}",
                        "right": f"{tgt}.{edge['join']['target_column']}"
                    }
                })
                break

    return joins


# =========================
# MAIN FUNCTION
# =========================

def get_join_plan_json(file_path, table1, table2) -> Union[JoinPlan, dict]:
    print(f"Finding join plan between '{table1}' and '{table2}' using graph data from '{file_path}'")
    nodes, edges, adjacency = load_graph(file_path)

    best_path, all_paths = find_best_path(table1, table2, nodes, adjacency)

    if not best_path:
        return {"error": "No join path found"}

    response = JoinPlan(
        source_table=table1,
        target_table=table2,
        best_path=best_path,
        joins=[
            JoinStep(**join) for join in build_join_json(best_path, adjacency)
        ],
        alternative_paths=[p["path"] for p in all_paths]
    )

    return response 

