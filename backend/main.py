from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import os
from datetime import datetime

from models import init_db, get_db, SavedSearch, SearchResult
from schemas import (
    SearchRequest, SavedSearchCreate, SavedSearchUpdate,
    SearchResultResponse, SavedSearchResponse, SearchResultsResponse,
    MasterDataResponse
)
from search_orchestrator import OpportunitySearchOrchestrator, get_master_data

# Initialize FastAPI app
app = FastAPI(
    title="TroMill BizDev API",
    description="RFP and Opportunity Discovery Tool for Industrial Lumber Sales",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()
    print("Database initialized")

# Initialize search orchestrator
def get_orchestrator():
    """Dependency for search orchestrator"""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="ANTHROPIC_API_KEY not configured. Set it in your .env file."
        )
    return OpportunitySearchOrchestrator(api_key)


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "TroMill BizDev API",
        "version": "1.0.0"
    }


@app.get("/api/master-data", response_model=MasterDataResponse)
def get_master_data_endpoint():
    """Get master data for frontend dropdowns"""
    return get_master_data()


@app.post("/api/search", response_model=SearchResultsResponse)
def execute_search(
    search_request: SearchRequest,
    db: Session = Depends(get_db),
    orchestrator: OpportunitySearchOrchestrator = Depends(get_orchestrator)
):
    """
    Execute an RFP/opportunity search
    This is the main search endpoint that runs immediately
    """
    try:
        # Convert request to dict for orchestrator
        search_params = search_request.model_dump()
        
        # Execute search
        results = orchestrator.execute_search(search_params)
        
        # Save results to database (optional - for history tracking)
        db_results = []
        for result in results:
            db_result = SearchResult(
                company_name=result.get("company_name", "Unknown"),
                location=result.get("location"),
                opportunity_type=result.get("opportunity_type"),
                industry=result.get("industry"),
                title=result.get("title", ""),
                summary=result.get("summary"),
                description=result.get("description"),
                source_url=result.get("source_url"),
                source_type=result.get("source_type"),
                urgency=result.get("urgency"),
                estimated_value=result.get("estimated_value"),
                requirements=result.get("requirements", []),
                relevance_score=result.get("relevance_score", 0),
                status="new"
            )
            db.add(db_result)
            db_results.append(db_result)
        
        db.commit()
        
        # Refresh to get IDs
        for db_result in db_results:
            db.refresh(db_result)
        
        # Generate summary
        summary = f"Found {len(results)} opportunities"
        if results:
            avg_score = sum(r.get("relevance_score", 0) for r in results) / len(results)
            high_priority = sum(1 for r in results if r.get("relevance_score", 0) >= 70)
            summary += f" (avg relevance: {avg_score:.1f}, {high_priority} high priority)"
        
        return SearchResultsResponse(
            total=len(db_results),
            results=[SearchResultResponse.model_validate(r) for r in db_results],
            search_summary=summary
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )


@app.post("/api/saved-searches", response_model=SavedSearchResponse)
def create_saved_search(
    saved_search: SavedSearchCreate,
    db: Session = Depends(get_db)
):
    """Create a new saved search for scheduled alerts"""
    db_search = SavedSearch(
        name=saved_search.name,
        state=saved_search.state,
        search_radius=saved_search.search_radius,
        customer_types=saved_search.customer_types,
        industries=saved_search.industries,
        product_keywords=saved_search.product_keywords,
        date_range_days=saved_search.date_range_days,
        email_frequency=saved_search.email_frequency,
        is_active=saved_search.is_active
    )
    
    db.add(db_search)
    db.commit()
    db.refresh(db_search)
    
    return SavedSearchResponse.model_validate(db_search)


@app.get("/api/saved-searches", response_model=List[SavedSearchResponse])
def list_saved_searches(db: Session = Depends(get_db)):
    """List all saved searches"""
    searches = db.query(SavedSearch).order_by(SavedSearch.created_at.desc()).all()
    return [SavedSearchResponse.model_validate(s) for s in searches]


