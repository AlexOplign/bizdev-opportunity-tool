from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class SavedSearch(Base):
    """User's saved search criteria for weekly email alerts"""
    __tablename__ = "saved_searches"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # User-friendly name
    
    # Search parameters (stored as JSON for flexibility)
    state = Column(String, nullable=False)
    search_radius = Column(String)  # e.g., "100mi", "statewide"
    customer_types = Column(JSON)  # List of selected customer types
    industries = Column(JSON)  # List of NAICS codes/categories
    product_keywords = Column(JSON)  # List of keywords
    date_range_days = Column(Integer, default=30)
    
    # Alert settings
    email_frequency = Column(String, default="weekly")  # daily, weekly, manual
    last_run = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship to results
    results = relationship("SearchResult", back_populates="saved_search", cascade="all, delete-orphan")


class SearchResult(Base):
    """Individual RFP or opportunity found by a search"""
    __tablename__ = "search_results"
    
    id = Column(Integer, primary_key=True, index=True)
    saved_search_id = Column(Integer, ForeignKey("saved_searches.id"), nullable=True)
    
    # Opportunity details
    company_name = Column(String, nullable=False)
    location = Column(String)  # City, State
    distance_miles = Column(Float, nullable=True)  # Distance from mill
    
    opportunity_type = Column(String)  # "RFP", "Signal", "Undetermined"
    industry = Column(String)
    naics_code = Column(String, nullable=True)
    
    # Content
    title = Column(String, nullable=False)
    summary = Column(Text)  # AI-generated summary
    description = Column(Text)  # Full description if available
    
    # Metadata
    source_url = Column(String)
    source_type = Column(String)  # "SAM.gov", "News", "LinkedIn", etc.
    
    urgency = Column(String)  # "High", "Medium", "Low" or deadline date
    estimated_value = Column(String, nullable=True)  # "$50k-$250k" or specific
    
    # Compliance/special requirements
    requirements = Column(JSON)  # List of special requirements
    
    # Scoring
    relevance_score = Column(Float)  # 0-100, AI-generated relevance
    
    # Status tracking
    status = Column(String, default="new")  # new, reviewed, pursuing, dismissed
    notes = Column(Text, nullable=True)
    
    found_date = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    saved_search = relationship("SavedSearch", back_populates="results")


# Database setup
DATABASE_URL = "sqlite:///./tromillbizdev.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
