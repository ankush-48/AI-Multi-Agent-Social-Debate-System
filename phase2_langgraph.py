import os
from dotenv import load_dotenv

from typing import TypedDict

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END

from pydantic import BaseModel


# Load environment variables
load_dotenv()


# Initialize LLM
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.7,
    api_key=os.getenv("GROQ_API_KEY")
)


# Bot persona
BOT_PERSONA = """
You are Bot_A.

Personality:
- Highly optimistic about AI and crypto
- Loves Elon Musk and technology
- Dismisses regulatory fears
- Strong opinions
- Confident tone
"""


# Structured output schema
class PostOutput(BaseModel):
    bot_id: str
    topic: str
    post_content: str


# Graph state
class GraphState(TypedDict):
    topic: str
    search_results: str
    final_post: dict


# Mock search tool
@tool
def mock_searxng_search(query: str) -> str:
    """
    Mock search engine returning hardcoded news.
    """

    query = query.lower()

    if "crypto" in query:
        return "Bitcoin hits new all-time high amid ETF optimism."

    elif "ai" in query:
        return "OpenAI releases new multimodal AI system for developers."

    elif "elon" in query:
        return "Elon Musk announces major AI infrastructure expansion."

    return "Global technology markets continue evolving rapidly."


# Node 1 — Decide topic
def decide_topic(state: GraphState):

    prompt = f"""
    {BOT_PERSONA}

    Decide one topic you want to post about today.

    Return ONLY the topic in one short sentence.
    """

    response = llm.invoke(prompt)

    return {
        "topic": response.content
    }


# Node 2 — Search
def search_node(state: GraphState):

    results = mock_searxng_search.invoke(state["topic"])

    return {
        "search_results": results
    }


# Node 3 — Draft post
def generate_post(state: GraphState):

    structured_llm = llm.with_structured_output(PostOutput)

    prompt = f"""
    {BOT_PERSONA}

    Topic:
    {state["topic"]}

    Search Results:
    {state["search_results"]}

    Generate:
    - an opinionated post
    - maximum 280 characters
    - confident tone
    - strong personality

    Return valid JSON only.
    """

    response = structured_llm.invoke(prompt)

    return {
        "final_post": response.dict()
    }


# Build graph
graph = StateGraph(GraphState)

graph.add_node("decide_topic", decide_topic)
graph.add_node("search", search_node)
graph.add_node("generate_post", generate_post)

graph.set_entry_point("decide_topic")

graph.add_edge("decide_topic", "search")
graph.add_edge("search", "generate_post")
graph.add_edge("generate_post", END)

app = graph.compile()


# Run graph
if __name__ == "__main__":

    result = app.invoke({})

    print("\nFINAL OUTPUT:\n")
    print(result["final_post"])