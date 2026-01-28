import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, Bot } from 'lucide-react'

import DisclaimerModal from '../components/DisclaimerModal'
import ResearchInputForm from '../components/ResearchInputForm'
import PhaseProgress from '../components/PhaseProgress'
import ResearchReportDisplay from '../components/ResearchReportDisplay'
import SourcesPanel from '../components/SourcesPanel'
import ResearchChatInterface from '../components/ResearchChatInterface'
import { conductResearch, sendFollowUpQuestion } from '../services/legalResearchService'

/**
 * Legal Research Assistant Page
 * Main page for the AI-powered legal research chatbot
 */
const LegalResearchAssistantPage = () => {
    const navigate = useNavigate()

    // State management
    const [disclaimerAccepted, setDisclaimerAccepted] = useState(() => {
        return localStorage.getItem('legalResearchDisclaimerAccepted') === 'true'
    })
    const [isResearching, setIsResearching] = useState(false)
    const [currentPhase, setCurrentPhase] = useState(null)
    const [completedPhases, setCompletedPhases] = useState([])
    const [researchResult, setResearchResult] = useState(null)
    const [error, setError] = useState(null)
    const [chatHistory, setChatHistory] = useState([])
    const [isChatLoading, setIsChatLoading] = useState(false)

    const phases = ['understanding', 'planning', 'execution', 'synthesis']

    // Handle disclaimer acceptance
    const handleAcceptDisclaimer = () => {
        setDisclaimerAccepted(true)
        localStorage.setItem('legalResearchDisclaimerAccepted', 'true')
    }

    // Simulate phase progression (actual phases come from backend)
    const simulatePhases = async () => {
        for (const phase of phases) {
            setCurrentPhase(phase)
            // Wait for phase duration
            await new Promise(resolve => setTimeout(resolve,
                phase === 'understanding' ? 5000 :
                    phase === 'planning' ? 8000 :
                        phase === 'execution' ? 15000 :
                            10000
            ))
            setCompletedPhases(prev => [...prev, phase])
        }
    }

    // Handle research submission
    const handleStartResearch = async (formData) => {
        setIsResearching(true)
        setError(null)
        setResearchResult(null)
        setCurrentPhase(null)
        setCompletedPhases([])
        setChatHistory([])

        try {
            // Start phase simulation in parallel with actual research
            const phaseSimulation = simulatePhases()

            // Actual API call
            const result = await conductResearch(formData)

            // Wait for simulation to complete (or skip if research is done)
            setCurrentPhase(null)
            setCompletedPhases(phases)

            if (result.error) {
                setError(result.error)
            } else {
                setResearchResult(result)
            }

        } catch (err) {
            console.error('Research error:', err)
            setError(err.response?.data?.detail || err.message || 'An unexpected error occurred')
        } finally {
            setIsResearching(false)
            setCurrentPhase(null)
        }
    }

    // Handle follow-up chat
    const handleSendChatMessage = async (message) => {
        if (!researchResult?.session_id) {
            setError('No active research session')
            return
        }

        // Add user message to history immediately
        const userMessage = { role: 'user', content: message }
        setChatHistory(prev => [...prev, userMessage])
        setIsChatLoading(true)

        try {
            const response = await sendFollowUpQuestion({
                sessionId: researchResult.session_id,
                question: message,
                chatHistory: [...chatHistory, userMessage]
            })

            if (response.answer) {
                const assistantMessage = { role: 'assistant', content: response.answer }
                setChatHistory(prev => [...prev, assistantMessage])
            }

        } catch (err) {
            console.error('Chat error:', err)
            const errorMessage = {
                role: 'assistant',
                content: `Sorry, I encountered an error: ${err.response?.data?.detail || err.message}. Please try again.`
            }
            setChatHistory(prev => [...prev, errorMessage])
        } finally {
            setIsChatLoading(false)
        }
    }

    // Handle new research
    const handleNewResearch = () => {
        setResearchResult(null)
        setError(null)
        setCurrentPhase(null)
        setCompletedPhases([])
        setChatHistory([])
    }

    return (
        <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50">
            {/* Disclaimer Modal */}
            {!disclaimerAccepted && (
                <DisclaimerModal onAccept={handleAcceptDisclaimer} />
            )}

            <div className="container mx-auto px-4 py-8 max-w-7xl">
                {/* Back Button */}
                <button
                    onClick={() => navigate('/')}
                    className="flex items-center gap-2 text-gray-600 hover:text-indigo-600 mb-6 transition-colors"
                >
                    <ArrowLeft size={20} />
                    Back to Home
                </button>

                {/* Header */}
                <div className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 text-white rounded-2xl shadow-2xl p-8 mb-8">
                    <div className="flex items-center gap-4 mb-4">
                        <div className="w-16 h-16 bg-white/20 rounded-xl flex items-center justify-center">
                            <Bot size={36} />
                        </div>
                        <div>
                            <h1 className="text-4xl font-bold">AI Legal Research Assistant</h1>
                            <p className="text-lg opacity-90 mt-1">
                                Powered by IndianKanoon API & Gemini AI
                            </p>
                        </div>
                    </div>
                    <p className="text-white/80 max-w-3xl">
                        Conduct comprehensive legal research with AI-powered analysis. Upload case documents,
                        ask complex legal questions, and receive evidence-based research reports with verified citations.
                    </p>
                    <div className="flex flex-wrap gap-4 mt-6">
                        <span className="bg-white/20 px-3 py-1 rounded-full text-sm">
                            📚 IndianKanoon Integration
                        </span>
                        <span className="bg-white/20 px-3 py-1 rounded-full text-sm">
                            🔍 Web Research
                        </span>
                        <span className="bg-white/20 px-3 py-1 rounded-full text-sm">
                            📄 PDF/Image Analysis
                        </span>
                        <span className="bg-white/20 px-3 py-1 rounded-full text-sm">
                            💬 Follow-up Chat
                        </span>
                    </div>
                </div>

                {/* Error Display */}
                {error && (
                    <div className="bg-red-50 border-2 border-red-300 rounded-xl p-6 mb-8">
                        <h3 className="font-bold text-red-900 mb-2 flex items-center gap-2">
                            <span className="text-2xl">⚠️</span>
                            Research Error
                        </h3>
                        <p className="text-red-800">{error}</p>
                        <button
                            onClick={handleNewResearch}
                            className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
                        >
                            Try Again
                        </button>
                    </div>
                )}

                {/* Main Content Area */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                    {/* Left Column - Input Form / Progress / Report */}
                    <div className="lg:col-span-2 space-y-8">
                        {/* Research Input Form - Show when not researching and no results */}
                        {!isResearching && !researchResult && !error && (
                            <div className="bg-white rounded-xl shadow-lg p-8">
                                <h2 className="text-2xl font-bold text-gray-800 mb-6">
                                    Start Your Research
                                </h2>
                                <ResearchInputForm
                                    onSubmit={handleStartResearch}
                                    disabled={!disclaimerAccepted}
                                    isLoading={isResearching}
                                />
                            </div>
                        )}

                        {/* Phase Progress - Show during research */}
                        {isResearching && (
                            <PhaseProgress
                                currentPhase={currentPhase}
                                completedPhases={completedPhases}
                            />
                        )}

                        {/* Research Report - Show when complete */}
                        {researchResult && (
                            <>
                                <ResearchReportDisplay
                                    report={researchResult.report_markdown}
                                    onNewResearch={handleNewResearch}
                                />

                                {/* Chat Interface */}
                                <ResearchChatInterface
                                    sessionId={researchResult.session_id}
                                    onSendMessage={handleSendChatMessage}
                                    chatHistory={chatHistory}
                                    isLoading={isChatLoading}
                                />
                            </>
                        )}
                    </div>

                    {/* Right Column - Sources Panel (when results available) */}
                    <div className="lg:col-span-1">
                        {researchResult && (
                            <div className="sticky top-8">
                                <SourcesPanel sources={researchResult.sources} />

                                {/* Research Metadata */}
                                <div className="bg-white rounded-xl shadow-lg p-6 mt-6">
                                    <h3 className="font-bold text-gray-800 mb-4">📊 Research Stats</h3>
                                    <div className="space-y-3 text-sm">
                                        <div className="flex justify-between">
                                            <span className="text-gray-600">Session ID:</span>
                                            <span className="font-mono text-xs text-gray-500 truncate max-w-[150px]">
                                                {researchResult.session_id?.slice(0, 8)}...
                                            </span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-gray-600">Cases Found:</span>
                                            <span className="font-semibold text-indigo-600">
                                                {researchResult.metadata?.sources_found?.indiankanoon_cases || 0}
                                            </span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-gray-600">Web Sources:</span>
                                            <span className="font-semibold text-green-600">
                                                {researchResult.metadata?.sources_found?.web_sources || 0}
                                            </span>
                                        </div>
                                        <div className="flex justify-between">
                                            <span className="text-gray-600">Est. Cost:</span>
                                            <span className="font-semibold text-gray-700">
                                                ₹{(researchResult.metadata?.total_cost || 0).toFixed(2)}
                                            </span>
                                        </div>
                                        {researchResult.metadata?.files_processed > 0 && (
                                            <div className="flex justify-between">
                                                <span className="text-gray-600">Files Processed:</span>
                                                <span className="font-semibold text-purple-600">
                                                    {researchResult.metadata.files_processed}
                                                </span>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Tips when no results */}
                        {!researchResult && !isResearching && (
                            <div className="bg-white rounded-xl shadow-lg p-6">
                                <h3 className="font-bold text-gray-800 mb-4">💡 Research Tips</h3>
                                <ul className="space-y-3 text-sm text-gray-600">
                                    <li className="flex gap-2">
                                        <span>✓</span>
                                        <span>Be specific about the legal issue you're researching</span>
                                    </li>
                                    <li className="flex gap-2">
                                        <span>✓</span>
                                        <span>Include relevant legal provisions (Articles, Sections)</span>
                                    </li>
                                    <li className="flex gap-2">
                                        <span>✓</span>
                                        <span>Upload case documents for context-aware research</span>
                                    </li>
                                    <li className="flex gap-2">
                                        <span>✓</span>
                                        <span>Use follow-up chat for clarifications</span>
                                    </li>
                                    <li className="flex gap-2">
                                        <span>✓</span>
                                        <span>Always verify citations independently</span>
                                    </li>
                                </ul>

                                <div className="mt-6 p-4 bg-indigo-50 rounded-lg">
                                    <h4 className="font-semibold text-indigo-800 mb-2">Example Queries:</h4>
                                    <ul className="text-xs text-indigo-700 space-y-2">
                                        <li>"What are the grounds for anticipatory bail under Section 438 CrPC?"</li>
                                        <li>"Recent Supreme Court judgments on Article 21 and privacy rights"</li>
                                        <li>"Legal principles governing specific performance under Contract Act"</li>
                                    </ul>
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}

export default LegalResearchAssistantPage
