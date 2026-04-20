from Tools.Join_Finder import load_graph


def build_schema_context(nodes: dict) :
    schema = {}

    for table, meta in nodes.items():
        schema[table] = [
            f"{col['name']} ({col['type']})"
            for col in meta["columns"]
        ]

    return schema

class PromptRegistry:

    @staticmethod
    def extract_entities(query: str) -> str:
        nodes, _, _ = load_graph("GraphData.json")

        # Build compact schema: table → columns
        schema = {
            table: [col["name"] for col in meta["columns"]]
            for table, meta in nodes.items()
        }

        return f"""
    You are a strict JSON generator.

    Database Schema (table -> columns):
    {schema}

    User Query:
    {query}

    Task:
    1. Identify relevant columns mentioned or implied in the query
    2. Match each identified concept to the closest column in the schema
    3. From those columns, determine:
    - Source table
    - Target table
    - Intermediate tables (if joins required)

    Output Format (STRICT):
    {{
    "Source": {{
        "name": "<user term>",
        "matched_column": "<table.column>"
    }},
    "Target": {{
        "name": "<user term>",
        "matched_column": "<table.column>"
    }},
    "Intermediate": [
        {{
        "name": "<user term>",
        "matched_column": "<table.column>"
        }}
    ]
    }}

    Hard Constraints:
    - Output ONLY valid JSON
    - No explanations, no extra text
    - "matched_column" MUST be in format: table.column
    - Table MUST exist in schema
    - Column MUST exist in that table
    - "name" = the exact or closest phrase from user query
    - If no intermediate columns exist, return: "Intermediate": []
    - Do NOT hallucinate tables or columns
    - Do NOT add extra keys
    - Do NOT wrap in code blocks

    Column Matching Rules:
    - Prefer exact column name matches
    - If not exact, use semantic similarity (e.g., "country name" → country.Name)
    - If multiple matches exist, choose the most relevant based on query intent
    - Ensure Source and Target belong to valid tables

    Return ONLY the JSON object.
    """
    
    @staticmethod
    def generate_sql(
    query: str,
    Join_Plan: str,
    Previous_Query: str = "",
    Generated_Query: str = ""
    ) -> str:
        return f"""
    You are a strict SQL generator.

    User Query:
    {query}

    Join Plan (SOURCE OF TRUTH):
    {Join_Plan}

    Previous Query:
    {Previous_Query}

    Generated Query:
    {Generated_Query}

    Task:
    Generate a valid SQL query strictly based on the provided Join Plan.

    Hard Rules:
    - Use ONLY the tables and columns present in the Join Plan
    - Do NOT invent or modify column names
    - Do NOT invent tables
    - Use the exact join conditions from the Join Plan
    - Follow the join order from "best_path"
    - Use proper JOIN syntax (INNER JOIN unless specified otherwise)
    - Ensure all column references are fully qualified (table.column)
    - Select only relevant columns based on the user query
    - If query asks "all", select meaningful columns from involved tables
    - Do NOT use aliases unless necessary, and if used, keep them simple and consistent

    Output Rules:
    - Return ONLY the SQL query
    - Do NOT include explanations
    - Do NOT include markdown or code blocks

    Return only the SQL.
    """