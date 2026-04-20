import json
from pydantic import ValidationError
from Config.LLM import call_llm
from Prompts import PromptRegistry
from Config.Types import State,ExtractedNodes

def extract_node(state: State):
    response = call_llm(
        PromptRegistry.extract_entities,
        query=state["UserQuery"]
    )
    validated = None
    print("LLM Raw Response:", response)  # Debugging log
    try:
        entities = json.loads(response)
        print("LLM Extracted Entities:", entities)   
        validated = ExtractedNodes(**entities)

    except (json.JSONDecodeError, ValidationError) as e:
        # fallback strategy (VERY important in LLM systems)
        print("LLM Response Parsing Error:", e)

    return {
        "extracted_entities": validated
    }