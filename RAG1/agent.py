from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.messages import HumanMessage
from .prompts import system_agent_prompt
from .tools import collecting_info
from . import tools as retrieval_tools
from .objects import Answer

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
agent = create_agent(model=llm, tools=[collecting_info], system_prompt=system_agent_prompt, response_format=Answer)

def ask(question: str) -> dict:
    """Answer a question using retrieved Oracle documentation and return real retrieval evidence."""
    retrieval_tools.last_retrieved_context = []
    retrieval_tools.last_retrieved_sources = []
    result = agent.invoke({"messages": [HumanMessage(content=question)]})
    structured = result["structured_response"]
    # Use the actual retrieved chunks, not a context string the model may paraphrase or hallucinate.
    return {
        "answer": structured.answer,
        "context": retrieval_tools.last_retrieved_context,
        "sources": retrieval_tools.last_retrieved_sources,
    }
