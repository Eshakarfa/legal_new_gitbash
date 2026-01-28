import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, Loader2, AlertCircle, Filter } from 'lucide-react'
import { getCasesByProvision } from '../services/caseService'
import CaseCard from '../components/CaseCard'
import Pagination from '../components/Pagination'

const ProvisionCasesPage = () => {
  const { type, value } = useParams()
  const navigate = useNavigate()
  
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [currentPage, setCurrentPage] = useState(1)
  const [totalCases, setTotalCases] = useState(0)
  const [pageSize, setPageSize] = useState(20)
  
  // Filters
  const [sortBy, setSortBy] = useState('date_newest')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [outcomeFilter, setOutcomeFilter] = useState('')

  // Decode the provision value from URL
  const decodedValue = decodeURIComponent(value)

  useEffect(() => {
    fetchCases()
  }, [type, value, currentPage, pageSize])

  const fetchCases = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await getCasesByProvision(type, decodedValue, currentPage, pageSize)
      setCases(data.cases || [])
      setTotalCases(data.total || 0)
    } catch (err) {
      console.error('Error fetching cases:', err)
      setError('Failed to load cases for this provision')
    } finally {
      setLoading(false)
    }
  }

  const handlePageChange = (newPage) => {
    setCurrentPage(newPage)
    window.scrollTo(0, 0)
  }

  const handleBack = () => {
    navigate(-1)
  }

  const handleCaseClick = (caseId) => {
    navigate(`/case/${caseId}`)
  }

  // Apply client-side filtering and sorting
  const getFilteredAndSortedCases = () => {
    let filtered = [...cases]

    // Apply category filter
    if (categoryFilter) {
      filtered = filtered.filter(c => c.category === categoryFilter)
    }

    // Apply outcome filter
    if (outcomeFilter) {
      filtered = filtered.filter(c => c.decision_outcome === outcomeFilter)
    }

    // Apply sorting
    if (sortBy === 'date_newest') {
      filtered.sort((a, b) => new Date(b.date_of_judgment) - new Date(a.date_of_judgment))
    } else if (sortBy === 'date_oldest') {
      filtered.sort((a, b) => new Date(a.date_of_judgment) - new Date(b.date_of_judgment))
    }

    return filtered
  }

  const filteredCases = getFilteredAndSortedCases()

  // Get unique categories and outcomes for filters
  const uniqueCategories = [...new Set(cases.map(c => c.category).filter(Boolean))]
  const uniqueOutcomes = [...new Set(cases.map(c => c.decision_outcome).filter(Boolean))]

  const totalPages = Math.ceil(totalCases / pageSize)

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="animate-spin h-12 w-12 text-indigo-600 mx-auto mb-4" />
          <p className="text-gray-600">Loading cases...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md">
          <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Error Loading Cases</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <button
            onClick={handleBack}
            className="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
          >
            Go Back
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        {/* Header Section */}
        <div className="mb-6">
          <button
            onClick={handleBack}
            className="flex items-center text-indigo-600 hover:text-indigo-800 mb-4 transition-colors"
            data-testid="back-button"
          >
            <ArrowLeft size={20} className="mr-2" />
            Back
          </button>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-3xl font-bold text-gray-900 mb-2" data-testid="provision-heading">
                  Cases citing {decodedValue}
                </h1>
                <p className="text-lg text-gray-600">
                  Found {totalCases} case{totalCases !== 1 ? 's' : ''} mentioning this {type}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Filters Section */}
        <div className="bg-white rounded-lg shadow-md p-4 mb-6">
          <div className="flex items-center gap-4 flex-wrap">
            <div className="flex items-center gap-2">
              <Filter size={18} className="text-gray-500" />
              <span className="text-sm font-medium text-gray-700">Filters:</span>
            </div>

            {/* Sort By */}
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              data-testid="sort-select"
            >
              <option value="date_newest">Date: Newest First</option>
              <option value="date_oldest">Date: Oldest First</option>
            </select>

            {/* Category Filter */}
            {uniqueCategories.length > 0 && (
              <select
                value={categoryFilter}
                onChange={(e) => setCategoryFilter(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                data-testid="category-filter"
              >
                <option value="">All Categories</option>
                {uniqueCategories.map((cat) => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            )}

            {/* Outcome Filter */}
            {uniqueOutcomes.length > 0 && (
              <select
                value={outcomeFilter}
                onChange={(e) => setOutcomeFilter(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                data-testid="outcome-filter"
              >
                <option value="">All Outcomes</option>
                {uniqueOutcomes.map((outcome) => (
                  <option key={outcome} value={outcome}>
                    {outcome.replace(/_/g, ' ')}
                  </option>
                ))}
              </select>
            )}

            {/* Clear Filters */}
            {(categoryFilter || outcomeFilter) && (
              <button
                onClick={() => {
                  setCategoryFilter('')
                  setOutcomeFilter('')
                }}
                className="text-sm text-indigo-600 hover:text-indigo-800 font-medium"
              >
                Clear Filters
              </button>
            )}
          </div>
        </div>

        {/* Cases List */}
        {filteredCases.length > 0 ? (
          <div className="space-y-4 mb-8">
            {filteredCases.map((caseItem) => (
              <CaseCard
                key={caseItem.case_id}
                caseData={caseItem}
                onViewDetails={handleCaseClick}
              />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <p className="text-gray-500 text-lg">No cases found matching your filters.</p>
          </div>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <Pagination
            currentPage={currentPage}
            totalPages={totalPages}
            onPageChange={handlePageChange}
          />
        )}
      </div>
    </div>
  )
}

export default ProvisionCasesPage
