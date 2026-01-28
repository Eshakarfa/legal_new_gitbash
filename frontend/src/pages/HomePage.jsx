import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import SearchBar from '../components/SearchBar'
import { Scale, BookOpen, BarChart3, Bot } from 'lucide-react'

const HomePage = () => {
  const navigate = useNavigate()
  const [recentSearches, setRecentSearches] = useState(() => {
    const saved = localStorage.getItem('recentSearches')
    return saved ? JSON.parse(saved) : []
  })

  const handleSearch = (searchParams) => {
    // Save to recent searches
    const newSearch = {
      query: searchParams.query,
      mode: searchParams.searchMode,
      timestamp: new Date().toISOString()
    }

    const updated = [newSearch, ...recentSearches.slice(0, 4)]
    setRecentSearches(updated)
    localStorage.setItem('recentSearches', JSON.stringify(updated))

    // Navigate to search results
    const params = new URLSearchParams({
      type: searchParams.searchMode,
      query: searchParams.query,
      ...(searchParams.filters && { filters: JSON.stringify(searchParams.filters) })
    })
    navigate(`/search?${params.toString()}`)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-4">
            <Scale size={48} className="text-indigo-600" />
          </div>
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            Legal Research Assistant
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            AI-Powered Legal Research for Supreme Court of India Judgments
          </p>
          <p className="text-md text-gray-500 mt-2">
            Search through 500 Supreme Court judgments using advanced AI technology
          </p>
        </div>

        {/* Search Bar */}
        <div className="mb-12">
          <SearchBar onSearch={handleSearch} />
        </div>

        {/* Features Section */}
        <div className="max-w-4xl mx-auto mb-12">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow">
              <div className="text-3xl mb-3">🔍</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Keyword Search</h3>
              <p className="text-sm text-gray-600">
                Fast BM25-based search with highlighted terms and advanced filters
              </p>
            </div>
            <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow">
              <div className="text-3xl mb-3">🧠</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Semantic Search</h3>
              <p className="text-sm text-gray-600">
                AI-powered Legal-BERT embeddings for context-aware case discovery
              </p>
            </div>
            <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow">
              <div className="text-3xl mb-3">⚖️</div>
              <h3 className="text-lg font-bold text-gray-900 mb-2">Hybrid Search</h3>
              <p className="text-sm text-gray-600">
                Best of both worlds - combines keyword and semantic approaches
              </p>
            </div>
          </div>
        </div>

        {/* AI Research Assistant - Featured Card */}
        <div className="max-w-4xl mx-auto mb-12">
          <button
            onClick={() => navigate('/legal-research')}
            className="w-full p-6 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 rounded-xl shadow-lg hover:shadow-2xl transition-all transform hover:scale-[1.02] text-left"
            data-testid="ai-research-assistant-link"
          >
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 bg-white/20 rounded-xl flex items-center justify-center">
                <Bot className="text-white" size={32} />
              </div>
              <div className="flex-1">
                <h3 className="text-xl font-bold text-white">🤖 AI Legal Research Assistant</h3>
                <p className="text-white/80 mt-1">
                  Conduct comprehensive legal research with AI. Upload documents, get evidence-based reports with verified citations from IndianKanoon.
                </p>
                <div className="flex flex-wrap gap-2 mt-3">
                  <span className="bg-white/20 px-2 py-0.5 rounded text-xs text-white">IndianKanoon API</span>
                  <span className="bg-white/20 px-2 py-0.5 rounded text-xs text-white">Gemini AI</span>
                  <span className="bg-white/20 px-2 py-0.5 rounded text-xs text-white">PDF Analysis</span>
                  <span className="bg-white/20 px-2 py-0.5 rounded text-xs text-white">Follow-up Chat</span>
                </div>
              </div>
              <div className="text-white/80">
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            </div>
          </button>
        </div>

        {/* Quick Links */}
        <div className="max-w-4xl mx-auto mb-12">
          <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">Quick Links</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <button
              onClick={() => navigate('/constitution')}
              className="p-4 bg-white rounded-lg shadow hover:shadow-lg transition-shadow text-left border border-gray-200"
              data-testid="browse-constitution-link"
            >
              <div className="flex items-center gap-3">
                <BookOpen className="text-indigo-600" size={24} />
                <div>
                  <h3 className="font-semibold text-gray-900">Browse Constitution</h3>
                  <p className="text-sm text-gray-600">Explore Constitution articles</p>
                </div>
              </div>
            </button>
            <button
              onClick={() => navigate('/analytics')}
              className="p-4 bg-white rounded-lg shadow hover:shadow-lg transition-shadow text-left border border-gray-200"
              data-testid="view-analytics-link"
            >
              <div className="flex items-center gap-3">
                <BarChart3 className="text-indigo-600" size={24} />
                <div>
                  <h3 className="font-semibold text-gray-900">View Analytics</h3>
                  <p className="text-sm text-gray-600">Case statistics and trends</p>
                </div>
              </div>
            </button>
          </div>
        </div>

        {/* Recent Searches */}
        {recentSearches.length > 0 && (
          <div className="max-w-4xl mx-auto">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Recent Searches</h2>
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="space-y-3">
                {recentSearches.map((search, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between p-3 hover:bg-gray-50 rounded-lg cursor-pointer"
                    onClick={() => handleSearch({ query: search.query, searchMode: search.mode })}
                  >
                    <div>
                      <span className="text-sm font-medium text-gray-900">{search.query}</span>
                      <span className="ml-2 text-xs text-gray-500">({search.mode})</span>
                    </div>
                    <span className="text-xs text-gray-400">
                      {new Date(search.timestamp).toLocaleDateString()}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Usage Instructions */}
        <div className="max-w-4xl mx-auto mt-12">
          <div className="bg-white rounded-xl shadow-lg p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">How to Use</h2>
            <div className="space-y-4 text-gray-700">
              <div className="flex gap-3">
                <span className="text-2xl">1️⃣</span>
                <div>
                  <h3 className="font-semibold mb-1">Choose Your Search Mode</h3>
                  <p className="text-sm">
                    Use <strong>Keyword Search</strong> for specific terms like "Article 21" or "custodial violence",
                    or <strong>Describe Your Case</strong> for natural language queries.
                  </p>
                </div>
              </div>
              <div className="flex gap-3">
                <span className="text-2xl">2️⃣</span>
                <div>
                  <h3 className="font-semibold mb-1">Apply Filters (Optional)</h3>
                  <p className="text-sm">
                    Narrow down results by category, year range, decision outcome, or specific articles and sections.
                  </p>
                </div>
              </div>
              <div className="flex gap-3">
                <span className="text-2xl">3️⃣</span>
                <div>
                  <h3 className="font-semibold mb-1">Explore Results</h3>
                  <p className="text-sm">
                    Browse through relevant cases with highlighted snippets, view detailed information, and analyze judgments.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default HomePage
