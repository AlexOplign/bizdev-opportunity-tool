# TroMill BizDev - Backend

FastAPI backend for RFP and opportunity discovery tool.

## Setup

### 1. Create Python Virtual Environment

```bash
cd ~/Projects/TroMillBizDev/backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.template .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 4. Run the Server

```bash
python main.py
```

Server runs at: `http://localhost:8000`

API docs available at: `http://localhost:8000/docs`

## API Endpoints

### Master Data
- `GET /api/master-data` - Get dropdown options for frontend

### Search
- `POST /api/search` - Execute immediate search
- `GET /api/results` - List all search results

### Saved Searches (for scheduled alerts)
- `POST /api/saved-searches` - Create new saved search
- `GET /api/saved-searches` - List all saved searches
- `GET /api/saved-searches/{id}` - Get specific saved search
- `PUT /api/saved-searches/{id}` - Update saved search
- `DELETE /api/saved-searches/{id}` - Delete saved search
- `POST /api/saved-searches/{id}/execute` - Run a saved search

### Result Management
- `PATCH /api/results/{id}/status` - Update result status (new, reviewed, pursuing, dismissed)

## Database

SQLite database (`tromillbizdev.db`) is created automatically on first run.

## Architecture

```
FastAPI (main.py)
  ├── Models (models.py) - SQLAlchemy database models
  ├── Schemas (schemas.py) - Pydantic request/response validation
  └── Search Orchestrator (search_orchestrator.py)
      ├── Uses Claude's web_search tool
      ├── Scrapes SAM.gov and state portals
      └── Scores and interprets results with Claude
```

## How It Works

1. **User submits search** → FastAPI receives request
2. **Search orchestrator** → Uses Claude's web_search to find RFPs and signals
3. **Claude interprets** → Scores relevance, generates summaries
4. **Results saved** → Stored in SQLite with metadata
5. **Frontend displays** → Results table with actionable insights

## Future Enhancements

- [ ] Celery + Redis for scheduled searches
- [ ] Email notifications with SendGrid
- [ ] PostgreSQL for production
- [ ] More sophisticated SAM.gov scraping
- [ ] PDF parsing for RFP documents
