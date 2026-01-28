import React, { useState } from 'react'
import { FileText, ChevronDown, ChevronUp } from 'lucide-react'

const SummarySection = ({ caseSummary, judgmentSummary }) => {
  const [expandedCase, setExpandedCase] = useState(true)
  const [expandedJudgment, setExpandedJudgment] = useState(true)

  return (
    <div className="bg-white rounded-lg shadow-md p-6 space-y-6">
      <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center">
        <FileText size={24} className="mr-2 text-indigo-600" />
        Summaries
      </h2>

      {/* Case Summary */}
      {caseSummary && (
        <div className="border-b pb-6">
          <button
            onClick={() => setExpandedCase(!expandedCase)}
            className="w-full flex items-center justify-between mb-3 text-left hover:text-indigo-600 transition-colors"
            data-testid="case-summary-toggle"
          >
            <h3 className="text-lg font-semibold text-gray-900">
              Case Summary (Facts & Issues)
            </h3>
            {expandedCase ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
          </button>
          
          {expandedCase && (
            <div className="prose prose-sm max-w-none">
              <div className="text-gray-700 leading-relaxed whitespace-pre-line">
                {caseSummary}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Judgment Summary */}
      {judgmentSummary && (
        <div>
          <button
            onClick={() => setExpandedJudgment(!expandedJudgment)}
            className="w-full flex items-center justify-between mb-3 text-left hover:text-indigo-600 transition-colors"
            data-testid="judgment-summary-toggle"
          >
            <h3 className="text-lg font-semibold text-gray-900">
              Judgment Summary (Holding & Reasoning)
            </h3>
            {expandedJudgment ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
          </button>
          
          {expandedJudgment && (
            <div className="prose prose-sm max-w-none">
              <div className="text-gray-700 leading-relaxed whitespace-pre-line">
                {judgmentSummary}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default SummarySection