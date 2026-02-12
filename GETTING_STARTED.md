# Getting Started with TroMill BizDev

## What You Have

A complete, working RFP discovery tool with:
- Python/FastAPI backend
- React frontend  
- Claude AI integration for intelligent search
- SQLite database for results tracking
- Beautiful, responsive UI

## Prerequisites

Before you start, you need:

1. **Python 3.9+** (check: `python3 --version`)
2. **Node.js 18+** (check: `node --version`)
3. **Anthropic API Key** - Get one at https://console.anthropic.com/

## First-Time Setup

### Step 1: Get Your API Key

1. Go to https://console.anthropic.com/
2. Sign in or create account
3. Navigate to API Keys
4. Create new key
5. Copy the key (starts with `sk-ant-`)

### Step 2: Configure the Project

```bash
cd ~/Projects/TroMillBizDev

# Copy environment template
cp backend/.env.template backend/.env

# Edit the file and add your API key
nano backend/.env
# or
vim backend/.env
```

Replace `your_api_key_here` with your actual API key:
```
ANTHROPIC_API_KEY=sk-ant-api03-xxxxx...
```

### Step 3: Install Dependencies

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
```

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

### Step 4: Start the Application

**Option A - Easy (uses startup script):**
```bash
./start.sh
```

**Option B - Manual (two separate terminals):**

Terminal 1 - Backend:
```bash
cd ~/Projects/TroMillBizDev/backend
source venv/bin/activate
python main.py
```

Terminal 2 - Frontend:
```bash
cd ~/Projects/TroMillBizDev/frontend
npm run dev
```

### Step 5: Open the App

Open your browser to: **http://localhost:5173**

## Using the Tool

### 1. Configure Your Search

**Required Fields:**
- **State** - Enter a U.S. state (e.g., "Ohio", "Kentucky")
- **Customer Types** - Check at least one:
  - Federal Government
  - State Government
  - Local Government
  - Private Sector (various sizes)
- **Industries** - Check at least one relevant industry

**Optional Fields:**
- **Search Radius** - How far from the state to search
- **Product Keywords** - Add specific terms (e.g., "pallets", "dunnage")
- **Date Range** - How far back to search (7-90 days)

### 2. Execute Search

Click **"Search Opportunities"**

The tool will:
1. Search government procurement sites (SAM.gov, state portals)
2. Search news for private sector signals (expansions, hiring, etc.)
3. Use Claude AI to score relevance (0-100)
4. Generate actionable summaries for each opportunity

**This takes 30-60 seconds** - be patient!

### 3. Review Results

Results table shows:
- **Score** - Relevance (green = high, yellow = medium, red = low)
- **Company/Agency** - Who's buying
- **Type** - RFP (formal) or Signal (informal opportunity)
- **Location** - Where they are
- **Summary** - AI-generated "why this matters"
- **Urgency** - Deadline or timing info
- **Status** - Track your pipeline
- **Source** - Link to original posting

### 4. Manage Opportunities

Use the **Status** dropdown to track each opportunity:
- **New** - Just found it
- **Reviewed** - You've looked at it
- **Pursuing** - Actively working on it
- **Dismissed** - Not a fit

## Example Search

**Scenario:** Find opportunities for a lumber mill in Ohio that sells to manufacturers

**Configuration:**
- State: `Ohio`
- Search Radius: `150mi`
- Customer Types: 
  - ✅ Private Sector - Large Enterprise
  - ✅ Private Sector - Mid-Market
  - ✅ State Government
- Industries:
  - ✅ Manufacturing - Heavy Equipment
  - ✅ Manufacturing - Automotive/Aerospace
  - ✅ Warehousing/Distribution
- Keywords: `pallets`, `dunnage`, `material handling`
- Date Range: `30 days`

Click **Search** and wait for results!

## Troubleshooting

### Backend won't start
```bash
# Make sure you're in the virtual environment
cd backend
source venv/bin/activate

# Check for errors
python main.py
```

Common issues:
- Missing API key in .env
- Port 8000 already in use
- Missing dependencies (run `pip install -r requirements.txt`)

### Frontend won't start
```bash
cd frontend

# Reinstall dependencies
rm -rf node_modules
npm install

# Try again
npm run dev
```

Common issues:
- Node version too old (need 18+)
- Port 5173 already in use
- Missing dependencies

### "Search failed" error
- Check backend logs for details
- Verify ANTHROPIC_API_KEY is correct
- Make sure you have API credits

### No results found
- Try broader search criteria
- Increase date range
- Remove very specific keywords
- Check different customer types

## API Documentation

While backend is running, visit: **http://localhost:8000/docs**

Interactive API documentation with test interface.

## Next Steps

### For Your Friend

Once this is working well, consider:

1. **Saved Searches** - Set up recurring weekly searches
2. **Email Alerts** - Get results delivered automatically
3. **Export to CSV** - Download results for external tools
4. **Custom Industries** - Add specific NAICS codes for their niche

### Development

Want to customize or extend?

- Backend code: `backend/main.py`, `backend/search_orchestrator.py`
- Frontend code: `frontend/src/App.jsx`, `frontend/src/components/`
- Database models: `backend/models.py`

## Getting Help

Questions or issues?

1. Check the main README.md
2. Review backend/README.md and frontend/README.md
3. Contact Alex

## What Makes This Powerful

1. **Finds Hidden Opportunities** - Catches buying signals before RFP drops
2. **AI-Powered Prioritization** - Claude scores based on actual fit
3. **Time Saver** - Automates hours of manual research
4. **Comprehensive** - Searches gov + private sector in one go
5. **Actionable** - Summaries explain WHY each opportunity matters

**Example Output:**

> "Acme Manufacturing announced $50M expansion of their Cleveland facility with 200 new hires in production roles. Relevance: Heavy equipment manufacturers require industrial pallets and dunnage for shipping finished goods. Proximity to your mill (45 miles) makes this a strong target for custom pallet solutions."

That's intelligence you can act on immediately.

---

**Ready to find some opportunities? Fire it up and let me know how it works!**
