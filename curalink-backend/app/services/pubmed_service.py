import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from urllib.parse import quote
from app.core.config import settings

class PubMedService:
    def __init__(self):
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
        self.api_key = settings.PUBMED_API_KEY
    
    async def search_publications(
        self, 
        query: str = "", 
        max_results: int = 20,
        days_back: int = 365
    ) -> List[Dict]:
        """Search PubMed publications with optional date range"""
        
        # Build search query with date restriction
        date_query = f"({datetime.now().strftime('%Y/%m/%d')}[Date - Publication] : " \
                    f"{(datetime.now() - timedelta(days=days_back)).strftime('%Y/%m/%d')}[Date - Publication])"
        
        full_query = f"{query} AND {date_query}" if query else date_query
        
        # First, search for article IDs
        search_url = f"{self.base_url}/esearch.fcgi"
        search_params = {
            "db": "pubmed",
            "term": full_query,
            "retmax": str(max_results),
            "retmode": "json",
            "sort": "relevance"
        }
        
        if self.api_key:
            search_params["api_key"] = self.api_key
        
        try:
            async with aiohttp.ClientSession() as session:
                # Get article IDs
                async with session.get(search_url, params=search_params) as response:
                    if response.status != 200:
                        print(f"PubMed search error: {response.status}")
                        return []
                    
                    search_data = await response.json()
                    id_list = search_data.get("esearchresult", {}).get("idlist", [])
                    
                    if not id_list:
                        return []
                
                # Fetch detailed information for each article
                summaries = await self._fetch_summaries(id_list)
                return summaries
                
        except Exception as e:
            print(f"Error searching PubMed: {e}")
            return []
    
    async def _fetch_summaries(self, id_list: List[str]) -> List[Dict]:
        """Fetch detailed summaries for PubMed articles"""
        fetch_url = f"{self.base_url}/esummary.fcgi"
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(id_list),
            "retmode": "json",
            "rettype": "abstract"
        }
        
        if self.api_key:
            fetch_params["api_key"] = self.api_key
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(fetch_url, params=fetch_params) as response:
                    if response.status != 200:
                        print(f"PubMed fetch error: {response.status}")
                        return []
                    
                    data = await response.json()
                    return self._parse_summaries_response(data)
                    
        except Exception as e:
            print(f"Error fetching PubMed summaries: {e}")
            return []
    
    def _parse_summaries_response(self, data: Dict) -> List[Dict]:
        """Parse PubMed summaries response"""
        publications = []
        
        try:
            result = data.get("result", {})
            
            for pubmed_id, article_data in result.items():
                if pubmed_id == "uids":  # Skip the uids field
                    continue
                
                # Extract article information
                article = {
                    "pubmed_id": pubmed_id,
                    "title": article_data.get("title", "").strip(),
                    "authors": self._extract_authors(article_data),
                    "journal": article_data.get("source", ""),
                    "publication_date": self._parse_publication_date(article_data),
                    "abstract": article_data.get("abstract", "").strip(),
                    "doi": self._extract_doi(article_data),
                    "keywords": self._extract_keywords(article_data)
                }
                
                publications.append(article)
                
        except Exception as e:
            print(f"Error parsing PubMed response: {e}")
        
        return publications
    
    def _extract_authors(self, article_data: Dict) -> List[str]:
        """Extract author names"""
        authors = []
        author_list = article_data.get("authors", [])
        
        for author in author_list:
            name = author.get("name", "")
            if name and name not in authors:
                authors.append(name)
        
        return authors
    
    def _parse_publication_date(self, article_data: Dict) -> Optional[str]:
        """Extract and parse publication date"""
        pubdate = article_data.get("pubdate", "")
        if not pubdate:
            return None
        
        try:
            # PubMed dates are in various formats, try to parse common ones
            if " " in pubdate:
                date_parts = pubdate.split(" ")
                if len(date_parts) >= 3:
                    # Format like "2023 Nov 15"
                    year = date_parts[0]
                    month = date_parts[1]
                    day = date_parts[2]
                    
                    # Convert month to number
                    month_map = {
                        "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
                        "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
                        "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"
                    }
                    
                    month_num = month_map.get(month, "01")
                    return f"{year}-{month_num}-{day.zfill(2)}"
            
            # If we can't parse, return as-is
            return pubdate
            
        except Exception:
            return pubdate
    
    def _extract_doi(self, article_data: Dict) -> str:
        """Extract DOI from article data"""
        article_ids = article_data.get("articleids", [])
        for article_id in article_ids:
            if article_id.get("idtype") == "doi":
                return article_id.get("value", "")
        return ""
    
    def _extract_keywords(self, article_data: Dict) -> List[str]:
        """Extract keywords from article data"""
        # PubMed doesn't always provide keywords in the summary
        # This would need to be extracted from the full article XML
        return []
    
    async def get_publication_by_id(self, pubmed_id: str) -> Optional[Dict]:
        """Get detailed information for a specific publication"""
        publications = await self.search_publications(query=pubmed_id, max_results=1)
        return publications[0] if publications else None
    
    async def get_similar_publications(self, reference_pub: Dict, max_results: int = 5) -> List[Dict]:
        """Find publications similar to a reference publication"""
        # Build query from reference publication
        title_words = reference_pub.get("title", "").split()[:5]  # Use first 5 words
        query = " ".join(title_words)
        
        similar_pubs = await self.search_publications(query=query, max_results=max_results + 1)
        
        # Remove the reference publication if it's in the results
        return [pub for pub in similar_pubs if pub.get("pubmed_id") != reference_pub.get("pubmed_id")][:max_results]
    
    async def search_by_condition(self, condition: str, max_results: int = 10) -> List[Dict]:
        """Search publications related to a specific medical condition"""
        query = f'"{condition}"[Title/Abstract] AND ("clinical trial"[Publication Type] OR "review"[Publication Type])'
        return await self.search_publications(query=query, max_results=max_results)
    
    async def get_recent_publications(self, days_back: int = 30, max_results: int = 20) -> List[Dict]:
        """Get recent publications from top medical journals"""
        # Top medical journals
        journals = [
            "New England Journal of Medicine",
            "The Lancet", 
            "Journal of the American Medical Association",
            "Nature Medicine",
            "Science",
            "Cell",
            "BMJ",
            "Annals of Internal Medicine"
        ]
        
        journal_query = " OR ".join([f'"{journal}"[Journal]' for journal in journals])
        return await self.search_publications(query=journal_query, max_results=max_results, days_back=days_back)

# Global instance
pubmed_service = PubMedService()
