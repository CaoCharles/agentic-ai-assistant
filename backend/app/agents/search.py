"""Search agent implementation with web search and Wikipedia support."""
from typing import Any

import httpx

from app.agents.base import BaseAgent


class SearchAgent(BaseAgent):
    """Agent for web searching and Wikipedia lookups.
    
    Supports:
    - web_search(query) - 使用 DuckDuckGo 搜尋網頁
    - wikipedia_search(query, language) - 搜尋維基百科
    """

    name = "search"
    description = "Search the web using DuckDuckGo or look up information on Wikipedia. Supports multiple languages for Wikipedia."

    # API endpoints
    DUCKDUCKGO_URL = "https://api.duckduckgo.com/"
    WIKIPEDIA_API_TEMPLATE = "https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}"
    WIKIPEDIA_SEARCH_TEMPLATE = "https://{lang}.wikipedia.org/w/api.php"

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["web", "wikipedia"],
                    "default": "web",
                    "description": "Search type: 'web' for DuckDuckGo search, 'wikipedia' for Wikipedia lookup",
                },
                "query": {
                    "type": "string",
                    "description": "Search query or topic to look up",
                },
                "language": {
                    "type": "string",
                    "default": "en",
                    "description": "Wikipedia language code (e.g., 'en', 'zh', 'ja', 'ko', 'fr', 'de'). Only used for Wikipedia search.",
                },
            },
            "required": ["query"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute search operation."""
        action = input_data.get("action", "web")
        query = input_data.get("query", "")

        if not query:
            return {"error": "Query is required"}

        if action == "wikipedia":
            language = input_data.get("language", "en")
            return await self._wikipedia_search(query, language)
        else:
            return await self._web_search(query)

    async def _web_search(self, query: str) -> dict[str, Any]:
        """Search the web using DuckDuckGo Instant Answer API."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.DUCKDUCKGO_URL,
                    params={
                        "q": query,
                        "format": "json",
                        "no_html": 1,
                        "skip_disambig": 1,
                    },
                    timeout=10.0,
                )
                data = response.json()

                results = []

                # Abstract (main answer)
                if data.get("Abstract"):
                    results.append({
                        "type": "abstract",
                        "title": data.get("Heading", ""),
                        "text": data["Abstract"],
                        "source": data.get("AbstractSource", ""),
                        "url": data.get("AbstractURL", ""),
                    })

                # Definition
                if data.get("Definition"):
                    results.append({
                        "type": "definition",
                        "text": data["Definition"],
                        "source": data.get("DefinitionSource", ""),
                    })

                # Answer (for calculations, conversions, etc.)
                if data.get("Answer"):
                    results.append({
                        "type": "answer",
                        "text": data["Answer"],
                    })

                # Related topics
                related = data.get("RelatedTopics", [])[:5]
                for topic in related:
                    if isinstance(topic, dict) and topic.get("Text"):
                        results.append({
                            "type": "related",
                            "text": topic["Text"],
                            "url": topic.get("FirstURL", ""),
                        })

                if not results:
                    return {
                        "action": "web",
                        "query": query,
                        "message": "No direct results found. Try rephrasing your query.",
                        "results": [],
                    }

                return {
                    "action": "web",
                    "query": query,
                    "results": results,
                }

        except httpx.TimeoutException:
            return {"error": "Search request timed out"}
        except Exception as e:
            return {"error": f"Web search error: {str(e)}"}

    async def _wikipedia_search(self, query: str, language: str) -> dict[str, Any]:
        """Search Wikipedia for a topic."""
        try:
            async with httpx.AsyncClient() as client:
                # First, search for matching articles
                search_response = await client.get(
                    self.WIKIPEDIA_SEARCH_TEMPLATE.format(lang=language),
                    params={
                        "action": "query",
                        "list": "search",
                        "srsearch": query,
                        "srlimit": 5,
                        "format": "json",
                    },
                    timeout=10.0,
                )
                search_data = search_response.json()

                search_results = search_data.get("query", {}).get("search", [])
                if not search_results:
                    return {
                        "action": "wikipedia",
                        "query": query,
                        "language": language,
                        "message": f"No Wikipedia articles found for '{query}' in {language}.",
                        "results": [],
                    }

                # Get summary for the top result
                top_title = search_results[0]["title"]
                summary_url = self.WIKIPEDIA_API_TEMPLATE.format(
                    lang=language,
                    title=top_title.replace(" ", "_"),
                )

                summary_response = await client.get(summary_url, timeout=10.0)

                if summary_response.status_code == 200:
                    summary_data = summary_response.json()

                    # Build results
                    main_result = {
                        "title": summary_data.get("title", top_title),
                        "extract": summary_data.get("extract", ""),
                        "description": summary_data.get("description", ""),
                        "url": summary_data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                    }

                    # Add thumbnail if available
                    if summary_data.get("thumbnail"):
                        main_result["thumbnail"] = summary_data["thumbnail"].get("source", "")

                    # Related search results
                    related = []
                    for result in search_results[1:]:
                        related.append({
                            "title": result["title"],
                            "snippet": result.get("snippet", "").replace('<span class="searchmatch">', "").replace("</span>", ""),
                        })

                    return {
                        "action": "wikipedia",
                        "query": query,
                        "language": language,
                        "main_result": main_result,
                        "related": related,
                    }
                else:
                    # Return search results without summary
                    results = []
                    for result in search_results:
                        results.append({
                            "title": result["title"],
                            "snippet": result.get("snippet", "").replace('<span class="searchmatch">', "").replace("</span>", ""),
                        })

                    return {
                        "action": "wikipedia",
                        "query": query,
                        "language": language,
                        "results": results,
                    }

        except httpx.TimeoutException:
            return {"error": "Wikipedia request timed out"}
        except Exception as e:
            return {"error": f"Wikipedia search error: {str(e)}"}
