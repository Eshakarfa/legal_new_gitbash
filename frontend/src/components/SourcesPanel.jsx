import React, { useState } from 'react'
import { ExternalLink, CheckCircle, AlertTriangle, ChevronDown, ChevronUp, Scale, Globe } from 'lucide-react'

/**
 * Sources Panel Component
 * Displays research sources with verification badges
 */
const SourcesPanel = ({ sources, isCollapsed: initialCollapsed = false }) => {
    const [isCollapsed, setIsCollapsed] = useState(initialCollapsed)

    const { indiankanoon_cases = [], web_sources = [], flagged_sources = [] } = sources || {}

    const totalSources = indiankanoon_cases.length + web_sources.length + flagged_sources.length

    if (totalSources === 0) {
        return null
    }

    return (
        <div className="bg-white rounded-xl shadow-lg overflow-hidden">
            {/* Header */}
            <button
                onClick={() => setIsCollapsed(!isCollapsed)}
                className="w-full bg-gradient-to-r from-gray-700 to-gray-800 p-4 flex items-center justify-between text-white hover:from-gray-800 hover:to-gray-900 transition-colors"
            >
                <div className="flex items-center gap-3">
                    <Scale size={20} />
                    <h3 className="font-bold">Research Sources</h3>
                    <span className="bg-white/20 px-2 py-0.5 rounded text-sm">
                        {totalSources} sources
                    </span>
                </div>
                {isCollapsed ? <ChevronDown size={20} /> : <ChevronUp size={20} />}
            </button>

            {!isCollapsed && (
                <div className="p-4 space-y-6 max-h-[60vh] overflow-y-auto">
                    {/* IndianKanoon Cases */}
                    {indiankanoon_cases.length > 0 && (
                        <div>
                            <h4 className="font-semibold text-gray-800 mb-3 flex items-center gap-2">
                                <Scale className="text-indigo-600" size={18} />
                                IndianKanoon Cases ({indiankanoon_cases.length})
                            </h4>
                            <div className="space-y-2">
                                {indiankanoon_cases.map((source, index) => (
                                    <SourceItem
                                        key={index}
                                        source={source}
                                        type="case"
                                        verified={true}
                                    />
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Verified Web Sources */}
                    {web_sources.length > 0 && (
                        <div>
                            <h4 className="font-semibold text-gray-800 mb-3 flex items-center gap-2">
                                <Globe className="text-green-600" size={18} />
                                Verified Web Sources ({web_sources.length})
                            </h4>
                            <div className="space-y-2">
                                {web_sources.map((source, index) => (
                                    <SourceItem
                                        key={index}
                                        source={source}
                                        type="web"
                                        verified={source.verified !== false}
                                    />
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Flagged Sources */}
                    {flagged_sources.length > 0 && (
                        <div>
                            <h4 className="font-semibold text-gray-800 mb-3 flex items-center gap-2">
                                <AlertTriangle className="text-amber-500" size={18} />
                                Other Sources ({flagged_sources.length})
                            </h4>
                            <p className="text-xs text-amber-600 mb-2">
                                ⚠️ These sources may require additional verification
                            </p>
                            <div className="space-y-2">
                                {flagged_sources.map((source, index) => (
                                    <SourceItem
                                        key={index}
                                        source={source}
                                        type="flagged"
                                        verified={false}
                                    />
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    )
}

/**
 * Individual Source Item Component
 */
const SourceItem = ({ source, type, verified }) => {
    const getUrl = () => {
        return source.url || source.uri || ''
    }

    const getTitle = () => {
        return source.title || source.name || 'Untitled Source'
    }

    const getSnippet = () => {
        return source.snippet || source.headline || ''
    }

    const url = getUrl()

    return (
        <div className={`
      p-3 rounded-lg border transition-all hover:shadow-md
      ${type === 'case' ? 'bg-indigo-50 border-indigo-200 hover:border-indigo-400' :
                type === 'web' ? 'bg-green-50 border-green-200 hover:border-green-400' :
                    'bg-amber-50 border-amber-200 hover:border-amber-400'}
    `}>
            <div className="flex items-start justify-between gap-2">
                <div className="flex-1 min-w-0">
                    <h5 className="font-medium text-gray-900 truncate">
                        {getTitle()}
                    </h5>
                    {getSnippet() && (
                        <p className="text-xs text-gray-600 mt-1 line-clamp-2">
                            {getSnippet()}
                        </p>
                    )}
                    {source.docsource && (
                        <p className="text-xs text-gray-500 mt-1">
                            Court: {source.docsource}
                        </p>
                    )}
                </div>

                <div className="flex items-center gap-2 flex-shrink-0">
                    {verified ? (
                        <span className="flex items-center gap-1 text-xs text-green-600 bg-green-100 px-2 py-0.5 rounded-full">
                            <CheckCircle size={12} />
                            Verified
                        </span>
                    ) : (
                        <span className="flex items-center gap-1 text-xs text-amber-600 bg-amber-100 px-2 py-0.5 rounded-full">
                            <AlertTriangle size={12} />
                            Unverified
                        </span>
                    )}

                    {url && (
                        <a
                            href={url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className={`
                p-1.5 rounded-full transition-colors
                ${type === 'case' ? 'text-indigo-600 hover:bg-indigo-100' :
                                    type === 'web' ? 'text-green-600 hover:bg-green-100' :
                                        'text-amber-600 hover:bg-amber-100'}
              `}
                            title="Open source"
                        >
                            <ExternalLink size={16} />
                        </a>
                    )}
                </div>
            </div>
        </div>
    )
}

export default SourcesPanel
