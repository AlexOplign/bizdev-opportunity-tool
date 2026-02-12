import os
import anthropic
from typing import List, Dict, Any
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import json

class OpportunitySearchOrchestrator:
    """
    Orchestrates RFP and opportunity discovery using:
    1. Claude's web_search for news/signals
    2. SAM.gov scraping for government RFPs
    3. Claude for result interpretation and scoring
    """
    
    def __init__(self, anthropic_api_key: str = None):
        self.api_key = anthropic_api_key or os.getenv("ANTHROPIC_API_KEY")
        self.client = anthropic.Anthropic(api_key=self.api_key)
        
    def execute_search(self, search_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Execute a complete search based on parameters
        Returns list of opportunities (both RFPs and signals)
        """
        state = search_params.get("state")
        customer_types = search_params.get("customer_types", [])
        industries = search_params.get("industries", [])
        keywords = search_params.get("product_keywords", [])
        date_range_days = search_params.get("date_range_days", 30)
        
        all_results = []
        
        # 1. Search government RFPs if customer types include government
        gov_types = ["Federal Government", "State Government", "Local Government"]
        if any(ct in customer_types for ct in gov_types):
            gov_results = self._search_government_rfps(state, industries, keywords, date_range_days)
            all_results.extend(gov_results)
        
        # 2. Search for private sector signals
        if any("Private Sector" in ct for ct in customer_types):
            signal_results = self._search_private_signals(state, industries, keywords, date_range_days)
            all_results.extend(signal_results)
        
        # 3. Use Claude to interpret, deduplicate, and score results
        scored_results = self._score_and_interpret_results(all_results, search_params)
        
        return scored_results
    
    def _search_government_rfps(self, state: str, industries: List[str], 
                                keywords: List[str], days_back: int) -> List[Dict]:
        """Search SAM.gov and state procurement portals using Claude's web_search"""
        
        # Build search query
        keyword_str = " OR ".join(keywords) if keywords else "pallets dunnage crates"
        industry_str = " ".join(industries[:2]) if industries else "manufacturing"
        
        search_query = f"{state} government RFP {keyword_str} {industry_str} site:sam.gov OR site:.gov procurement"
        
        # Use Claude with web_search tool
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            tools=[{
                "type": "web_search_20250305",
                "name": "web_search"
            }],
            messages=[{
                "role": "user",
                "content": f"""Search for government RFPs and procurement opportunities for industrial lumber products (pallets, dunnage, crates) in {state}.

Search query: {search_query}

Find and extract:
1. RFP number/reference
2. Issuing agency
3. Location
4. Brief description
5. Deadline (if available)
6. Estimated value (if available)
7. Link to solicitation

Return results as a JSON array of opportunities found in the last {days_back} days."""
            }]
        )
        
        # Extract results from Claude's response
        results = self._parse_claude_response(message, "government")
        return results
    
    def _search_private_signals(self, state: str, industries: List[str], 
                               keywords: List[str], days_back: int) -> List[Dict]:
        """Search for private sector buying signals using Claude's web_search"""
        
        industry_str = " OR ".join(industries[:3]) if industries else "manufacturing"
        
        search_queries = [
            f"{state} manufacturing expansion new facility {industry_str}",
            f"{state} company hiring production supply chain {industry_str}",
            f"{state} manufacturing facility opening {industry_str}",
        ]
        
        all_signals = []
        
        for query in search_queries:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4000,
                tools=[{
                    "type": "web_search_20250305",
                    "name": "web_search"
                }],
                messages=[{
                    "role": "user",
                    "content": f"""Search for news about manufacturing companies in {state} that indicate potential need for industrial lumber products (pallets, dunnage, material handling).

Search query: {query}

Look for signals like:
- New facility announcements
- Expansion projects
- Hiring surges in production/operations
- Supply chain improvements
- New equipment installations

Extract:
1. Company name
2. Location
3. Industry
4. What's happening (expansion, new facility, etc.)
5. Why this indicates lumber/packaging needs
6. Source link
7. Date of announcement

Return as JSON array for news from the last {days_back} days."""
                }]
            )
            
            signals = self._parse_claude_response(message, "signal")
            all_signals.extend(signals)
        
        return all_signals
    
    def _parse_claude_response(self, message, opportunity_type: str) -> List[Dict]:
        """Parse Claude's response and extract structured opportunity data"""
        results = []
        
        # Extract text content from Claude's response
        text_content = ""
        for block in message.content:
            if hasattr(block, 'text'):
                text_content += block.text
        
        # Try to find JSON in the response
        try:
            # Look for JSON array or object in the text
            start_idx = text_content.find('[')
            end_idx = text_content.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = text_content[start_idx:end_idx]
                parsed_data = json.loads(json_str)
                
                # Normalize the data
                for item in parsed_data:
                    results.append({
                        "company_name": item.get("company", item.get("agency", item.get("issuing_agency", "Unknown"))),
                        "location": item.get("location", ""),
                        "title": item.get("title", item.get("description", "")[:100]),
                        "description": item.get("description", item.get("what_happening", "")),
                        "source_url": item.get("link", item.get("source_link", "")),
                        "source_type": "SAM.gov" if opportunity_type == "government" else "News",
                        "opportunity_type": "RFP" if opportunity_type == "government" else "Signal",
                        "urgency": item.get("deadline", ""),
                        "estimated_value": item.get("estimated_value", ""),
                        "raw_data": item
                    })
        except json.JSONDecodeError:
            # If JSON parsing fails, fall back to extracting info from text
            # For MVP, we'll return empty list if JSON parsing fails
            pass
        
        return results
    
    def _score_and_interpret_results(self, results: List[Dict], 
                                     search_params: Dict) -> List[Dict]:
        """Use Claude to score relevance and generate summaries"""
        
        if not results:
            return []
        
        # Prepare results for Claude
        results_json = json.dumps(results, indent=2)
        keywords = search_params.get("product_keywords", [])
        industries = search_params.get("industries", [])
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8000,
            messages=[{
                "role": "user",
                "content": f"""Analyze these RFP and business opportunities for a lumber mill that produces industrial pallets, dunnage, and crates.

Search criteria:
- Industries: {', '.join(industries)}
- Keywords: {', '.join(keywords)}

Opportunities found:
{results_json}

For each opportunity:
1. Generate a 2-3 sentence summary explaining WHY this is relevant to a lumber mill
2. Score relevance 0-100 (based on industry match, keywords, location, urgency)
3. Extract key requirements if mentioned
4. Identify any compliance needs (ISPM-15, heat treatment, etc.)

Return as JSON array with fields:
- original_index (0-based index from input)
- summary (your generated summary)
- relevance_score (0-100)
- requirements (list of strings)
- why_relevant (brief explanation)

Focus on opportunities that would need wooden pallets, crates, or dunnage for shipping/storage."""
            }]
        )
        
        # Parse scoring response
        scored_data = []
        text_content = ""
        for block in message.content:
            if hasattr(block, 'text'):
                text_content += block.text
        
        try:
            start_idx = text_content.find('[')
            end_idx = text_content.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = text_content[start_idx:end_idx]
                scored_data = json.loads(json_str)
        except:
            # If scoring fails, return original results with default scores
            for i, result in enumerate(results):
                result["relevance_score"] = 50.0
                result["summary"] = result.get("description", "")[:200]
                result["requirements"] = []
            return results
        
        # Merge scored data back with original results
        for score_item in scored_data:
            idx = score_item.get("original_index", 0)
            if idx < len(results):
                results[idx]["summary"] = score_item.get("summary", "")
                results[idx]["relevance_score"] = score_item.get("relevance_score", 50.0)
                results[idx]["requirements"] = score_item.get("requirements", [])
        
        # Sort by relevance score
        results.sort(key=lambda x: x.get("relevance_score", 0), reverse=True)
        
        return results


# Helper function to get master data for dropdowns
def get_master_data() -> Dict[str, Any]:
    """Return master data for frontend dropdowns"""
    return {
        "customer_types": [
            "Federal Government",
            "State Government",
            "Local Government (County/Municipal)",
            "Private Sector - Large Enterprise (>1000 employees)",
            "Private Sector - Mid-Market (100-1000 employees)",
            "Private Sector - Small Business (<100 employees)"
        ],
        "industries": [
            {"code": "333", "name": "Manufacturing - Heavy Equipment"},
            {"code": "336", "name": "Manufacturing - Automotive/Aerospace"},
            {"code": "3331", "name": "Manufacturing - Machinery"},
            {"code": "311", "name": "Food & Beverage Processing"},
            {"code": "325", "name": "Chemicals"},
            {"code": "Defense", "name": "Defense Contractors"},
            {"code": "493", "name": "Warehousing/Distribution"},
            {"code": "236", "name": "Construction"},
            {"code": "31-33", "name": "Any Manufacturing"}
        ],
        "search_radii": [
            "50mi",
            "100mi",
            "150mi",
            "250mi",
            "500mi",
            "Statewide",
            "Regional"
        ],
        "email_frequencies": [
            "daily",
            "weekly",
            "manual"
        ]
    }
