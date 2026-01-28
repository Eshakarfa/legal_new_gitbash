import React, { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Send, User, Bot, Loader2, MessageSquare, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react'

/**
 * Research Chat Interface Component
 * Allows follow-up questions after research is complete
 */
const ResearchChatInterface = ({
    sessionId,
    onSendMessage,
    chatHistory = [],
    isLoading = false
}) => {
    const [message, setMessage] = useState('')
    const [isExpanded, setIsExpanded] = useState(true)
    const messagesEndRef = useRef(null)
    const inputRef = useRef(null)

    // Auto-scroll to bottom when new messages arrive
    useEffect(() => {
        if (messagesEndRef.current) {
            messagesEndRef.current.scrollIntoView({ behavior: 'smooth' })
        }
    }, [chatHistory])

    const handleSubmit = (e) => {
        e.preventDefault()
        if (!message.trim() || isLoading) return

        onSendMessage(message.trim())
        setMessage('')
    }

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSubmit(e)
        }
    }

    // Markdown components for chat messages
    const markdownComponents = {
        p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
        a: ({ href, children }) => (
            <a
                href={href}
                target="_blank"
                rel="noopener noreferrer"
                className="text-indigo-600 hover:text-indigo-800 underline inline-flex items-center gap-1"
            >
                {children}
                <ExternalLink size={12} />
            </a>
        ),
        strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
        ul: ({ children }) => <ul className="list-disc list-inside my-2 space-y-1">{children}</ul>,
        ol: ({ children }) => <ol className="list-decimal list-inside my-2 space-y-1">{children}</ol>,
        li: ({ children }) => <li>{children}</li>,
        blockquote: ({ children }) => (
            <blockquote className="border-l-2 border-indigo-300 pl-3 my-2 italic text-gray-600">
                {children}
            </blockquote>
        ),
        code: ({ children, inline }) => (
            inline ? (
                <code className="bg-gray-100 px-1 py-0.5 rounded text-sm">{children}</code>
            ) : (
                <code className="block bg-gray-100 p-2 rounded text-sm my-2 overflow-x-auto">{children}</code>
            )
        ),
    }

    return (
        <div className="bg-white rounded-xl shadow-lg overflow-hidden">
            {/* Header */}
            <button
                onClick={() => setIsExpanded(!isExpanded)}
                className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 p-4 flex items-center justify-between text-white hover:from-indigo-700 hover:to-purple-700 transition-colors"
            >
                <div className="flex items-center gap-3">
                    <MessageSquare size={20} />
                    <h3 className="font-bold">Follow-up Questions</h3>
                    {chatHistory.length > 0 && (
                        <span className="bg-white/20 px-2 py-0.5 rounded text-sm">
                            {chatHistory.length} messages
                        </span>
                    )}
                </div>
                {isExpanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
            </button>

            {isExpanded && (
                <>
                    {/* Messages Container */}
                    <div className="h-96 overflow-y-auto p-4 space-y-4 bg-gray-50">
                        {/* Welcome message if no chat history */}
                        {chatHistory.length === 0 && (
                            <div className="flex items-start gap-3">
                                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center flex-shrink-0">
                                    <Bot size={18} className="text-white" />
                                </div>
                                <div className="flex-1 bg-white rounded-lg p-4 shadow-sm">
                                    <p className="text-gray-700">
                                        👋 I've completed the research. Feel free to ask follow-up questions about the findings!
                                    </p>
                                    <p className="text-gray-500 text-sm mt-2">
                                        For example:
                                    </p>
                                    <ul className="text-gray-600 text-sm mt-1 space-y-1">
                                        <li>• "What are the key principles from this research?"</li>
                                        <li>• "Can you explain [specific case] in more detail?"</li>
                                        <li>• "How does this apply to [specific situation]?"</li>
                                    </ul>
                                </div>
                            </div>
                        )}

                        {/* Chat Messages */}
                        {chatHistory.map((msg, index) => (
                            <div
                                key={index}
                                className={`flex items-start gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
                            >
                                {/* Avatar */}
                                <div className={`
                  w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0
                  ${msg.role === 'user'
                                        ? 'bg-gradient-to-br from-green-500 to-teal-500'
                                        : 'bg-gradient-to-br from-indigo-500 to-purple-500'}
                `}>
                                    {msg.role === 'user'
                                        ? <User size={18} className="text-white" />
                                        : <Bot size={18} className="text-white" />
                                    }
                                </div>

                                {/* Message Bubble */}
                                <div className={`
                  flex-1 max-w-[80%] rounded-lg p-4 shadow-sm
                  ${msg.role === 'user'
                                        ? 'bg-gradient-to-br from-green-500 to-teal-500 text-white'
                                        : 'bg-white text-gray-700'}
                `}>
                                    {msg.role === 'user' ? (
                                        <p>{msg.content}</p>
                                    ) : (
                                        <ReactMarkdown
                                            remarkPlugins={[remarkGfm]}
                                            components={markdownComponents}
                                        >
                                            {msg.content}
                                        </ReactMarkdown>
                                    )}
                                </div>
                            </div>
                        ))}

                        {/* Loading Indicator */}
                        {isLoading && (
                            <div className="flex items-start gap-3">
                                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center flex-shrink-0">
                                    <Bot size={18} className="text-white" />
                                </div>
                                <div className="bg-white rounded-lg p-4 shadow-sm">
                                    <div className="flex items-center gap-2 text-gray-500">
                                        <Loader2 className="animate-spin" size={18} />
                                        <span>Thinking...</span>
                                    </div>
                                </div>
                            </div>
                        )}

                        {/* Scroll anchor */}
                        <div ref={messagesEndRef} />
                    </div>

                    {/* Input Area */}
                    <form onSubmit={handleSubmit} className="p-4 border-t bg-white">
                        <div className="flex gap-3">
                            <input
                                ref={inputRef}
                                type="text"
                                value={message}
                                onChange={(e) => setMessage(e.target.value)}
                                onKeyDown={handleKeyDown}
                                placeholder="Ask a follow-up question..."
                                className="flex-1 px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 transition-all"
                                disabled={isLoading}
                            />
                            <button
                                type="submit"
                                disabled={!message.trim() || isLoading}
                                className={`
                  px-6 py-3 rounded-lg font-semibold flex items-center gap-2 transition-all
                  ${!message.trim() || isLoading
                                        ? 'bg-gray-200 text-gray-400 cursor-not-allowed'
                                        : 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white hover:from-indigo-700 hover:to-purple-700 shadow-lg hover:shadow-xl'
                                    }
                `}
                            >
                                {isLoading ? (
                                    <Loader2 className="animate-spin" size={20} />
                                ) : (
                                    <Send size={20} />
                                )}
                            </button>
                        </div>
                        <p className="text-xs text-gray-500 mt-2 text-center">
                            Press Enter to send • Shift+Enter for new line
                        </p>
                    </form>
                </>
            )}
        </div>
    )
}

export default ResearchChatInterface
