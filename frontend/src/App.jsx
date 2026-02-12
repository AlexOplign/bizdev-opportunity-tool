import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import SearchForm from './components/SearchForm'
import ResultsTable from './components/ResultsTable'
import { api } from './api'

function App() {
  const [searchResults, setSearchResults] = useState(null)
  const queryClient = useQueryClient()

  // Mutation for executing search
  const searchMutation = useMutation({
    mutationFn: (searchParams) => api.executeSearch(searchParams),
    onSuccess: (response) => {
      setSearchResults(response.data)
    },
    onError: (error) => {
      console.error('Search failed:', error)
      alert('Search failed: ' + (error.response?.data?.detail || error.message))
    }
  })

  // Mutation for updating result status
  const updateStatusMutation = useMutation({
    mutationFn: ({ resultId, status }) => api.updateResultStatus(resultId, status),
    onSuccess: () => {
      queryClient.invalidateQueries(['results'])
      // Update local state
      if (searchResults?.results) {
        setSearchResults(prev => ({
          ...prev,
          results: prev.results.map(r => 
            r.id === updateStatusMutation.variables.resultId 
              ? { ...r, status: updateStatusMutation.variables.status }
              : r
          )
        }))
      }
    }
  })

  const handleSearch = (searchParams) => {
    searchMutation.mutate(searchParams)
  }

  const handleStatusUpdate = (resultId, status) => {
    updateStatusMutation.mutate({ resultId, status })
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900">
            TroMill BizDev - RFP Discovery Tool
          </h1>
          <p className="mt-1 text-sm text-gray-600">
            Find government RFPs and private sector opportunities for industrial lumber products
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Search Form - Left Side */}
          <div className="lg:col-span-1">
            <SearchForm 
              onSearchSubmit={handleSearch}
              isLoading={searchMutation.isPending}
            />
          </div>

          {/* Results - Right Side */}
          <div className="lg:col-span-2">
            {searchMutation.isPending && (
              <div className="bg-white shadow-md rounded-lg p-8 text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                <p className="mt-4 text-gray-600">Searching for opportunities...</p>
                <p className="mt-2 text-sm text-gray-500">
                  This may take 30-60 seconds as we search government databases and news sources
                </p>
              </div>
            )}

            {searchMutation.isError && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-800">
                <p className="font-medium">Search Error</p>
                <p className="text-sm mt-1">
                  {searchMutation.error?.response?.data?.detail || searchMutation.error?.message}
                </p>
              </div>
            )}

            {searchResults && !searchMutation.isPending && (
              <ResultsTable
                results={searchResults.results}
                summary={searchResults.search_summary}
                onStatusUpdate={handleStatusUpdate}
              />
            )}

            {!searchResults && !searchMutation.isPending && (
              <div className="bg-white shadow-md rounded-lg p-12 text-center">
                <svg
                  className="mx-auto h-12 w-12 text-gray-400"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                  />
                </svg>
                <h3 className="mt-2 text-sm font-medium text-gray-900">No results yet</h3>
                <p className="mt-1 text-sm text-gray-500">
                  Configure your search criteria and click "Search Opportunities" to get started
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Info Box */}
        <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
          <h3 className="text-lg font-medium text-blue-900 mb-2">How It Works</h3>
          <div className="text-sm text-blue-800 space-y-2">
            <p>
              <strong>1. Government RFPs:</strong> Searches SAM.gov and state procurement portals for formal solicitations
            </p>
            <p>
              <strong>2. Private Signals:</strong> Finds news about facility expansions, hiring surges, and supply chain improvements
            </p>
            <p>
              <strong>3. AI Analysis:</strong> Claude scores each opportunity's relevance and generates actionable summaries
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
