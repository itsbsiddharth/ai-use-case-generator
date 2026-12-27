import os

from crewai.tools import BaseTool
from tavily import TavilyClient


class SearchTool(BaseTool):
    name: str = "Search Tool"
    description: str = "Search the web for company, industry and dataset sources."

    def _run(self, query: str) -> str:
        client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
        response = client.search(query=query, max_results=5)
        return str(response["results"])
