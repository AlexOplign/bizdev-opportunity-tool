from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Search Request Schemas
class SearchRequest(BaseModel):
    """Input schema for RFP/opportunity search"""
    state: str = Field(..., description="Primary state for search (e.g., 'Ohio')")
    search_radius: Optional[str] = Field("100mi", description="Search radius from location")
    customer_types: List[str] = Field(..., description="List of customer types to search")
    industries: List[str] = Field(..., description="List of industries/NAICS codes")
    product_keywords: List[str] = Field(default=[], description="Specific product keywords")
    date_range_days: int = Field(30, description="How many days back to search")
    opportunity_type: Optional[str] = Field("undetermined", description="RFP, Signal, or Undetermined")
    
    class Config:
        json_schema_extra = {
            "example": {
                "state": "Ohio",
                "search_radius": "100mi",
                "customer_types": ["Federal Government", "State Government"],
                "industries": ["Manufacturing - Heavy Equipment", "Manufacturing - Automotive/Aerospace"],
                "product_keywords": ["pallets", "dunnage", "crates"],
                "date_range_days": 30,
                "opportunity_type": "undetermined"
            }
        }


class SavedSearchCreate(BaseModel):
    """Schema for creating a saved search"""
    name: str = Field(..., description="User-friendly name for this search")
    state: str
    search_radius: Optional[str] = "100mi"
    customer_types: List[str]
    industries: List[str]
    product_keywords: List[str] = []
    date_range_days: int = 30
    email_frequency: str = "weekly"
    is_active: bool = True


class SavedSearchUpdate(BaseModel):
    """Schema for updating a saved search"""
    name: Optional[str] = None
    state: Optional[str] = None
    search_radius: Optional[str] = None
    customer_types: Optional[List[str]] = None
    industries: Optional[List[str]] = None
    product_keywords: Optional[List[str]] = None
    date_range_days: Optional[int] = None
    email_frequency: Optional[str] = None
    is_active: Optional[bool] = None


# Response Schemas
class SearchResultResponse(BaseModel):
    """Response schema for individual search result"""
    id: int
    company_name: str
    location: Optional[str]
    distance_miles: Optional[float]
    opportunity_type: Optional[str]
    industry: Optional[str]
    title: str
    summary: Optional[str]
    source_url: Optional[str]
    source_type: Optional[str]
    urgency: Optional[str]
    estimated_value: Optional[str]
    relevance_score: Optional[float]
    status: str
    found_date: datetime
    
    class Config:
        from_attributes = True


class SavedSearchResponse(BaseModel):
    """Response schema for saved search"""
    id: int
    name: str
    state: str
    search_radius: Optional[str]
    customer_types: List
    industries: List
    product_keywords: List
    date_range_days: int
    email_frequency: str
    is_active: bool
    last_run: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class SearchResultsResponse(BaseModel):
    """Response containing multiple search results"""
    total: int
    results: List[SearchResultResponse]
    search_summary: Optional[str]


# Master Data Schemas (for dropdowns)
class MasterDataResponse(BaseModel):
    """Master data for frontend dropdowns"""
    customer_types: List[str]
    industries: List[dict]  # [{"code": "333", "name": "Manufacturing - Heavy Equipment"}]
    search_radii: List[str]
    email_frequencies: List[str]
