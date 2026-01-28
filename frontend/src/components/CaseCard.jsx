import React from 'react'
import { Calendar, Tag, Scale, FileText } from 'lucide-react'

const CaseCard = ({ caseData, onViewDetails }) => {
  const getCategoryColor = (category) => {
    const colors = {
      'Criminal': 'bg-red-100 text-red-800 border-red-200',
      'Civil': 'bg-blue-100 text-blue-800 border-blue-200',
      'Constitutional': 'bg-purple-100 text-purple-800 border-purple-200',
      'Tax': 'bg-green-100 text-green-800 border-green-200',
      'Labour': 'bg-yellow-100 text-yellow-800 border-yellow-200',
      'Property': 'bg-orange-100 text-orange-800 border-orange-200',
      'Family': 'bg-pink-100 text-pink-800 border-pink-200',
      'Corporate': 'bg-indigo-100 text-indigo-800 border-indigo-200'
    }
    return colors[category] || 'bg-gray-100 text-gray-800 border-gray-200'
  }

  const getOutcomeColor = (outcome) => {
    if (outcome.includes('allowed')) return 'bg-green-100 text-green-800 border-green-200'
    if (outcome.includes('dismissed')) return 'bg-red-100 text-red-800 border-red-200'
    return 'bg-gray-100 text-gray-800 border-gray-200'
  }

  const formatOutcome = (outcome) => {
    return outcome.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
  }

  return (
    <div 
      data-testid="case-card"
      className="bg-white rounded-lg shadow-md hover:shadow-xl transition-shadow duration-300 p-6 border border-gray-200"
    >
      {/* Case Title */}
      <h3 
        data-testid="case-title"
        className="text-xl font-bold text-gray-900 mb-2 hover:text-indigo-600 cursor-pointer"
        onClick={() => onViewDetails(caseData.case_id)}
      >
        {caseData.case_title}
      </h3>

      {/* Case Number and Date */}
      <div className="flex items-center gap-4 mb-3 text-sm text-gray-600">
        <div className="flex items-center gap-1">
          <FileText size={16} />
          <span data-testid="case-number">{caseData.case_number}</span>
        </div>
        <div className="flex items-center gap-1">
          <Calendar size={16} />
          <span data-testid="case-date">{caseData.date_of_judgment}</span>
        </div>
      </div>

      {/* Category and Outcome Badges */}
      <div className="flex flex-wrap gap-2 mb-4">
        <span 
          data-testid="case-category"
          className={`px-3 py-1 rounded-full text-xs font-semibold border ${getCategoryColor(caseData.category)}`}
        >
          {caseData.category}
        </span>
        <span 
          data-testid="case-outcome"
          className={`px-3 py-1 rounded-full text-xs font-semibold border ${getOutcomeColor(caseData.decision_outcome)}`}
        >
          {formatOutcome(caseData.decision_outcome)}
        </span>
        {caseData.score !== undefined && (
          <span className="px-3 py-1 rounded-full text-xs font-semibold bg-gray-100 text-gray-800 border border-gray-200">
            Score: {caseData.score.toFixed(2)}
          </span>
        )}
      </div>

      {/* Snippet */}
      <div 
        data-testid="case-snippet"
        className="text-gray-700 mb-4 leading-relaxed"
        dangerouslySetInnerHTML={{ __html: caseData.snippet }}
      />

      {/* Articles and Sections */}
      {(caseData.articles_mentioned?.length > 0 || caseData.sections_mentioned?.length > 0) && (
        <div className="mb-4 space-y-2">
          {caseData.articles_mentioned?.length > 0 && (
            <div className="flex items-start gap-2">
              <Scale size={16} className="text-indigo-600 mt-1 flex-shrink-0" />
              <div className="flex flex-wrap gap-1">
                {caseData.articles_mentioned.slice(0, 5).map((article, idx) => (
                  <span
                    key={idx}
                    data-testid="article-tag"
                    className="px-2 py-1 bg-indigo-50 text-indigo-700 rounded text-xs font-medium border border-indigo-200"
                  >
                    {article}
                  </span>
                ))}
                {caseData.articles_mentioned.length > 5 && (
                  <span className="px-2 py-1 bg-gray-50 text-gray-600 rounded text-xs">+{caseData.articles_mentioned.length - 5} more</span>
                )}
              </div>
            </div>
          )}
          {caseData.sections_mentioned?.length > 0 && (
            <div className="flex items-start gap-2">
              <Tag size={16} className="text-purple-600 mt-1 flex-shrink-0" />
              <div className="flex flex-wrap gap-1">
                {caseData.sections_mentioned.slice(0, 3).map((section, idx) => (
                  <span
                    key={idx}
                    data-testid="section-tag"
                    className="px-2 py-1 bg-purple-50 text-purple-700 rounded text-xs font-medium border border-purple-200"
                  >
                    {section}
                  </span>
                ))}
                {caseData.sections_mentioned.length > 3 && (
                  <span className="px-2 py-1 bg-gray-50 text-gray-600 rounded text-xs">+{caseData.sections_mentioned.length - 3} more</span>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* View Details Button */}
      <button
        data-testid="view-details-button"
        onClick={() => onViewDetails(caseData.case_id)}
        className="w-full py-2 px-4 bg-indigo-50 text-indigo-600 font-semibold rounded-lg hover:bg-indigo-100 transition-colors border border-indigo-200"
      >
        View Details
      </button>
    </div>
  )
}

export default CaseCard