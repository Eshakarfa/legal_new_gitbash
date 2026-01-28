import React from 'react'
import { FileText, ChevronRight } from 'lucide-react'

/**
 * ArticleListItem - Display an Article in list view (compact)
 */
const ArticleListItem = ({ articleData, onClick }) => {
  const { article_number, article_title, article_snippet, part_number } = articleData

  return (
    <div
      onClick={onClick}
      className="
        bg-white border border-gray-200 rounded-lg p-4 cursor-pointer
        transition-all duration-200 hover:shadow-md hover:border-indigo-300
      "
      data-testid={`article-item-${article_number}`}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <FileText className="text-indigo-600 flex-shrink-0" size={20} />
            <div className="flex-1">
              <h4 className="text-lg font-bold text-gray-900" data-testid="article-number">
                {article_number}
              </h4>
              {part_number && (
                <span className="text-xs text-gray-500" data-testid="part-badge">
                  {part_number}
                </span>
              )}
            </div>
          </div>
          
          <h5 className="text-md font-semibold text-gray-800 mb-2" data-testid="article-title">
            {article_title}
          </h5>
          
          <p className="text-sm text-gray-600 line-clamp-2" data-testid="article-snippet">
            {article_snippet}
          </p>
        </div>
        
        <ChevronRight className="text-gray-400 flex-shrink-0 mt-2" size={20} />
      </div>
    </div>
  )
}

export default ArticleListItem
