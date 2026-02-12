# TroMill BizDev - Frontend

React frontend for RFP and opportunity discovery tool.

## Setup

### 1. Install Dependencies

```bash
cd ~/Projects/TroMillBizDev/frontend
npm install
```

### 2. Run Development Server

```bash
npm run dev
```

Frontend runs at: `http://localhost:5173`

## Features

### Search Form
- State/location selection
- Multiple customer type selection (Government, Private Sector)
- Industry filtering (NAICS-based)
- Custom product keywords
- Date range configuration
- Search radius selection

### Results Display
- Sortable, filterable results table
- Relevance scoring (color-coded)
- Opportunity type indicators (RFP vs Signal)
- Status tracking (New, Reviewed, Pursuing, Dismissed)
- Direct links to source documents
- Distance from mill (when available)

## Tech Stack

- **React 18** - UI framework
- **Vite** - Build tool & dev server
- **TailwindCSS** - Styling
- **React Query** - Server state management
- **Axios** - HTTP client

## Project Structure

```
src/
├── components/
│   ├── SearchForm.jsx      # Main search input form
│   └── ResultsTable.jsx    # Search results display
├── api.js                  # API client & endpoints
├── App.jsx                 # Main app component
├── main.jsx                # React entry point
└── index.css               # Global styles
```

## Development

The frontend proxies API requests to `http://localhost:8000` (configured in `vite.config.js`).

Make sure the backend is running before starting the frontend.

## Build for Production

```bash
npm run build
```

Optimized build output in `dist/` directory.
