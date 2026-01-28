import React from 'react'
import { BookOpen, List, FileText, BarChart3, Search } from 'lucide-react'

/**
 * ConstitutionNav - Navigation sidebar for Constitution browsing
 */
const ConstitutionNav = ({ activeSection, onSectionChange }) => {
  const navItems = [
    {
      id: 'overview',
      label: 'Overview',
      icon: BarChart3,
      description: 'Statistics and summary'
    },
    {
      id: 'parts',
      label: 'Browse by Parts',
      icon: BookOpen,
      description: 'Explore Constitution by Parts'
    },
    {
      id: 'preamble',
      label: 'Preamble',
      icon: FileText,
      description: 'Read the Preamble'
    },
    {
      id: 'schedules',
      label: 'Schedules',
      icon: List,
      description: 'View all Schedules'
    },
    {
      id: 'search',
      label: 'Search',
      icon: Search,
      description: 'Search within Constitution'
    }
  ]

  return (
    <nav className="bg-white rounded-lg shadow-md p-4" data-testid="constitution-nav">
      <h3 className="text-lg font-bold text-gray-900 mb-4 px-2">
        Navigate Constitution
      </h3>
      <ul className="space-y-2">
        {navItems.map((item) => {
          const Icon = item.icon
          const isActive = activeSection === item.id

          return (
            <li key={item.id}>
              <button
                onClick={() => onSectionChange(item.id)}
                className={`
                  w-full text-left px-4 py-3 rounded-lg transition-all duration-200
                  flex items-center gap-3
                  ${isActive 
                    ? 'bg-indigo-100 text-indigo-800 font-semibold border-l-4 border-indigo-600' 
                    : 'text-gray-700 hover:bg-gray-100'}
                `}
                data-testid={`nav-${item.id}`}
              >
                <Icon size={20} className={isActive ? 'text-indigo-600' : 'text-gray-500'} />
                <div className="flex-1">
                  <div className="font-medium">{item.label}</div>
                  {!isActive && (
                    <div className="text-xs text-gray-500">{item.description}</div>
                  )}
                </div>
              </button>
            </li>
          )
        })}
      </ul>
    </nav>
  )
}

export default ConstitutionNav