@app.get("/api/saved-searches/{search_id}", response_model=SavedSearchResponse)
def get_saved_search(search_id: int, db: Session = Depends(get_db)):
    """Get a specific saved search by ID"""
    search = db.query(SavedSearch).filter(SavedSearch.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Saved search not found")
    return SavedSearchResponse.model_validate(search)


@app.put("/api/saved-searches/{search_id}", response_model=SavedSearchResponse)
def update_saved_search(
    search_id: int,
    update_data: SavedSearchUpdate,
    db: Session = Depends(get_db)
):
    """Update a saved search"""
    search = db.query(SavedSearch).filter(SavedSearch.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Saved search not found")
    
    # Update fields that were provided
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(search, key, value)
    
    search.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(search)
    
    return SavedSearchResponse.model_validate(search)


@app.delete("/api/saved-searches/{search_id}")
def delete_saved_search(search_id: int, db: Session = Depends(get_db)):
    """Delete a saved search"""
    search = db.query(SavedSearch).filter(SavedSearch.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Saved search not found")
    
    db.delete(search)
    db.commit()
    
    return {"message": "Saved search deleted successfully"}


@app.post("/api/saved-searches/{search_id}/execute", response_model=SearchResultsResponse)
def execute_saved_search(
    search_id: int,
    db: Session = Depends(get_db),
    orchestrator: OpportunitySearchOrchestrator = Depends(get_orchestrator)
):
    """Execute a saved search and return results"""
    search = db.query(SavedSearch).filter(SavedSearch.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Saved search not found")
    
    # Convert saved search to search params
    search_params = {
        "state": search.state,
        "search_radius": search.search_radius,
        "customer_types": search.customer_types,
        "industries": search.industries,
        "product_keywords": search.product_keywords,
        "date_range_days": search.date_range_days
    }
    
    # Execute search
    results = orchestrator.execute_search(search_params)
    
    # Save results linked to this saved search
    db_results = []
    for result in results:
        db_result = SearchResult(
            saved_search_id=search_id,
            company_name=result.get("company_name", "Unknown"),
            location=result.get("location"),
            opportunity_type=result.get("opportunity_type"),
            industry=result.get("industry"),
            title=result.get("title", ""),
            summary=result.get("summary"),
            description=result.get("description"),
            source_url=result.get("source_url"),
            source_type=result.get("source_type"),
            urgency=result.get("urgency"),
            estimated_value=result.get("estimated_value"),
            requirements=result.get("requirements", []),
            relevance_score=result.get("relevance_score", 0),
            status="new"
        )
        db.add(db_result)
        db_results.append(db_result)
    
    # Update last_run timestamp
    search.last_run = datetime.utcnow()
    db.commit()
    
    for db_result in db_results:
        db.refresh(db_result)
    
    summary = f"Found {len(results)} new opportunities"
    
    return SearchResultsResponse(
        total=len(db_results),
        results=[SearchResultResponse.model_validate(r) for r in db_results],
        search_summary=summary
    )


@app.get("/api/results", response_model=List[SearchResultResponse])
def list_all_results(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all search results with pagination"""
    results = db.query(SearchResult).order_by(
        SearchResult.relevance_score.desc(),
        SearchResult.found_date.desc()
    ).offset(skip).limit(limit).all()
    
    return [SearchResultResponse.model_validate(r) for r in results]


@app.patch("/api/results/{result_id}/status")
def update_result_status(
    result_id: int,
    status: str,
    notes: str = None,
    db: Session = Depends(get_db)
):
    """Update the status of a search result (new, reviewed, pursuing, dismissed)"""
    result = db.query(SearchResult).filter(SearchResult.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    
    result.status = status
    if notes:
        result.notes = notes
    
    db.commit()
    db.refresh(result)
    
    return SearchResultResponse.model_validate(result)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
