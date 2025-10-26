"""
OpenAlex API client for fetching battery research papers.
Simple, focused interface for the GraphRAG pipeline.
"""

import requests
import time
import logging
from typing import Dict, List, Optional, Any
from urllib.parse import urlencode

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# OpenAlex API configuration
OPENALEX_BASE_URL = "https://api.openalex.org"
DEFAULT_EMAIL = "manojmathew940@gmail.com"
REQUEST_DELAY = 0.1


def make_request(endpoint: str, params: Dict[str, Any] = None) -> Optional[Dict]:
    """Make a request to OpenAlex API with error handling."""
    if params is None:
        params = {}

    # Add polite email header - OpenAlex requires this
    headers = {"User-Agent": f"Battery Research Pipeline (mailto:{DEFAULT_EMAIL})"}

    url = f"{OPENALEX_BASE_URL}{endpoint}"
    if params:
        url += "?" + urlencode(params)

    try:
        logger.info(f"Making request to: {url}")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # Small delay between requests
        time.sleep(REQUEST_DELAY)

        return response.json()

    except requests.exceptions.RequestException as e:
        logger.error(f"Request failed: {e}")
        return None


def get_papers_by_topic(
    topic: str, date_range: str = None, max_papers: int = 100, is_oa: bool = True
) -> Optional[List[Dict]]:
    """
    Examples:
        papers = get_papers_by_topic("state_of_charge", "2020-2024", 500)
        papers = get_papers_by_topic("SOC", "2023", 50, is_oa=False)  # Include non-OA papers
    """
    # Predefined topic queries for common battery research areas
    # Using more specific terms and title/abstract focus
    topic_queries = {
        "state_of_charge": '"state of charge estimation" OR "SOC estimation" OR "state-of-charge estimation" OR "battery SOC" OR "SOC prediction" OR "SOC monitoring"',
        "state_of_health": '"state of health estimation" OR "SOH estimation" OR "state-of-health" OR "battery SOH" OR "SOH prediction" OR "battery degradation"',
        "cell_balancing": '"cell balancing" OR "battery balancing" OR "active balancing" OR "passive balancing" OR "equalization circuit"',
        "battery_management": '"battery management system" OR "BMS design" OR "BMS architecture" OR "battery controller" OR "battery monitoring"',
        "thermal_management": '"thermal management" OR "battery cooling" OR "battery heating" OR "thermal control" OR "temperature management"',
    }

    # Use predefined query if available, otherwise use the topic as-is
    base_query = topic_queries.get(topic.lower(), topic)

    # Build base filters
    filter_parts = ["type:article"]

    # Add open access filter if requested
    if is_oa:
        filter_parts.append("is_oa:true")

    if date_range:
        filter_parts.append(f"publication_year:{date_range}")

    # Always search in titles only for focused results
    filter_parts.append(f"title.search:{base_query}")

    filter_str = ",".join(filter_parts)

    # Collect all papers across multiple pages
    all_papers = []
    page = 1
    max_per_page = 200  # Open API Limit

    while len(all_papers) < max_papers:
        # Calculate how many papers to request this time
        remaining = max_papers - len(all_papers)
        current_per_page = min(max_per_page, remaining)

        params = {
            "per-page": current_per_page,
            "page": page,
            "sort": "cited_by_count:desc",
            "filter": filter_str,
            "select": "id,title,display_name,doi,publication_date,authorships,concepts,cited_by_count,open_access,best_oa_location,abstract_inverted_index",
        }

        # Debug: Print the filter being sent
        if page == 1:
            logger.info(f"DEBUG - Filter string: '{filter_str}'")

        response = make_request("/works", params)

        if response and "results" in response:
            papers = response["results"]

            if not papers:
                break

            all_papers.extend(papers)
            logger.info(
                f"Page {page}: Got {len(papers)} papers (total: {len(all_papers)})"
            )

            if len(papers) < current_per_page:
                break

            page += 1
        else:
            logger.warning(f"Failed to get page {page}")
            break

    if all_papers:
        logger.info(
            f"Found {len(all_papers)} total papers for topic '{topic}' in date range '{date_range}'"
        )
        return all_papers
    else:
        logger.warning(
            f"No papers found for topic '{topic}' in date range '{date_range}'"
        )
        return None


if __name__ == "__main__":
    topic = "state_of_charge"
    date_range = "2024-2025"
    max_papers = 100
    is_oa = True  # Set to False to include non-open access papers

    print(
        f"\nSearching for '{topic}' papers from {date_range} (Open Access: {is_oa})..."
    )
    papers = get_papers_by_topic(topic, date_range, max_papers, is_oa)

    if papers:
        for i, paper in enumerate(papers, 1):
            title = paper.get("title", "No title")
            year = paper.get("publication_year", "Unknown")
            citations = paper.get("cited_by_count", 0)

            journal = "Unknown Journal"
            if paper.get("primary_location") and paper["primary_location"].get(
                "source"
            ):
                journal = paper["primary_location"]["source"].get(
                    "display_name", "Unknown Journal"
                )
            elif paper.get("host_venue") and paper["host_venue"].get("display_name"):
                journal = paper["host_venue"]["display_name"]

            print(f"{i}. {title}")
            print(f"   Journal: {journal} ({year}) - {citations} citations")
    else:
        print("No papers found")
