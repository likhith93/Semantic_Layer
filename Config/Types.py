

from typing import List, TypedDict

from typing import TypedDict

from pydantic import BaseModel, Field

class MathcedColumn(BaseModel):
    name: str
    matched_column: str
class ExtractedNodes(BaseModel):
    Source: MathcedColumn
    Target: MathcedColumn
    Intermediate: List[MathcedColumn] 

    
class AlternativePath(BaseModel):
    path: List[str]
    cost: int

    
    

class JoinCondition(BaseModel):
    left: str
    right: str


class JoinStep(BaseModel):
    step: int
    from_table: str
    to_table: str
    join_condition: JoinCondition

class JoinPlan(BaseModel):
    source_table: str
    target_table: str
    best_path: List[str]
    joins: List[JoinStep]
    alternative_paths: List[List[str]]

class State(TypedDict):     
    UserQuery: str
    extracted_entities: ExtractedNodes
    sample_join_plan: JoinPlan
    Execution_plan: str
    Previous_Query: str
    Generated_Query: str
