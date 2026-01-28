import React, { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { ArrowLeft, Loader } from 'lucide-react'
import CaseCard from '../components/CaseCard'
import Pagination from '../components/Pagination'
import { keywordSearch, semanticSearch, hybridSearch } from '../services/searchService'

const SearchResultsPage = () => {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [totalResults, setTotalResults] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const [pageSize] = useState(20)

  const searchType = searchParams.get('type') || 'keyword'
  const query = searchParams.get('query') || ''
  const filtersParam = searchParams.get('filters')
  const filters = filtersParam ? JSON.parse(filtersParam) : {}

  useEffect(() => {
    if (query) {
      performSearch()
    }
  }, [query, searchType, currentPage, JSON.stringify(filters)])

  const performSearch = async () => {
    setLoading(true)
    setError(null)

    try {
      let response

      switch (searchType) {
        case 'keyword':
          response = await keywordSearch(query, filters, currentPage, pageSize)
          break
        case 'semantic':
          response = await semanticSearch(query, filters, pageSize)
          break
        case 'hybrid':
          response = await hybridSearch(query, filters, pageSize)
          break
        default:
          response = await keywordSearch(query, filters, currentPage, pageSize)
      }

      setResults(response.results)
      setTotalResults(response.total)
    } catch (err) {
      console.error('Search error:', err)
      setError(err.response?.data?.detail || 'An error occurred while searching')
    } finally {
      setLoading(false)
    }
  }

  const handlePageChange = (page) => {
    setCurrentPage(page)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const handleViewDetails = (caseId) => {
    // Navigate to case detail page
    navigate(`/case/${caseId}`)
  }

  const handleBackToHome = () => {
    navigate('/')
  }

  const totalPages = Math.ceil(totalResults / pageSize)

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 sticky top-0 z-10 shadow-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <button
              onClick={handleBackToHome}
              className="flex items-center gap-2 text-indigo-600 hover:text-indigo-700 font-medium"
              data-testid="back-to-home"
            >
              <ArrowLeft size={20} />
              Back to Home
            </button>
            <div className="text-sm text-gray-600">
              <span className="font-semibold">{searchType.toUpperCase()}</span> Search
            </div>
          </div>
          <div className="mt-3">
            <h1 className="text-xl font-bold text-gray-900 truncate">
              {query}
            </h1>
            {!loading && (
              <p className="text-sm text-gray-600 mt-1">
                Found {totalResults} result{totalResults !== 1 ? 's' : ''}
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        {loading ? (
          <div className="flex flex-col items-center justify-center py-20" data-testid="loading-state">
            <Loader className="animate-spin text-indigo-600 mb-4" size={48} />
            <p className="text-gray-600 text-lg">Searching through legal cases...</p>
            <p className="text-gray-500 text-sm mt-2">
              {searchType === 'semantic' && 'Using AI-powered Legal-BERT embeddings'}
              {searchType === 'keyword' && 'Using BM25 ranking algorithm'}
              {searchType === 'hybrid' && 'Combining keyword and semantic search'}
            </p>
          </div>
        ) : error ? (
          <div className="text-center py-20" data-testid="error-state">
            <div className="text-red-500 text-6xl mb-4">⚠️</div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Search Error</h2>
            <p className="text-gray-600 mb-6">{error}</p>
            <button
              onClick={handleBackToHome}
              className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
            >
              Back to Home
            </button>
          </div>
        ) : results.length === 0 ? (
          <div className="text-center py-20" data-testid="empty-state">
            <div className="text-gray-400 text-6xl mb-4">🔍</div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">No Results Found</h2>
            <p className="text-gray-600 mb-6">
              Try adjusting your search query or filters
            </p>
            <button
              onClick={handleBackToHome}
              className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
            >
              Try New Search
            </button>
          </div>
        ) : (
          <>
            {/* Results Grid */}
            <div className="grid grid-cols-1 gap-6 mb-8" data-testid="results-container">
              {results.map((caseData, idx) => (
                <CaseCard
                  key={caseData.case_id || idx}
                  caseData={caseData}
                  onViewDetails={handleViewDetails}
                />
              ))}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="mt-8">
                <Pagination
                  currentPage={currentPage}
                  totalPages={totalPages}
                  onPageChange={handlePageChange}
                />
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}

export default SearchResultsPage
