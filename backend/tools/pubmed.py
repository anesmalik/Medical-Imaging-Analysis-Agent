"""
PubMed Search Tool - Medical Literature Search

This module provides a LangChain tool for searching PubMed medical literature.
Uses NCBI E-utilities API (free, no auth required for basic use).

Design Decisions:
- Max results: 5 per search
- Date filter: Last 10 years
- Abstract: Full text included
- Error handling: Raise exceptions (workflow decides how to handle)

API Flow:
1. esearch: Query → List of PMIDs
2. efetch: PMIDs → Article details (title, authors, abstract)
"""

import urllib.parse
from datetime import datetime
from typing import List
import xml.etree.ElementTree as ET

import httpx
from langchain_core.tools import tool

from schemas.models import Reference


# =============================================================================
# CONSTANTS
# =============================================================================

NCBI_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
ESEARCH_URL = f"{NCBI_BASE_URL}/esearch.fcgi"
EFETCH_URL = f"{NCBI_BASE_URL}/efetch.fcgi"

DEFAULT_MAX_RESULTS = 5
DEFAULT_YEARS_BACK = 10

# Request timeout in seconds
REQUEST_TIMEOUT = 30.0


# =============================================================================
# EXCEPTIONS
# =============================================================================

class PubMedSearchError(Exception):
    """Raised when PubMed search fails."""
    pass


class PubMedAPIError(PubMedSearchError):
    """Raised when NCBI API returns an error."""
    pass


class PubMedParseError(PubMedSearchError):
    """Raised when XML parsing fails."""
    pass


# =============================================================================
# INTERNAL FUNCTIONS
# =============================================================================

def _build_date_filter() -> str:
    """
    Build date range filter for last N years.
    Returns string in format: "2014/01/01:2024/12/31[pdat]"
    """
    current_year = datetime.now().year
    start_year = current_year - DEFAULT_YEARS_BACK
    return f"{start_year}/01/01:{current_year}/12/31[pdat]"


async def _esearch(query: str, max_results: int = DEFAULT_MAX_RESULTS) -> List[str]:
    """
    Search PubMed and return list of PMIDs.
    
    Args:
        query: Search query string
        max_results: Maximum number of results to return
        
    Returns:
        List of PMID strings
        
    Raises:
        PubMedAPIError: If API request fails
        PubMedParseError: If response parsing fails
    """
    # Add date filter to query
    date_filter = _build_date_filter()
    full_query = f"({query}) AND {date_filter}"
    
    params = {
        "db": "pubmed",
        "term": full_query,
        "retmax": max_results,
        "retmode": "xml",
        "sort": "relevance"
    }
    
    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.get(ESEARCH_URL, params=params)
            response.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise PubMedAPIError(f"PubMed esearch API error: {e.response.status_code}") from e
    except httpx.RequestError as e:
        raise PubMedAPIError(f"PubMed esearch request failed: {str(e)}") from e
    
    try:
        root = ET.fromstring(response.text)
        id_list = root.find("IdList")
        
        if id_list is None:
            return []
        
        pmids = [id_elem.text for id_elem in id_list.findall("Id") if id_elem.text]
        return pmids
        
    except ET.ParseError as e:
        raise PubMedParseError(f"Failed to parse esearch response: {str(e)}") from e


async def _efetch(pmids: List[str]) -> List[Reference]:
    """
    Fetch article details for given PMIDs.
    
    Args:
        pmids: List of PubMed IDs
        
    Returns:
        List of Reference objects
        
    Raises:
        PubMedAPIError: If API request fails
        PubMedParseError: If response parsing fails
    """
    if not pmids:
        return []
    
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
        "rettype": "abstract"
    }
    
    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.get(EFETCH_URL, params=params)
            response.raise_for_status()
    except httpx.HTTPStatusError as e:
        raise PubMedAPIError(f"PubMed efetch API error: {e.response.status_code}") from e
    except httpx.RequestError as e:
        raise PubMedAPIError(f"PubMed efetch request failed: {str(e)}") from e
    
    try:
        return _parse_efetch_response(response.text)
    except ET.ParseError as e:
        raise PubMedParseError(f"Failed to parse efetch response: {str(e)}") from e


