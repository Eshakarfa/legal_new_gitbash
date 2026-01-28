import React, { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Loader2, AlertCircle, BookOpen, TrendingUp, Scale, ChevronDown, ChevronUp } from 'lucide-react'
import {
  getAllParts,
  getArticlesByPart,
  getPreamble,
  getSchedules,
  searchConstitution,
  getConstitutionStats
} from '../services/constitutionService'
import PartCard from '../components/PartCard'
import ArticleListItem from '../components/ArticleListItem'
import ArticleViewer from '../components/ArticleViewer'
import ConstitutionSearchBar from '../components/ConstitutionSearchBar'
import ConstitutionNav from '../components/ConstitutionNav'

const ConstitutionPage = () => {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  
  // State
  const [viewMode, setViewMode] = useState(searchParams.get('view') || 'overview')
  const [selectedPart, setSelectedPart] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  
  // Data state
  const [parts, setParts] = useState([])
  const [articles, setArticles] = useState([])
  const [selectedPartTitle, setSelectedPartTitle] = useState('')
  const [preamble, setPreamble] = useState(null)
  const [schedules, setSchedules] = useState([])
  const [expandedSchedule, setExpandedSchedule] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [partFilter, setPartFilter] = useState(null)
  const [stats, setStats] = useState(null)

  // Load initial data
  useEffect(() => {
    loadParts()
    if (viewMode === 'overview') {
      loadStats()
    }
  }, [])

  // Handle view mode changes
  useEffect(() => {
    handleViewModeChange(viewMode)
  }, [viewMode])

  const loadParts = async () => {
    try {
      const data = await getAllParts()
      setParts(data.parts || [])
    } catch (err) {
      console.error('Error loading parts:', err)
    }
  }

  const loadStats = async () => {
    try {
      setLoading(true)
      const data = await getConstitutionStats()
      setStats(data)
    } catch (err) {
      console.error('Error loading stats:', err)
      setError('Failed to load statistics')
    } finally {
      setLoading(false)
    }
  }

  const handleViewModeChange = async (mode) => {
    setError(null)
    setSearchParams({ view: mode })
    
    if (mode === 'preamble' && !preamble) {
      await loadPreamble()
    } else if (mode === 'schedules' && schedules.length === 0) {
      await loadSchedules()
    } else if (mode === 'overview' && !stats) {
      await loadStats()
    }
  }

  const loadPreamble = async () => {
    try {
      setLoading(true)
      const data = await getPreamble()
      setPreamble(data)
    } catch (err) {
      console.error('Error loading preamble:', err)
      setError('Failed to load Preamble')
    } finally {
      setLoading(false)
    }
  }

  const loadSchedules = async () => {
    try {
      setLoading(true)
      const data = await getSchedules()
      setSchedules(data.schedules || [])
    } catch (err) {
      console.error('Error loading schedules:', err)
      setError('Failed to load Schedules')
    } finally {
      setLoading(false)
    }
  }

  const handlePartClick = async (partNumber) => {
    try {
      setLoading(true)
      setError(null)
      setSelectedPart(partNumber)
      
      const data = await getArticlesByPart(partNumber)
      setArticles(data.articles || [])
      setSelectedPartTitle(data.part_title || '')
    } catch (err) {
      console.error('Error loading articles:', err)
      setError('Failed to load articles for this Part')
    } finally {
      setLoading(false)
    }
  }

  const handleArticleClick = (articleNumber) => {
    navigate(`/constitution/article/${encodeURIComponent(articleNumber)}`)
  }

  const handleBackToParts = () => {
    setSelectedPart(null)
    setArticles([])
  }

  const handleSearch = async (query) => {
    if (!query) {
      setSearchResults([])
      setSearchQuery('')
      return
    }

    try {
      setLoading(true)
      setError(null)
      setSearchQuery(query)
      
      const data = await searchConstitution(query, partFilter)
      setSearchResults(data.results || [])
    } catch (err) {
      console.error('Error searching:', err)
      setError('Search failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleSearchResultClick = (articleNumber) => {
    navigate(`/constitution/article/${encodeURIComponent(articleNumber)}`)
  }

  const toggleSchedule = (scheduleId) => {
    setExpandedSchedule(expandedSchedule === scheduleId ? null : scheduleId)
  }

  // Render content based on view mode
  const renderContent = () => {
    if (loading && !stats && !preamble && schedules.length === 0) {
      return (
        <div className="flex items-center justify-center py-20">
          <div className="text-center">
            <Loader2 className="animate-spin h-12 w-12 text-indigo-600 mx-auto mb-4" />
            <p className="text-gray-600">Loading...</p>
          </div>
        </div>
      )
    }

    if (error) {
      return (
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
          <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-3" />
          <p className="text-red-800">{error}</p>
        </div>
      )
    }

    switch (viewMode) {
      case 'overview':
        return renderOverview()
      case 'parts':
        return renderParts()
      case 'preamble':
        return renderPreamble()
      case 'schedules':
        return renderSchedules()
      case 'search':
        return renderSearch()
      default:
        return renderOverview()
    }
  }

  const renderOverview = () => (
    <div className="space-y-6" data-testid="overview-section">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-600 to-indigo-800 rounded-lg p-8 text-white">
        <div className="flex items-center gap-4 mb-4">
          <BookOpen size={48} />
          <div>
            <h1 className="text-4xl font-bold">Constitution of India</h1>
            <p className="text-indigo-100 mt-2">
              Explore the supreme law of India - adopted on 26th November, 1949
            </p>
          </div>
        </div>
      </div>

      {/* Statistics */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-indigo-600">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm mb-1">Total Articles</p>
                <p className="text-3xl font-bold text-gray-900">{stats.total_articles}</p>
              </div>
              <Scale className="text-indigo-600" size={40} />
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-600">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm mb-1">Total Parts</p>
                <p className="text-3xl font-bold text-gray-900">{stats.total_parts}</p>
              </div>
              <BookOpen className="text-green-600" size={40} />
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-amber-600">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm mb-1">Total Schedules</p>
                <p className="text-3xl font-bold text-gray-900">{stats.total_schedules}</p>
              </div>
              <TrendingUp className="text-amber-600" size={40} />
            </div>
          </div>
        </div>
      )}

      {/* Most Cited Articles */}
      {stats && stats.most_cited_articles && stats.most_cited_articles.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Most Cited Articles</h2>
          <div className="space-y-3">
            {stats.most_cited_articles.slice(0, 10).map((item, index) => (
              <div 
                key={item.article}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
                onClick={() => handleArticleClick(item.article)}
              >
                <div className="flex items-center gap-3">
                  <span className="text-2xl font-bold text-gray-400">#{index + 1}</span>
                  <span className="font-semibold text-gray-900">{item.article}</span>
                </div>
                <span className="px-3 py-1 bg-indigo-100 text-indigo-800 rounded-full text-sm font-medium">
                  {item.cases_count} cases
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Quick Links */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Quick Access</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            onClick={() => setViewMode('parts')}
            className="p-4 bg-blue-50 border-2 border-blue-200 rounded-lg hover:bg-blue-100 transition-colors text-left"
          >
            <h3 className="font-semibold text-blue-900 mb-1">Part III - Fundamental Rights</h3>
            <p className="text-sm text-blue-700">Articles 12-35</p>
          </button>
          
          <button
            onClick={() => setViewMode('parts')}
            className="p-4 bg-green-50 border-2 border-green-200 rounded-lg hover:bg-green-100 transition-colors text-left"
          >
            <h3 className="font-semibold text-green-900 mb-1">Part IV - Directive Principles</h3>
            <p className="text-sm text-green-700">Articles 36-51</p>
          </button>
        </div>
      </div>
    </div>
  )

  const renderParts = () => {
    if (selectedPart) {
      return (
        <div className="space-y-6" data-testid="articles-list-section">
          <div className="flex items-center justify-between">
            <div>
              <button
                onClick={handleBackToParts}
                className="text-indigo-600 hover:text-indigo-800 mb-2 font-medium"
              >
                ← Back to Parts
              </button>
              <h2 className="text-3xl font-bold text-gray-900">{selectedPart}</h2>
              <p className="text-lg text-gray-600">{selectedPartTitle}</p>
            </div>
          </div>
          
          <div className="space-y-3">
            {articles.map((article) => (
              <ArticleListItem
                key={article.article_id}
                articleData={article}
                onClick={() => handleArticleClick(article.article_number)}
              />
            ))}
          </div>
        </div>
      )
    }

    return (
      <div className="space-y-6" data-testid="parts-grid-section">
        <h2 className="text-3xl font-bold text-gray-900">Browse by Parts</h2>
        <p className="text-gray-600">
          The Constitution is divided into {parts.length} Parts covering different aspects of governance
        </p>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {parts.map((part) => (
            <PartCard
              key={part.part_number}
              partData={part}
              onClick={() => handlePartClick(part.part_number)}
            />
          ))}
        </div>
      </div>
    )
  }

  const renderPreamble = () => {
    if (!preamble) return null

    return (
      <div className="space-y-6" data-testid="preamble-section">
        <h2 className="text-3xl font-bold text-gray-900">The Preamble</h2>
        <div className="bg-gradient-to-br from-amber-50 to-orange-50 border-2 border-amber-300 rounded-lg p-8">
          <div className="prose max-w-none">
            <p className="text-xl leading-relaxed text-gray-800 font-serif italic">
              {preamble.article_text}
            </p>
          </div>
        </div>
        <p className="text-sm text-gray-600 italic">
          The Preamble declares India to be a sovereign, socialist, secular, democratic republic and sets out the objectives of the Constitution.
        </p>
      </div>
    )
  }

  const renderSchedules = () => (
    <div className="space-y-6" data-testid="schedules-section">
      <h2 className="text-3xl font-bold text-gray-900">Schedules</h2>
      <p className="text-gray-600">
        The Constitution contains {schedules.length} Schedules providing detailed provisions
      </p>
      
      <div className="space-y-4">
        {schedules.map((schedule) => (
          <div key={schedule.article_id} className="bg-white rounded-lg shadow-md border border-gray-200">
            <button
              onClick={() => toggleSchedule(schedule.article_id)}
              className="w-full p-4 flex items-center justify-between text-left hover:bg-gray-50 transition-colors"
            >
              <div>
                <h3 className="font-bold text-lg text-gray-900">{schedule.article_number}</h3>
                <p className="text-sm text-gray-600">{schedule.article_title}</p>
              </div>
              {expandedSchedule === schedule.article_id ? (
                <ChevronUp className="text-gray-500" />
              ) : (
                <ChevronDown className="text-gray-500" />
              )}
            </button>
            
            {expandedSchedule === schedule.article_id && (
              <div className="p-4 border-t border-gray-200 bg-gray-50">
                <div className="prose max-w-none text-sm text-gray-700 whitespace-pre-wrap">
                  {schedule.article_text}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )

  const renderSearch = () => (
    <div className="space-y-6" data-testid="search-section">
      <h2 className="text-3xl font-bold text-gray-900">Search Constitution</h2>
      
      <ConstitutionSearchBar
        onSearch={handleSearch}
        partFilter={partFilter}
        onPartFilterChange={setPartFilter}
        availableParts={parts.map(p => p.part_number)}
      />
      
      {searchQuery && (
        <div>
          <p className="text-gray-600 mb-4">
            Found <strong>{searchResults.length}</strong> result{searchResults.length !== 1 ? 's' : ''} for "<strong>{searchQuery}</strong>"
          </p>
          
          {searchResults.length > 0 ? (
            <div className="space-y-3">
              {searchResults.map((result, index) => (
                <div
                  key={index}
                  onClick={() => handleSearchResultClick(result.article_number)}
                  className="bg-white rounded-lg shadow-md p-4 cursor-pointer hover:shadow-lg transition-shadow border border-gray-200"
                >
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="font-bold text-lg text-gray-900">{result.article_number}</h3>
                    {result.part_number && (
                      <span className="text-xs px-2 py-1 bg-indigo-100 text-indigo-800 rounded">
                        {result.part_number}
                      </span>
                    )}
                  </div>
                  <h4 className="font-semibold text-gray-800 mb-2">{result.article_title}</h4>
                  <p className="text-sm text-gray-600">{result.snippet}</p>
                </div>
              ))}
            </div>
          ) : (
            <div className="bg-gray-50 rounded-lg p-8 text-center">
              <p className="text-gray-600">No results found. Try different keywords.</p>
            </div>
          )}
        </div>
      )}
    </div>
  )

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Sidebar Navigation */}
          <div className="lg:col-span-1">
            <ConstitutionNav
              activeSection={viewMode}
              onSectionChange={setViewMode}
            />
          </div>

          {/* Main Content */}
          <div className="lg:col-span-3">
            {renderContent()}
          </div>
        </div>
      </div>
    </div>
  )
}

export default ConstitutionPage
