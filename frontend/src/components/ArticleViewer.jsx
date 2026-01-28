import React from 'react'
import { ChevronLeft, ChevronRight, Scale, FileText, ExternalLink } from 'lucide-react'

/**
 * ArticleViewer - Display full text of an Article with navigation and actions
 */
const ArticleViewer = ({ 
  articleData, 
  onNavigatePrev, 
  onNavigateNext, 
  onViewCases 
}) => {
  const {
    article_number,
    article_title,
    article_text,
    part_number,
    part_title,
    cases_count,
    prev_article,
    next_article
  } = articleData

  return (
    <div className="bg-white rounded-lg shadow-md" data-testid="article-viewer">
      {/* Header Section */}
      <div className="border-b border-gray-200 p-6">
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-2">
              <FileText className="text-indigo-600" size={28} />
              <h1 className="text-3xl font-bold text-gray-900" data-testid="article-number">
                {article_number}
              </h1>
            </div>
            <h2 className="text-xl font-semibold text-gray-800 mb-3" data-testid="article-title">
              {article_title}
            </h2>
          </div>
        </div>

        {/* Part Badge */}
        {part_number && (
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-50 border border-indigo-200 rounded-lg">
            <Scale className="text-indigo-600" size={18} />
            <span className="text-sm font-medium text-indigo-900" data-testid="part-badge">
              {part_number} - {part_title}
            </span>
          </div>
        )}
      </div>

      {/* Content Section */}
      <div className="p-6">
        <div 
          className="prose max-w-none text-gray-800 leading-relaxed whitespace-pre-wrap"
          data-testid="article-text"
        >
          {article_text}
        </div>
      </div>

      {/* Actions Section */}
      <div className="border-t border-gray-200 p-6 bg-gray-50">
        <div className="flex flex-col gap-4">
          {/* View Cases Button */}
          {cases_count > 0 && (
            <button
              onClick={onViewCases}
              className="
                w-full sm:w-auto px-6 py-3 bg-indigo-600 text-white rounded-lg
                font-medium hover:bg-indigo-700 transition-colors
                flex items-center justify-center gap-2
              "
              data-testid="view-cases-button"
            >
              <Scale size={20} />
              View {cases_count} Case{cases_count !== 1 ? 's' : ''} Citing This Article
            </button>
          )}

          {cases_count === 0 && (
            <div className="text-sm text-gray-500 italic">
              No cases found citing this article in the database.
            </div>
          )}

          {/* Navigation Buttons */}
          <div className="flex items-center justify-between gap-4 pt-4 border-t border-gray-300">
            <button
              onClick={onNavigatePrev}
              disabled={!prev_article}
              className={`
                flex items-center gap-2 px-4 py-2 rounded-lg font-medium
                transition-colors
                ${prev_article 
                  ? 'text-indigo-600 hover:bg-indigo-50 border border-indigo-300' 
                  : 'text-gray-400 cursor-not-allowed border border-gray-300'}
              `}
              data-testid="prev-article-button"
            >
              <ChevronLeft size={20} />
              Previous Article
            </button>

            <button
              onClick={onNavigateNext}
              disabled={!next_article}
              className={`
                flex items-center gap-2 px-4 py-2 rounded-lg font-medium
                transition-colors
                ${next_article 
                  ? 'text-indigo-600 hover:bg-indigo-50 border border-indigo-300' 
                  : 'text-gray-400 cursor-not-allowed border border-gray-300'}
              `}
              data-testid="next-article-button"
            >
              Next Article
              <ChevronRight size={20} />
            </button>
          </div>
        </div>
      </div>

      {/* Footer Section */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <div className="flex items-center justify-center gap-2 text-sm text-gray-600">
          <ExternalLink size={16} />
          <a
            href="https://www.constitutionofindia.net/"
            target="_blank"
            rel="noopener noreferrer"
            className="text-indigo-600 hover:text-indigo-800 hover:underline"
          >
            Read the complete Constitution of India
          </a>
        </div>
      </div>
    </div>
  )
}

export default ArticleViewer