def _parse_efetch_response(xml_text: str) -> List[Reference]:
    """
    Parse efetch XML response into Reference objects.
    
    Args:
        xml_text: Raw XML response from efetch
        
    Returns:
        List of Reference objects
    """
    root = ET.fromstring(xml_text)
    references = []
    
    for article in root.findall(".//PubmedArticle"):
        try:
            ref = _parse_article(article)
            if ref:
                references.append(ref)
        except Exception:
            # Skip articles that fail to parse, continue with others
            continue
    
    return references


def _parse_article(article: ET.Element) -> Reference | None:
    """
    Parse a single PubmedArticle element into a Reference.
    
    Args:
        article: XML Element for PubmedArticle
        
    Returns:
        Reference object or None if parsing fails
    """
    # Get PMID
    pmid_elem = article.find(".//PMID")
    if pmid_elem is None or not pmid_elem.text:
        return None
    pmid = pmid_elem.text
    
    # Get title
    title_elem = article.find(".//ArticleTitle")
    title = title_elem.text if title_elem is not None and title_elem.text else "Unknown Title"
    
    # Get authors
    authors = []
    for author in article.findall(".//Author"):
        last_name = author.find("LastName")
        fore_name = author.find("ForeName")
        if last_name is not None and last_name.text:
            name = last_name.text
            if fore_name is not None and fore_name.text:
                name = f"{fore_name.text} {last_name.text}"
            authors.append(name)
    
    # Get abstract
    abstract_parts = []
    for abstract_text in article.findall(".//AbstractText"):
        if abstract_text.text:
            # Handle labeled sections (BACKGROUND, METHODS, etc.)
            label = abstract_text.get("Label")
            if label:
                abstract_parts.append(f"{label}: {abstract_text.text}")
            else:
                abstract_parts.append(abstract_text.text)
    abstract = " ".join(abstract_parts)
    
    # Get publication date
    pub_date = ""
    pub_date_elem = article.find(".//PubDate")
    if pub_date_elem is not None:
        year = pub_date_elem.find("Year")
        month = pub_date_elem.find("Month")
        if year is not None and year.text:
            pub_date = year.text
            if month is not None and month.text:
                pub_date = f"{month.text} {pub_date}"
    
    # Build URL
    url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    
    return Reference(
        pmid=pmid,
        title=title,
        authors=authors,
        abstract=abstract,
        url=url,
        publication_date=pub_date
    )


# =============================================================================
# PUBLIC FUNCTIONS
# =============================================================================

async def search_pubmed(
    query: str,
    max_results: int = DEFAULT_MAX_RESULTS
) -> List[Reference]:
    """
    Search PubMed for medical literature.
    
    Args:
        query: Search query (e.g., "ground-glass opacity pneumonia")
        max_results: Maximum number of results (default: 5)
        
    Returns:
        List of Reference objects with article details
        
    Raises:
        PubMedSearchError: If search fails for any reason
    """
    # Step 1: Search for PMIDs
    pmids = await _esearch(query, max_results)
    
    if not pmids:
        return []
    
    # Step 2: Fetch article details
    references = await _efetch(pmids)
    
    return references


# =============================================================================
# LANGCHAIN TOOL
# =============================================================================

@tool
async def pubmed_search_tool(query: str) -> List[dict]:
    """
    Search PubMed for medical literature related to a query.
    
    Use this tool to find scientific references that support or relate to
    medical imaging findings. Returns up to 5 relevant articles from the
    last 10 years with full abstracts.
    
    Args:
        query: Medical search query (e.g., "ground-glass opacity COVID pneumonia",
               "cardiomegaly heart failure chest radiograph")
    
    Returns:
        List of article references with PMID, title, authors, abstract, and URL
    """
    references = await search_pubmed(query, max_results=DEFAULT_MAX_RESULTS)
    
    # Convert to dicts for LangChain tool output
    return [ref.model_dump() for ref in references]


# =============================================================================
# SYNCHRONOUS WRAPPER (for testing)
# =============================================================================

def search_pubmed_sync(query: str, max_results: int = DEFAULT_MAX_RESULTS) -> List[Reference]:
    """
    Synchronous wrapper for search_pubmed.
    Useful for testing and non-async contexts.
    """
    import asyncio
    return asyncio.run(search_pubmed(query, max_results))
