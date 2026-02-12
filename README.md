# TroMill BizDev - RFP & Opportunity Discovery Tool

AI-powered RFP and business opportunity discovery tool for industrial lumber sales. Finds government RFPs and private sector buying signals for pallet, dunnage, and crate manufacturers.

## Overview

This tool helps lumber mill sales teams:
1. **Find Government RFPs** - Searches SAM.gov and state procurement portals
2. **Detect Private Sector Signals** - Identifies facility expansions, hiring surges, supply chain improvements
3. **Score & Prioritize** - Uses Claude AI to analyze relevance and generate actionable summaries
4. **Track Opportunities** - Manage pipeline with status tracking and notes

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Anthropic API key ([get one here](https://console.anthropic.com/))

### 1. Backend Setup

```bash
cd ~/Projects/TroMillBizDev/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.template .env
# Edit .env and add your ANTHROPIC_API_KEY

# Run server
python main.py
```

Backend runs at: `http://localhost:8000`

### 2. Frontend Setup

```bash
cd ~/Projects/TroMillBizDev/frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Frontend runs at: `http://localhost:5173`

### 3. Open Browser

Navigate to `http://localhost:5173` and start searching!

## Features

### MVP (Current)
- ✅ Multi-criteria search (state, customer type, industry, keywords)
- ✅ Government RFP discovery via web search
- ✅ Private sector signal detection (expansions, hiring, supply chain news)
- ✅ AI-powered relevance scoring and summarization
- ✅ Results filtering and status tracking
- ✅ Saved searches (database only, no scheduling yet)

### Coming Soon
- [ ] Weekly email alerts (Celery + Redis)
- [ ] Advanced SAM.gov scraping
- [ ] PDF document parsing
- [ ] Export to CSV/Excel
- [ ] Multi-user support
- [ ] Dashboard analytics

## Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   React     │ ◄────► │   FastAPI    │ ◄────► │   Claude    │
│   Frontend  │  HTTP   │   Backend    │   API   │  (Anthropic)│
└─────────────┘         └──────────────┘         └─────────────┘
                              │
                              ▼
                        ┌──────────────┐
                        │   SQLite     │
                        │   Database   │
                        └──────────────┘
```

## Tech Stack

**Backend:**
- FastAPI - Modern Python web framework
- SQLAlchemy - ORM for database
- Anthropic SDK - Claude AI integration
- BeautifulSoup - Web scraping

**Frontend:**
- React 18 - UI framework
- Vite - Build tool
- TailwindCSS - Styling
- React Query - State management

## Search Workflow

1. User configures search (state, industries, keywords, etc.)
2. Backend orchestrator executes parallel searches:
   - Claude web_search for government RFPs
   - Claude web_search for private sector news/signals
3. Claude analyzes and scores each result (0-100 relevance)
4. Results saved to database with metadata
5. Frontend displays sorted, filterable results table

## API Documentation

Once backend is running, visit: `http://localhost:8000/docs`

Key endpoints:
- `POST /api/search` - Execute immediate search
- `POST /api/saved-searches` - Create scheduled search
- `GET /api/results` - List all results
- `PATCH /api/results/{id}/status` - Update opportunity status

## Configuration

### Environment Variables (.env)

```bash
ANTHROPIC_API_KEY=your_api_key_here
DATABASE_URL=sqlite:///./tromillbizdev.db
```

### Search Parameters

**Customer Types:**
- Federal Government
- State Government
- Local Government
- Private Sector (Large/Mid/Small)

**Industries (NAICS):**
- Manufacturing - Heavy Equipment (333)
- Manufacturing - Automotive/Aerospace (336)
- Food & Beverage (311)
- Warehousing/Distribution (493)
- And more...

**Search Radius:**
- 50mi, 100mi, 150mi, 250mi, 500mi
- Statewide, Regional

## Database Schema

**saved_searches** - User's saved search criteria
**search_results** - Individual opportunities found

See `backend/models.py` for full schema.

## Development

### Backend Testing
```bash
cd backend
pytest  # (tests to be added)
```

### Frontend Development
```bash
cd frontend
npm run dev  # Hot reload enabled
npm run build  # Production build
```

## Roadmap

### Phase 1: MVP ✅
- Basic search functionality
- Government + private sector discovery
- AI scoring and summarization
- Status tracking

### Phase 2: Automation
- Celery workers for scheduled searches
- Email notifications (SendGrid)
- Weekly digest emails

### Phase 3: Intelligence
- Historical win/loss analysis
- Predictive scoring based on past success
- Automated follow-up reminders
- Integration with CRM

### Phase 4: Scale
- PostgreSQL migration
- Multi-tenant support
- Team collaboration features
- Mobile app

## Contributing

This is a private tool for TroMill. Contact Alex for access.

## License

Proprietary - TroMill BizDev 2025

## Support

Questions? Contact: alex@oplign.com
