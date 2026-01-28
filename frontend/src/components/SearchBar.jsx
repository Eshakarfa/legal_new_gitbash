import React, { useState } from 'react'
import { Search, ChevronDown, ChevronUp } from 'lucide-react'

const SearchBar = ({ onSearch }) => {
  const [searchMode, setSearchMode] = useState('hybrid')
  const [query, setQuery] = useState('')
  const [showFilters, setShowFilters] = useState(false)
  const [filters, setFilters] = useState({
    category: '',
    year_from: '',
    year_to: '',
    decision_outcome: '',
    articles: '',
    sections: ''
  })

  // ... (categories and outcomes arrays remain unchanged)
  const categories = [
    'Criminal',
    'Civil',
    'Constitutional',
    'Tax',
    'Labour',
    'Property',
    'Family',
    'Corporate'
  ]

  const outcomes = [
    'appeal_allowed',
    'appeal_dismissed',
    'appeal_partly_allowed',
    'petition_allowed',
    'petition_dismissed',
    'writ_allowed',
    'writ_dismissed'
  ]

  const handleSearch = () => {
    if (!query.trim()) return

    const processedFilters = {
      category: filters.category || undefined,
      year_from: filters.year_from ? parseInt(filters.year_from) : undefined,
      year_to: filters.year_to ? parseInt(filters.year_to) : undefined,
      decision_outcome: filters.decision_outcome || undefined,
      articles: filters.articles ? filters.articles.split(',').map(a => a.trim()).filter(Boolean) : undefined,
      sections: filters.sections ? filters.sections.split(',').map(s => s.trim()).filter(Boolean) : undefined
    }

    // Remove undefined values
    Object.keys(processedFilters).forEach(key => {
      if (processedFilters[key] === undefined) {
        delete processedFilters[key]
      }
    })

    onSearch({
      query,
      searchMode,
      filters: Object.keys(processedFilters).length > 0 ? processedFilters : undefined
    })
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  const getPlaceholder = () => {
    switch (searchMode) {
      case 'keyword':
        return 'Search by keywords... (e.g., "Article 21 privacy rights")'
      case 'semantic':
        return 'Describe your case... (e.g., "Appeal challenging conviction under Section 302 IPC with self-defence claim")'
      case 'hybrid':
        return 'Search keywords or describe case... (Best of both worlds)'
      default:
        return 'Search...'
    }
  }

  return (
    <div className="w-full max-w-4xl mx-auto">
      {/* Search Mode Toggle */}
      <div className="flex gap-2 mb-4">
        <button
          data-testid="keyword-search-tab"
          onClick={() => setSearchMode('keyword')}
          className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all ${searchMode === 'keyword'
              ? 'bg-indigo-600 text-white shadow-lg'
              : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-300'
            }`}
        >
          🔍 Keyword Search
        </button>
        <button
          data-testid="semantic-search-tab"
          onClick={() => setSearchMode('semantic')}
          className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all ${searchMode === 'semantic'
              ? 'bg-indigo-600 text-white shadow-lg'
              : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-300'
            }`}
        >
          🧠 Describe Your Case
        </button>
        <button
          data-testid="hybrid-search-tab"
          onClick={() => setSearchMode('hybrid')}
          className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all ${searchMode === 'hybrid'
              ? 'bg-indigo-600 text-white shadow-lg'
              : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-300'
            }`}
        >
          ⚖️ Hybrid Search
        </button>
      </div>

      {/* Search Input */}
      <div className="bg-white rounded-xl shadow-xl p-6">
        <div className="flex gap-3 mb-4">
          <div className="flex-1 relative">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
            <input
              data-testid="search-input"
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder={getPlaceholder()}
              className="w-full pl-12 pr-4 py-4 text-lg border-2 border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500 transition-colors"
            />
          </div>
          <button
            data-testid="search-button"
            onClick={handleSearch}
            className="px-8 py-4 bg-indigo-600 text-white font-semibold rounded-lg hover:bg-indigo-700 transition-colors shadow-lg hover:shadow-xl"
          >
            Search
          </button>
        </div>

        {/* Advanced Filters Toggle */}
        <button
          data-testid="toggle-filters-button"
          onClick={() => setShowFilters(!showFilters)}
          className="flex items-center gap-2 text-indigo-600 hover:text-indigo-700 font-medium"
        >
          {showFilters ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
          Advanced Filters
        </button>

        {/* Advanced Filters */}
        {showFilters && (
          <div className="mt-6 pt-6 border-t border-gray-200">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Category */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Category
                </label>
                <select
                  data-testid="category-filter"
                  value={filters.category}
                  onChange={(e) => setFilters({ ...filters, category: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
                >
                  <option value="">All Categories</option>
                  {categories.map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>

              {/* Decision Outcome */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Decision Outcome
                </label>
                <select
                  data-testid="outcome-filter"
                  value={filters.decision_outcome}
                  onChange={(e) => setFilters({ ...filters, decision_outcome: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
                >
                  <option value="">All Outcomes</option>
                  {outcomes.map(outcome => (
                    <option key={outcome} value={outcome}>{outcome.replace(/_/g, ' ').toUpperCase()}</option>
                  ))}
                </select>
              </div>

              {/* Year From */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Year From
                </label>
                <input
                  data-testid="year-from-filter"
                  type="number"
                  value={filters.year_from}
                  onChange={(e) => setFilters({ ...filters, year_from: e.target.value })}
                  placeholder="e.g., 2010"
                  min="1950"
                  max="2024"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>

              {/* Year To */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Year To
                </label>
                <input
                  data-testid="year-to-filter"
                  type="number"
                  value={filters.year_to}
                  onChange={(e) => setFilters({ ...filters, year_to: e.target.value })}
                  placeholder="e.g., 2024"
                  min="1950"
                  max="2024"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>

              {/* Articles */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Articles (comma-separated)
                </label>
                <input
                  data-testid="articles-filter"
                  type="text"
                  value={filters.articles}
                  onChange={(e) => setFilters({ ...filters, articles: e.target.value })}
                  placeholder="e.g., Article 21, Article 14"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>

              {/* Sections */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Sections (comma-separated)
                </label>
                <input
                  data-testid="sections-filter"
                  type="text"
                  value={filters.sections}
                  onChange={(e) => setFilters({ ...filters, sections: e.target.value })}
                  placeholder="e.g., Section 302 IPC, Section 420 IPC"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
                />
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default SearchBar