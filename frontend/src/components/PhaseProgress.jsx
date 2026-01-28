import React from 'react'
import { CheckCircle, Loader2, Circle } from 'lucide-react'

/**
 * Phase Progress Component
 * Shows 4-phase research progress indicators
 */
const PhaseProgress = ({ currentPhase, completedPhases = [] }) => {
    const phases = [
        {
            id: 'understanding',
            label: 'Understanding',
            description: 'Processing documents & query',
            icon: '📖'
        },
        {
            id: 'planning',
            label: 'Planning',
            description: 'Creating research strategy',
            icon: '📋'
        },
        {
            id: 'execution',
            label: 'Executing',
            description: 'Searching IndianKanoon & Web',
            icon: '⚡'
        },
        {
            id: 'synthesis',
            label: 'Synthesizing',
            description: 'Generating comprehensive report',
            icon: '📝'
        }
    ]

    const getPhaseStatus = (phaseId) => {
        if (completedPhases.includes(phaseId)) return 'completed'
        if (currentPhase === phaseId) return 'active'
        return 'pending'
    }

    const getPhaseIndex = (phaseId) => {
        return phases.findIndex(p => p.id === phaseId)
    }

    const currentIndex = currentPhase ? getPhaseIndex(currentPhase) : -1

    return (
        <div className="bg-white rounded-xl shadow-lg p-8">
            <h2 className="text-2xl font-bold text-center text-gray-800 mb-2">
                🔬 Research in Progress
            </h2>
            <p className="text-center text-gray-500 mb-8">
                Please wait while we conduct comprehensive legal research...
            </p>

            <div className="space-y-4">
                {phases.map((phase, index) => {
                    const status = getPhaseStatus(phase.id)

                    return (
                        <div
                            key={phase.id}
                            className={`
                flex items-center p-4 rounded-lg border-2 transition-all duration-300
                ${status === 'active'
                                    ? 'border-indigo-500 bg-indigo-50 shadow-md'
                                    : status === 'completed'
                                        ? 'border-green-500 bg-green-50'
                                        : 'border-gray-200 bg-gray-50'
                                }
              `}
                        >
                            {/* Phase Number/Icon */}
                            <div className="flex-shrink-0 mr-4">
                                <span className="text-3xl">{phase.icon}</span>
                            </div>

                            {/* Phase Info */}
                            <div className="flex-1">
                                <h3 className={`
                  font-semibold
                  ${status === 'active' ? 'text-indigo-700' :
                                        status === 'completed' ? 'text-green-700' : 'text-gray-500'}
                `}>
                                    {phase.label}
                                </h3>
                                <p className={`
                  text-sm
                  ${status === 'active' ? 'text-indigo-600' :
                                        status === 'completed' ? 'text-green-600' : 'text-gray-400'}
                `}>
                                    {phase.description}
                                </p>
                            </div>

                            {/* Status Indicator */}
                            <div className="flex-shrink-0 ml-4">
                                {status === 'completed' && (
                                    <CheckCircle className="text-green-500" size={28} />
                                )}
                                {status === 'active' && (
                                    <Loader2 className="text-indigo-500 animate-spin" size={28} />
                                )}
                                {status === 'pending' && (
                                    <Circle className="text-gray-300" size={28} />
                                )}
                            </div>
                        </div>
                    )
                })}
            </div>

            {/* Progress Bar */}
            <div className="mt-8">
                <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 transition-all duration-500 ease-out"
                        style={{
                            width: `${((completedPhases.length + (currentPhase ? 0.5 : 0)) / phases.length) * 100}%`
                        }}
                    />
                </div>
                <p className="text-center text-sm text-gray-500 mt-2">
                    Phase {completedPhases.length + (currentPhase ? 1 : 0)} of {phases.length}
                </p>
            </div>

            {/* Estimated Time */}
            <div className="mt-6 text-center">
                <p className="text-gray-600">
                    <span className="font-medium">Estimated time remaining:</span>{' '}
                    {currentIndex === 0 && '60-90 seconds'}
                    {currentIndex === 1 && '45-60 seconds'}
                    {currentIndex === 2 && '20-30 seconds'}
                    {currentIndex === 3 && '10-15 seconds'}
                    {currentIndex === -1 && 'Starting...'}
                </p>
            </div>
        </div>
    )
}

export default PhaseProgress
