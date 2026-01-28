import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Calendar, Scale } from 'lucide-react'
import ProvisionTag from './ProvisionTag'

const RelatedCaseCard = ({ caseData, similarityScore, onViewDetails }) => {
  const navigate = useNavigate()

  const handleClick = () => {
    if (onViewDetails) {
      onViewDetails(caseData.case_id)
    } else {
      navigate(`/case/${caseData.case_id}`)
    }
  }

  // Format similarity score as percentage
  const similarityPercentage = Math.round(similarityScore * 100)

  // Get outcome badge color
  const getOutcomeColor = (outcome) => {
    const outcomeColors = {
      appeal_allowed: 'bg-green-100 text-green-800',
      appeal_dismissed: 'bg-red-100 text-red-800',
      appeal_partly_allowed: 'bg-yellow-100 text-yellow-800',
      petition_allowed: 'bg-green-100 text-green-800',
      petition_dismissed: 'bg-red-100 text-red-800',
    }
    return outcomeColors[outcome] || 'bg-gray-100 text-gray-800'
  }

  // Get category badge color
  const getCategoryColor = (category) => {
    const categoryColors = {
      Criminal: 'bg-purple-100 text-purple-800',
      Civil: 'bg-blue-100 text-blue-800',
      Constitutional: 'bg-indigo-100 text-indigo-800',
      'Public Interest Litigation': 'bg-orange-100 text-orange-800',
    }
    return categoryColors[category] || 'bg-gray-100 text-gray-800'
  }

  return (
    <div
      onClick={handleClick}
      className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-lg transition-shadow cursor-pointer"
      data-testid={`related-case-card-${caseData.case_id}`}
    >
      {/* Similarity Score Badge */}
      <div className="flex items-center justify-between mb-3">
        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800">
          {similarityPercentage}% similar
        </span>
      </div>

      {/* Case Title */}
      <h3 className="text-base font-semibold text-gray-900 mb-2 line-clamp-2 hover:text-indigo-600">
        {caseData.case_title}
      </h3>

      {/* Case Number */}
      <p className="text-xs text-gray-600 mb-2">{caseData.case_number}</p>

      {/* Date and Badges */}
      <div className="flex flex-wrap items-center gap-2 mb-3">
        <div className="flex items-center text-xs text-gray-500">
          <Calendar size={14} className="mr-1" />
          {new Date(caseData.date_of_judgment).toLocaleDateString('en-IN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
          })}
        </div>
        {caseData.category && (
          <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${getCategoryColor(caseData.category)}`}>
            {caseData.category}
          </span>
        )}
        {caseData.decision_outcome && (
          <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${getOutcomeColor(caseData.decision_outcome)}`}>
            {caseData.decision_outcome.replace(/_/g, ' ')}
          </span>
        )}
      </div>

      {/* Snippet */}
      {caseData.snippet && (
        <p className="text-sm text-gray-700 mb-3 line-clamp-2">
          {caseData.snippet}
        </p>
      )}

      {/* Provisions */}
      {(caseData.articles_mentioned?.length > 0 || caseData.sections_mentioned?.length > 0) && (
        <div className="flex flex-wrap gap-1.5">
          {caseData.articles_mentioned?.slice(0, 3).map((article, idx) => (
            <ProvisionTag key={idx} provision={article} type="article" variant="small" />
          ))}
          {caseData.sections_mentioned?.slice(0, 2).map((section, idx) => (
            <ProvisionTag key={idx} provision={section} type="section" variant="small" />
          ))}
          {(caseData.articles_mentioned?.length + caseData.sections_mentioned?.length > 5) && (
            <span className="text-xs text-gray-500">+{caseData.articles_mentioned.length + caseData.sections_mentioned.length - 5} more</span>
          )}
        </div>
      )}
    </div>
  )
}

export default RelatedCaseCard