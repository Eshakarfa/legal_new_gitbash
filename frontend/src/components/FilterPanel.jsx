import React from 'react'
import { X, Filter } from 'lucide-react'

const FilterPanel = ({ filters, onFilterChange, onClearFilters, isOpen, onToggle }) => {
  const categories = [
    'Criminal',
    'Civil',
    'Constitutional',
    'Tax',
    'Labour',
    'Property',
    'Family',
    'Corporate'
  ]

  const outcomes = [
    'appeal_allowed',
    'appeal_dismissed',
    'appeal_partly_allowed',
    'petition_allowed',
    'petition_dismissed',
    'writ_allowed',
    'writ_dismissed'
  ]

  return (
    <>
      {/* Mobile Toggle Button */}
      <button
        onClick={onToggle}
        className="lg:hidden fixed bottom-6 right-6 z-50 p-4 bg-indigo-600 text-white rounded-full shadow-lg hover:bg-indigo-700"
      >
        <Filter size={24} />
      </button>

      {/* Filter Panel */}
      <div
        className={`fixed lg:sticky top-0 left-0 h-full lg:h-auto w-80 bg-white shadow-xl lg:shadow-none border-r border-gray-200 overflow-y-auto z-40 transition-transform duration-300 ${
          isOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="p-6">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <Filter size={20} />
              Filters
            </h2>
            <button
              onClick={onToggle}
              className="lg:hidden text-gray-500 hover:text-gray-700"
            >
              <X size={20} />
            </button>
          </div>

          {/* Category Filter */}
          <div className="mb-6">
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              Category
            </label>
            <div className="space-y-2">
              {categories.map(category => (
                <label key={category} className="flex items-center">
                  <input
                    type="radio"
                    name="category"
                    checked={filters.category === category}
                    onChange={() => onFilterChange('category', category)}
                    className="mr-2 text-indigo-600 focus:ring-indigo-500"
                  />
                  <span className="text-sm text-gray-700">{category}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Year Range */}
          <div className="mb-6">
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              Year Range
            </label>
            <div className="space-y-2">
              <input
                type="number"
                placeholder="From"
                value={filters.year_from || ''}
                onChange={(e) => onFilterChange('year_from', e.target.value)}
                min="1950"
                max="2024"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
              />
              <input
                type="number"
                placeholder="To"
                value={filters.year_to || ''}
                onChange={(e) => onFilterChange('year_to', e.target.value)}
                min="1950"
                max="2024"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          {/* Decision Outcome */}
          <div className="mb-6">
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              Decision Outcome
            </label>
            <select
              value={filters.decision_outcome || ''}
              onChange={(e) => onFilterChange('decision_outcome', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Outcomes</option>
              {outcomes.map(outcome => (
                <option key={outcome} value={outcome}>
                  {outcome.replace(/_/g, ' ').toUpperCase()}
                </option>
              ))}
            </select>
          </div>

          {/* Clear Filters Button */}
          <button
            onClick={onClearFilters}
            className="w-full py-2 px-4 bg-gray-100 text-gray-700 font-semibold rounded-lg hover:bg-gray-200 transition-colors"
          >
            Clear Filters
          </button>
        </div>
      </div>

      {/* Overlay for mobile */}
      {isOpen && (
        <div
          onClick={onToggle}
          className="lg:hidden fixed inset-0 bg-black bg-opacity-50 z-30"
        />
      )}
    </>
  )
}

export default FilterPanel