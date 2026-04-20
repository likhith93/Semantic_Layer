import mysql.connector
import json
from collections import defaultdict

# =========================
# 1. METADATA EXTRACTION
# =========================
def Get_MetaData(database):
    """Extract schema + row counts from MySQL"""
    conn = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="root",
        database=database
    )

    cursor = conn.cursor(dictionary=True)

    # Get tables + row counts
    cursor.execute("""
        SELECT table_name, table_rows
        FROM information_schema.tables 
        WHERE table_schema = DATABASE()
    """)
    tables = cursor.fetchall()

    schema = []

    for table in tables:
        table_name = table.get('table_name') or table.get('TABLE_NAME')
        row_count = table.get('table_rows') or table.get('TABLE_ROWS')

        # Columns
        cursor.execute(f"""
            SELECT column_name, data_type, is_nullable, column_key
            FROM information_schema.columns
            WHERE table_name = '{table_name}'
            AND table_schema = DATABASE()
        """)
        columns = cursor.fetchall()

        # Relationships (FK)
        cursor.execute(f"""
            SELECT column_name, referenced_table_name, referenced_column_name
            FROM information_schema.key_column_usage
            WHERE table_name = '{table_name}'
            AND table_schema = DATABASE()
            AND referenced_table_name IS NOT NULL
        """)
        relationships = cursor.fetchall()

        schema.append({
            "table": table_name,
            "row_count": row_count,
            "columns": columns,
            "relationships": relationships
        })

    with open("schema.json", "w") as f:
        json.dump(schema, f, indent=2)

    cursor.close()
    conn.close()


# =========================
# 2. NORMALIZATION
# =========================
def normalize_schema(schema_list):
    """Normalize keys (handles lowercase/uppercase issues)"""

    normalized = []

    for table in schema_list:
        norm_table = {
            "table": table["table"],
            "row_count": table.get("row_count"),
            "columns": [],
            "relationships": []
        }

        for col in table.get("columns", []):
            norm_table["columns"].append({
                "COLUMN_NAME": col.get("COLUMN_NAME") or col.get("column_name"),
                "DATA_TYPE": col.get("DATA_TYPE") or col.get("data_type"),
                "IS_NULLABLE": col.get("IS_NULLABLE") or col.get("is_nullable"),
                "COLUMN_KEY": col.get("COLUMN_KEY") or col.get("column_key")
            })

        for rel in table.get("relationships", []):
            norm_table["relationships"].append({
                "COLUMN_NAME": rel.get("COLUMN_NAME") or rel.get("column_name"),
                "REFERENCED_TABLE_NAME": rel.get("REFERENCED_TABLE_NAME") or rel.get("referenced_table_name"),
                "REFERENCED_COLUMN_NAME": rel.get("REFERENCED_COLUMN_NAME") or rel.get("referenced_column_name")
            })

        normalized.append(norm_table)

    return normalized


# =========================
# 3. NODE METADATA
# =========================
def generate_node_metadata(schema_list):
    all_nodes = {}

    for schema in schema_list:
        node = {
            "id": schema["table"],
            "table_name": schema["table"],
            "columns": [],
            "pk": [],
            "fk": [],
            "row_count": schema.get("row_count"),
            "possible_table_names": [schema["table"]],
            "possible_column_names": []
        }

        for col in schema.get("columns", []):
            col_name = col["COLUMN_NAME"]

            node["columns"].append({
                "name": col_name,
                "type": col["DATA_TYPE"],
                "nullable": col["IS_NULLABLE"] == "YES"
            })

            node["possible_column_names"].append(col_name)

            if col.get("COLUMN_KEY") == "PRI":
                node["pk"].append(col_name)

        for rel in schema.get("relationships", []):
            node["fk"].append({
                "column": rel["COLUMN_NAME"],
                "ref_table": rel["REFERENCED_TABLE_NAME"],
                "ref_column": rel["REFERENCED_COLUMN_NAME"]
            })

        all_nodes[node["id"]] = node

    return all_nodes


# =========================
# 4. EDGE METADATA
# =========================
def generate_edges(schema_list):
    edges = []
    edge_id = 0

    for schema in schema_list:
        for rel in schema.get("relationships", []):
            edges.append({
                "id": f"e{edge_id}",
                "source_table": schema["table"],
                "target_table": rel["REFERENCED_TABLE_NAME"],
                "source_column": rel["COLUMN_NAME"],
                "target_column": rel["REFERENCED_COLUMN_NAME"],
                "type": "FK_TO_PK",
                "cardinality": "MANY_TO_ONE"
            })
            edge_id += 1

    return edges


# =========================
# 5. ADJACENCY MAP
# =========================
def build_adjacency_map(edges):
    adjacency = defaultdict(list)

    for edge in edges:
        src = edge["source_table"]
        tgt = edge["target_table"]

        # Forward
        adjacency[src].append({
            "table": tgt,
            "edge_id": edge["id"],
            "join": {
                "source_column": edge["source_column"],
                "target_column": edge["target_column"]
            }
        })

        # Reverse (bidirectional)
        adjacency[tgt].append({
            "table": src,
            "edge_id": edge["id"],
            "join": {
                "source_column": edge["target_column"],
                "target_column": edge["source_column"]
            }
        })

    return dict(adjacency)

