"""Search agent implementation."""
from typing import Any

import httpx

from app.agents.base import BaseAgent


class SearchAgent(BaseAgent):
    """Agent for web searching (using DuckDuckGo)."""

    name = "search"
    description = "Search the web for information using DuckDuckGo. Returns abstracts, definitions, and related topics."

    # DuckDuckGo Instant Answer API
    SEARCH_URL = "https://api.duckduckgo.com/"

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query to look up on the web",
                }
            },
            "required": ["query"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Search the web."""
        query = input_data.get("query", "")
        if not query:
            return {"error": "Query is required"}

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.SEARCH_URL,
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
                        "query": query,
                        "message": "No direct results found. Try rephrasing your query.",
                        "results": [],
                    }

                return {
                    "query": query,
                    "results": results,
                }

        except httpx.TimeoutException:
            return {"error": "Search request timed out"}
        except Exception as e:
            return {"error": f"Search error: {str(e)}"}
