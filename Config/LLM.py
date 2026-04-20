from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.3-70b-versatile",
    temperature=0.7
)


from typing import Callable, Any

def call_llm(prompt_fn: Callable[..., str], **kwargs: Any) -> str:
    
    prompt: str = prompt_fn(**kwargs)
    response = llm.invoke(prompt)
    return response.content