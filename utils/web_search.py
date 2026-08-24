# utils/web_search.py - DuckDuckGo Search Engine
from duckduckgo_search import DDGS
import logging

logger = logging.getLogger("MimarBot.WebSearch")

async def search_web(query: str, max_results: int = 5) -> list[dict]:
    """
    Performs a web search using DuckDuckGo and returns results.
    
    Args:
        query (str): The search term or phrase.
        max_results (int): Maximum number of results to return (default: 5).
    
    Returns:
        list[dict]: A list of dictionaries containing title, link, and snippet.
        Returns an empty list if the search fails.
    """
    try:
        logger.info(f"Performing web search: {query}")
        with DDGS() as ddgs:
            results = []
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", "No Title"),
                    "link": r.get("href", "No Link"),
                    "snippet": r.get("body", "No Description")
                })
            logger.info(f"Search completed: {len(results)} results found.")
            return results
    except Exception as e:
        logger.error(f"Search error: {e}")
        return []