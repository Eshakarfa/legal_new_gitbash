import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, ExternalLink, Loader2, AlertCircle, MessageCircle } from 'lucide-react'
import { getCaseById, getRelatedCases } from '../services/caseService'
import CaseMetadataSection from '../components/CaseMetadataSection'
import SummarySection from '../components/SummarySection'
import RelatedCaseCard from '../components/RelatedCaseCard'
import ChatWindow from '../components/ChatWindow'

const CaseDetailPage = () => {
  const { caseId } = useParams()
  const navigate = useNavigate()
  
  const [caseData, setCaseData] = useState(null)
  const [relatedCases, setRelatedCases] = useState([])
  const [loadingCase, setLoadingCase] = useState(true)
  const [loadingRelated, setLoadingRelated] = useState(false)
  const [error, setError] = useState(null)
  const [isChatOpen, setIsChatOpen] = useState(false)

  useEffect(() => {
    fetchCaseDetails()
    fetchRelatedCases()
  }, [caseId])

  const fetchCaseDetails = async () => {
    try {
      setLoadingCase(true)
      setError(null)
      const data = await getCaseById(caseId)
      setCaseData(data)
    } catch (err) {
      console.error('Error fetching case:', err)
      setError(err.response?.status === 404 ? 'Case not found' : 'Failed to load case details')
    } finally {
      setLoadingCase(false)
    }
  }

  const fetchRelatedCases = async () => {
    try {
      setLoadingRelated(true)
      const data = await getRelatedCases(caseId, 10)
      setRelatedCases(data.related_cases || [])
    } catch (err) {
      console.error('Error fetching related cases:', err)
      // Don't set error state for related cases - just log it
    } finally {
      setLoadingRelated(false)
    }
  }

  const handleViewRelatedCase = (relatedCaseId) => {
    // Navigate to the related case detail page
    navigate(`/case/${relatedCaseId}`)
    // Scroll to top
    window.scrollTo(0, 0)
  }

  const handleBack = () => {
    navigate(-1)
  }

  // Get outcome badge color
  const getOutcomeColor = (outcome) => {
    const outcomeColors = {
      appeal_allowed: 'bg-green-100 text-green-800 border-green-300',
      appeal_dismissed: 'bg-red-100 text-red-800 border-red-300',
      appeal_partly_allowed: 'bg-yellow-100 text-yellow-800 border-yellow-300',
      petition_allowed: 'bg-green-100 text-green-800 border-green-300',
      petition_dismissed: 'bg-red-100 text-red-800 border-red-300',
    }
    return outcomeColors[outcome] || 'bg-gray-100 text-gray-800 border-gray-300'
  }

  // Get category badge color
  const getCategoryColor = (category) => {
    const categoryColors = {
      Criminal: 'bg-purple-100 text-purple-800 border-purple-300',
      Civil: 'bg-blue-100 text-blue-800 border-blue-300',
      Constitutional: 'bg-indigo-100 text-indigo-800 border-indigo-300',
      'Public Interest Litigation': 'bg-orange-100 text-orange-800 border-orange-300',
    }
    return categoryColors[category] || 'bg-gray-100 text-gray-800 border-gray-300'
  }

  if (loadingCase) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="animate-spin h-12 w-12 text-indigo-600 mx-auto mb-4" />
          <p className="text-gray-600">Loading case details...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md">
          <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Error Loading Case</h2>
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

  if (!caseData) {
    return null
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
            Back to Search Results
          </button>

          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-start justify-between mb-3">
              <div className="flex-1">
                <h1 className="text-3xl font-bold text-gray-900 mb-3" data-testid="case-title">
                  {caseData.case_title}
                </h1>
              </div>
              
              {/* Ask AI Button */}
              <button
                onClick={() => setIsChatOpen(true)}
                className="ml-4 flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-lg hover:from-purple-700 hover:to-indigo-700 transition shadow-md hover:shadow-lg transform hover:scale-105"
                data-testid="ask-ai-button"
              >
                <MessageCircle className="w-5 h-5" />
                <span className="font-medium hidden md:inline">Ask AI</span>
              </button>
            </div>
            
            <p className="text-lg text-gray-600 mb-4">{caseData.case_number}</p>

            {/* Key Information Bar */}
            <div className="flex flex-wrap items-center gap-3">
              <span className="text-sm text-gray-700 font-medium">
                📅 {new Date(caseData.date_of_judgment).toLocaleDateString('en-IN', {
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric'
                })}
              </span>
              {caseData.category && (
                <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getCategoryColor(caseData.category)}`}>
                  {caseData.category}
                </span>
              )}
              {caseData.decision_outcome && (
                <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getOutcomeColor(caseData.decision_outcome)}`}>
                  {caseData.decision_outcome.replace(/_/g, ' ')}
                </span>
              )}
              <span className="text-sm text-gray-700 font-medium">
                👨‍⚖️ {caseData.bench_size} Judge Bench
              </span>
            </div>
          </div>
        </div>

        {/* Main Content Area */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Summaries */}
          <div className="lg:col-span-2 space-y-6">
            {/* Summaries Section */}
            <SummarySection
              caseSummary={caseData.case_summary}
              judgmentSummary={caseData.judgment_summary}
            />

            {/* Related Cases Section */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">
                Similar Cases You May Find Relevant
              </h2>
              
              {loadingRelated ? (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="animate-spin h-8 w-8 text-indigo-600 mr-3" />
                  <span className="text-gray-600">Finding related cases...</span>
                </div>
              ) : relatedCases.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {relatedCases.slice(0, 6).map((relatedCase) => (
                    <RelatedCaseCard
                      key={relatedCase.case_id}
                      caseData={relatedCase}
                      similarityScore={relatedCase.similarity_score}
                      onViewDetails={handleViewRelatedCase}
                    />
                  ))}
                </div>
              ) : (
                <p className="text-gray-500 text-center py-8">
                  No related cases found.
                </p>
              )}
            </div>

            {/* External Link */}
            {caseData.indian_kanoon_url && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <a
                  href={caseData.indian_kanoon_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center justify-center w-full px-6 py-3 border-2 border-indigo-600 text-indigo-600 font-semibold rounded-lg hover:bg-indigo-50 transition-colors"
                  data-testid="external-link"
                >
                  <ExternalLink size={20} className="mr-2" />
                  View Full Judgment on IndianKanoon
                </a>
              </div>
            )}
          </div>

          {/* Right Column - Metadata */}
          <div className="lg:col-span-1">
            <CaseMetadataSection caseData={caseData} />
          </div>
        </div>
      </div>
      
      {/* Chat Window */}
      <ChatWindow
        caseId={caseId}
        caseTitle={caseData?.case_title || 'Loading...'}
        isOpen={isChatOpen}
        onClose={() => setIsChatOpen(false)}
      />
    </div>
  )
}

export default CaseDetailPage
