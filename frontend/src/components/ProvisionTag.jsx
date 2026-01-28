import React, { useState, useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { FileText, Scale } from 'lucide-react'

const ProvisionTag = ({ provision, type, onClick, variant = 'default' }) => {
  const navigate = useNavigate()
  const [showMenu, setShowMenu] = useState(false)
  const menuRef = useRef(null)

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) {
        setShowMenu(false)
      }
    }

    if (showMenu) {
      document.addEventListener('mousedown', handleClickOutside)
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [showMenu])

  // Determine color based on type
  const getColorClasses = () => {
    if (type === 'article') {
      return 'bg-blue-100 text-blue-800 hover:bg-blue-200 border-blue-300'
    } else if (type === 'section') {
      return 'bg-green-100 text-green-800 hover:bg-green-200 border-green-300'
    }
    return 'bg-gray-100 text-gray-800 hover:bg-gray-200 border-gray-300'
  }

  // Determine size based on variant
  const getSizeClasses = () => {
    switch (variant) {
      case 'large':
        return 'px-4 py-2 text-base'
      case 'small':
        return 'px-2 py-1 text-xs'
      default:
        return 'px-3 py-1.5 text-sm'
    }
  }

  const handleClick = () => {
    if (onClick) {
      onClick()
    } else if (type === 'article') {
      // For articles, show dropdown menu
      setShowMenu(!showMenu)
    } else {
      // For sections, directly navigate to provision page
      navigate(`/provision/${type}/${encodeURIComponent(provision)}`)
    }
  }

  const handleViewArticle = (e) => {
    e.stopPropagation()
    setShowMenu(false)
    navigate(`/constitution/article/${encodeURIComponent(provision)}`)
  }

  const handleViewCases = (e) => {
    e.stopPropagation()
    setShowMenu(false)
    navigate(`/provision/${type}/${encodeURIComponent(provision)}`)
  }

  return (
    <div className="relative inline-block" ref={menuRef}>
      <button
        onClick={handleClick}
        className={`inline-flex items-center font-medium rounded-full border transition-colors cursor-pointer ${getColorClasses()} ${getSizeClasses()}`}
        data-testid={`provision-tag-${provision.replace(/\s+/g, '-').toLowerCase()}`}
      >
        {provision}
      </button>

      {/* Dropdown Menu (only for articles) */}
      {showMenu && type === 'article' && (
        <div className="absolute z-10 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1">
          <button
            onClick={handleViewArticle}
            className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-gray-100 flex items-center gap-2"
            data-testid="view-article-text"
          >
            <FileText size={16} className="text-blue-600" />
            View Article Text
          </button>
          <button
            onClick={handleViewCases}
            className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-gray-100 flex items-center gap-2"
            data-testid="view-citing-cases"
          >
            <Scale size={16} className="text-blue-600" />
            View Citing Cases
          </button>
        </div>
      )}
    </div>
  )
}

export default ProvisionTag