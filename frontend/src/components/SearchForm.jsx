import React, { useState, useEffect } from 'react'
import { api } from '../api'

export default function SearchForm({ onSearchSubmit, isLoading }) {
  const [masterData, setMasterData] = useState(null)
  const [formData, setFormData] = useState({
    state: 'Ohio',
    search_radius: '100mi',
    customer_types: [],
    industries: [],
    product_keywords: [],
    date_range_days: 30,
    opportunity_type: 'undetermined'
  })
  
  const [keywordInput, setKeywordInput] = useState('')

  useEffect(() => {
    // Load master data for dropdowns
    api.getMasterData()
      .then(response => setMasterData(response.data))
      .catch(error => console.error('Failed to load master data:', error))
  }, [])

  const handleSubmit = (e) => {
    e.preventDefault()
    onSearchSubmit(formData)
  }

  const handleCheckboxChange = (field, value) => {
    setFormData(prev => {
      const currentValues = prev[field]
      if (currentValues.includes(value)) {
        return { ...prev, [field]: currentValues.filter(v => v !== value) }
      } else {
        return { ...prev, [field]: [...currentValues, value] }
      }
    })
  }

  const addKeyword = () => {
    if (keywordInput.trim() && !formData.product_keywords.includes(keywordInput.trim())) {
      setFormData(prev => ({
        ...prev,
        product_keywords: [...prev.product_keywords, keywordInput.trim()]
      }))
      setKeywordInput('')
    }
  }

  const removeKeyword = (keyword) => {
    setFormData(prev => ({
      ...prev,
      product_keywords: prev.product_keywords.filter(k => k !== keyword)
    }))
  }

  if (!masterData) {
    return <div className="text-center py-8">Loading form...</div>
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white shadow-md rounded-lg p-6 space-y-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-4">RFP & Opportunity Search</h2>
      
      {/* State */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          State *
        </label>
        <input
          type="text"
          value={formData.state}
          onChange={(e) => setFormData({ ...formData, state: e.target.value })}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          placeholder="e.g., Ohio"
          required
        />
      </div>

      {/* Search Radius */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Search Radius
        </label>
        <select
          value={formData.search_radius}
          onChange={(e) => setFormData({ ...formData, search_radius: e.target.value })}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          {masterData.search_radii.map(radius => (
            <option key={radius} value={radius}>{radius}</option>
          ))}
        </select>
      </div>

      {/* Customer Types */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Customer Types * (select at least one)
        </label>
        <div className="space-y-2">
          {masterData.customer_types.map(type => (
            <label key={type} className="flex items-center">
              <input
                type="checkbox"
                checked={formData.customer_types.includes(type)}
                onChange={() => handleCheckboxChange('customer_types', type)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">{type}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Industries */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Industries * (select at least one)
        </label>
        <div className="space-y-2 max-h-64 overflow-y-auto border border-gray-200 rounded-lg p-3">
          {masterData.industries.map(industry => (
            <label key={industry.code} className="flex items-center">
              <input
                type="checkbox"
                checked={formData.industries.includes(industry.name)}
                onChange={() => handleCheckboxChange('industries', industry.name)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">
                {industry.name} <span className="text-gray-500">({industry.code})</span>
              </span>
            </label>
          ))}
        </div>
      </div>

      {/* Product Keywords */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Product Keywords (optional)
        </label>
        <div className="flex gap-2 mb-2">
          <input
            type="text"
            value={keywordInput}
            onChange={(e) => setKeywordInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addKeyword())}
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="e.g., pallets, dunnage, crates"
          />
          <button
            type="button"
            onClick={addKeyword}
            className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300"
          >
            Add
          </button>
        </div>
        <div className="flex flex-wrap gap-2">
          {formData.product_keywords.map(keyword => (
            <span
              key={keyword}
              className="inline-flex items-center px-3 py-1 rounded-full text-sm bg-blue-100 text-blue-800"
            >
              {keyword}
              <button
                type="button"
                onClick={() => removeKeyword(keyword)}
                className="ml-2 text-blue-600 hover:text-blue-800"
              >
                ×
              </button>
            </span>
          ))}
        </div>
      </div>

      {/* Date Range */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Search Last (days)
        </label>
        <select
          value={formData.date_range_days}
          onChange={(e) => setFormData({ ...formData, date_range_days: parseInt(e.target.value) })}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value="7">7 days</option>
          <option value="30">30 days</option>
          <option value="60">60 days</option>
          <option value="90">90 days</option>
        </select>
      </div>

      {/* Opportunity Type */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Opportunity Type
        </label>
        <select
          value={formData.opportunity_type}
          onChange={(e) => setFormData({ ...formData, opportunity_type: e.target.value })}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value="undetermined">Undetermined (All)</option>
          <option value="rfp">Formal RFP Only</option>
          <option value="signal">Informal Signals Only</option>
        </select>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading || formData.customer_types.length === 0 || formData.industries.length === 0}
        className="w-full px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
      >
        {isLoading ? 'Searching...' : 'Search Opportunities'}
      </button>
    </form>
  )
}
