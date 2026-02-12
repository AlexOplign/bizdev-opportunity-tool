import React from 'react'

export default function ResultsTable({ results, summary, onStatusUpdate }) {
  const getRelevanceColor = (score) => {
    if (score >= 70) return 'text-green-600 bg-green-50'
    if (score >= 50) return 'text-yellow-600 bg-yellow-50'
    return 'text-red-600 bg-red-50'
  }

  const getTypeColor = (type) => {
    if (type === 'RFP') return 'bg-blue-100 text-blue-800'
    if (type === 'Signal') return 'bg-purple-100 text-purple-800'
    return 'bg-gray-100 text-gray-800'
  }

  const handleStatusChange = (resultId, newStatus) => {
    onStatusUpdate(resultId, newStatus)
  }

  if (!results || results.length === 0) {
    return (
      <div className="bg-white shadow-md rounded-lg p-8 text-center text-gray-500">
        No results yet. Submit a search to find opportunities.
      </div>
    )
  }

  return (
    <div className="bg-white shadow-md rounded-lg overflow-hidden">
      {summary && (
        <div className="bg-blue-50 border-b border-blue-100 px-6 py-4">
          <p className="text-sm text-blue-800 font-medium">{summary}</p>
        </div>
      )}
      
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Score
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Company / Agency
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Type
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Location
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Summary
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Urgency
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Source
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {results.map((result) => (
              <tr key={result.id} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getRelevanceColor(result.relevance_score)}`}>
                    {result.relevance_score ? Math.round(result.relevance_score) : 'N/A'}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm font-medium text-gray-900">{result.company_name}</div>
                  <div className="text-sm text-gray-500">{result.industry || 'N/A'}</div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getTypeColor(result.opportunity_type)}`}>
                    {result.opportunity_type || 'Unknown'}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {result.location || 'N/A'}
                  {result.distance_miles && (
                    <div className="text-xs text-gray-400">
                      {Math.round(result.distance_miles)} mi
                    </div>
                  )}
                </td>
                <td className="px-6 py-4 text-sm text-gray-700 max-w-md">
                  <div className="font-medium mb-1">{result.title}</div>
                  <div className="text-gray-600 line-clamp-3">{result.summary || result.description || 'No summary available'}</div>
                  {result.estimated_value && (
                    <div className="mt-1 text-xs text-green-600 font-medium">
                      Est. Value: {result.estimated_value}
                    </div>
                  )}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {result.urgency || 'No deadline'}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <select
                    value={result.status}
                    onChange={(e) => handleStatusChange(result.id, e.target.value)}
                    className="text-sm border border-gray-300 rounded px-2 py-1 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="new">New</option>
                    <option value="reviewed">Reviewed</option>
                    <option value="pursuing">Pursuing</option>
                    <option value="dismissed">Dismissed</option>
                  </select>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  {result.source_url ? (
                    <a
                      href={result.source_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:text-blue-800 text-sm"
                    >
                      {result.source_type || 'View'}
                    </a>
                  ) : (
                    <span className="text-gray-400 text-sm">No link</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
