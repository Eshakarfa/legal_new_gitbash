import React from 'react'
import { BookOpen, ChevronRight } from 'lucide-react'

/**
 * PartCard - Display a Part of the Constitution as a clickable card
 */
const PartCard = ({ partData, onClick }) => {
  const { part_number, part_title, articles_count, article_range } = partData

  // Color coding for important Parts
  const getPartColor = (partNum) => {
    if (partNum === 'Part III') return 'border-blue-400 bg-blue-50 hover:bg-blue-100'
    if (partNum === 'Part IV') return 'border-green-400 bg-green-50 hover:bg-green-100'
    if (partNum === 'Part IVA') return 'border-amber-400 bg-amber-50 hover:bg-amber-100'
    return 'border-gray-300 bg-white hover:bg-gray-50'
  }

  const getIconColor = (partNum) => {
    if (partNum === 'Part III') return 'text-blue-600'
    if (partNum === 'Part IV') return 'text-green-600'
    if (partNum === 'Part IVA') return 'text-amber-600'
    return 'text-gray-600'
  }

  return (
    <div
      onClick={onClick}
      className={`
        border-2 rounded-lg p-6 cursor-pointer transition-all duration-200
        shadow-sm hover:shadow-md
        ${getPartColor(part_number)}
      `}
      data-testid={`part-card-${part_number}`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <BookOpen className={`${getIconColor(part_number)}`} size={24} />
            <h3 className="text-xl font-bold text-gray-900" data-testid="part-number">
              {part_number}
            </h3>
          </div>
          
          <h4 className="text-lg font-semibold text-gray-800 mb-3" data-testid="part-title">
            {part_title}
          </h4>
          
          <div className="flex flex-col gap-1 text-sm text-gray-600">
            <span data-testid="articles-count">
              <strong>{articles_count}</strong> {articles_count === 1 ? 'Article' : 'Articles'}
            </span>
            <span className="text-gray-500" data-testid="article-range">
              {article_range}
            </span>
          </div>
        </div>
        
        <ChevronRight className="text-gray-400 flex-shrink-0" size={24} />
      </div>
    </div>
  )
}

export default PartCard
