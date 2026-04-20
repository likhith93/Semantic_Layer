from Config.LLM import call_llm
from Prompts import PromptRegistry
from Config.Types import State
from Tools.Join_Finder import get_join_plan_json  
def Execution_Plan_node(state: State):
    try:
        join_plan = get_join_plan_json(
            "GraphData.json",
            state["extracted_entities"].Source.matched_column.split(".")[0],
            state["extracted_entities"].Target.matched_column.split(".")[0]
        )

        response = call_llm(
            PromptRegistry.generate_sql,
            query=state["UserQuery"],
            Join_Plan=join_plan.json(),
            Previous_Query=state.get("Previous_Query", ""),
            Generated_Query=state.get("Generated_Query", ""),
        )

        print("LLM Generated SQL:", response)  # Debugging log
        return {
            "Execution_plan": response,  
            "sample_join_plan": join_plan
        }

    except Exception as e:
        print("ERROR:", e)
        return {
            "Execution_plan": f"Error: {str(e)}"
        }