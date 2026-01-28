import React, { useState } from 'react'
import { Search, X } from 'lucide-react'

/**
 * ConstitutionSearchBar - Search bar for searching within Constitution
 */
const ConstitutionSearchBar = ({ 
  onSearch, 
  partFilter, 
  onPartFilterChange,
  availableParts = []
}) => {
  const [query, setQuery] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (query.trim()) {
      onSearch(query.trim())
    }
  }

  const handleClear = () => {
    setQuery('')
    if (onSearch) {
      onSearch('')
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-4">
      <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3">
        {/* Search Input */}
        <div className="flex-1 relative">
          <Search 
            className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" 
            size={20} 
          />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search within the Constitution..."
            className="
              w-full pl-10 pr-10 py-3 border border-gray-300 rounded-lg
              focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent
            "
            data-testid="constitution-search-input"
          />
          {query && (
            <button
              type="button"
              onClick={handleClear}
              className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
              data-testid="clear-search-button"
            >
              <X size={20} />
            </button>
          )}
        </div>

        {/* Part Filter (if available) */}
        {onPartFilterChange && availableParts.length > 0 && (
          <select
            value={partFilter || ''}
            onChange={(e) => onPartFilterChange(e.target.value || null)}
            className="
              px-4 py-3 border border-gray-300 rounded-lg
              focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent
              bg-white
            "
            data-testid="part-filter-select"
          >
            <option value="">All Parts</option>
            {availableParts.map((part) => (
              <option key={part} value={part}>{part}</option>
            ))}
          </select>
        )}

        {/* Search Button */}
        <button
          type="submit"
          disabled={!query.trim()}
          className="
            px-6 py-3 bg-indigo-600 text-white rounded-lg font-medium
            hover:bg-indigo-700 transition-colors
            disabled:bg-gray-300 disabled:cursor-not-allowed
            flex items-center justify-center gap-2
          "
          data-testid="search-button"
        >
          <Search size={20} />
          <span className="hidden sm:inline">Search</span>
        </button>
      </form>
    </div>
  )
}

export default ConstitutionSearchBar
