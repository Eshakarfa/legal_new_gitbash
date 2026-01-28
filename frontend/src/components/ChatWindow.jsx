import { useState, useEffect, useRef } from 'react';
import { X, Send, MessageCircle, Loader, CheckCircle, AlertCircle, ChevronDown, ChevronUp, Sparkles } from 'lucide-react';
import { initializeChat, askQuestion } from '../services/chatService';

/**
 * ChatWindow Component
 * Interactive Q&A interface for asking questions about Supreme Court judgments
 * 
 * @param {string} caseId - The case ID to chat about
 * @param {string} caseTitle - The case title for display
 * @param {boolean} isOpen - Whether the chat window is visible
 * @param {Function} onClose - Callback to close the chat window
 */
const ChatWindow = ({ caseId, caseTitle, isOpen, onClose }) => {
  // Initialization states
  const [isInitializing, setIsInitializing] = useState(false);
  const [isReady, setIsReady] = useState(false);
  const [initError, setInitError] = useState(null);
  
  // Chat states
  const [chatMessages, setChatMessages] = useState([]);
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // Refs
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  
  // Initialize chat when component opens
  useEffect(() => {
    if (isOpen && !isReady && !isInitializing) {
      handleInitialize();
    }
  }, [isOpen, caseId]);
  
  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [chatMessages]);
  
  // Focus input when ready
  useEffect(() => {
    if (isReady && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isReady]);
  
  const handleInitialize = async () => {
    setIsInitializing(true);
    setInitError(null);
    
    try {
      const result = await initializeChat(caseId);
      
      if (result.status === 'ready') {
        setIsReady(true);
        // Add welcome message
        setChatMessages([{
          role: 'assistant',
          content: `I'm ready to answer your questions about this judgment. You can ask about the main issues, court's reasoning, final decision, or any specific aspect of the case.`,
          timestamp: new Date()
        }]);
      }
    } catch (error) {
      setInitError(error.message || 'Failed to prepare judgment. Please try again.');
    } finally {
      setIsInitializing(false);
    }
  };
  
  const handleSendQuestion = async () => {
    if (!currentQuestion.trim() || isLoading) return;
    
    const question = currentQuestion.trim();
    setCurrentQuestion('');
    setError(null);
    
    // Add user message to chat
    const userMessage = {
      role: 'user',
      content: question,
      timestamp: new Date()
    };
    setChatMessages(prev => [...prev, userMessage]);
    
    setIsLoading(true);
    
    try {
      // Get chat history (last 6 messages = 3 exchanges)
      const history = chatMessages.slice(-6);
      
      const result = await askQuestion(caseId, question, history);
      
      // Add AI response to chat
      const aiMessage = {
        role: 'assistant',
        content: result.answer,
        references: result.references,
        timestamp: new Date(),
        has_sufficient_context: result.has_sufficient_context
      };
      setChatMessages(prev => [...prev, aiMessage]);
      
    } catch (error) {
      setError(error.message || 'Failed to get answer. Please try again.');
      // Keep question in input for retry
      setCurrentQuestion(question);
    } finally {
      setIsLoading(false);
    }
  };
  
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };
  
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendQuestion();
    }
  };
  
  const setSuggestedQuestion = (question) => {
    setCurrentQuestion(question);
    if (inputRef.current) {
      inputRef.current.focus();
    }
  };
  
  if (!isOpen) return null;
  
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-end md:items-center md:justify-end p-4">
      {/* Overlay for mobile */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50 md:hidden"
        onClick={onClose}
      />
      
      {/* Chat Window */}
      <div className="relative w-full h-full md:w-[500px] md:h-[700px] bg-white rounded-lg shadow-2xl flex flex-col animate-slide-in z-50">
        
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-t-lg">
          <div className="flex items-center gap-2">
            <Sparkles className="w-5 h-5" />
            <div>
              <h3 className="font-semibold text-sm">AI Legal Assistant</h3>
              <p className="text-xs opacity-90 truncate max-w-[300px]">{caseTitle}</p>
            </div>
          </div>
          <button 
            onClick={onClose}
            className="hover:bg-white hover:bg-opacity-20 p-1 rounded transition"
            data-testid="chat-close-button"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        
        {/* Status Bar */}
        {isInitializing && (
          <div className="p-3 bg-blue-50 border-b flex items-center gap-2">
            <Loader className="w-4 h-4 animate-spin text-blue-600" />
            <span className="text-sm text-blue-800">
              Preparing judgment for analysis... This may take up to 30 seconds.
            </span>
          </div>
        )}
        
        {initError && (
          <div className="p-3 bg-red-50 border-b">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-red-600" />
                <span className="text-sm text-red-800">{initError}</span>
              </div>
              <button
                onClick={handleInitialize}
                className="text-sm text-red-600 hover:text-red-800 font-medium"
                data-testid="retry-initialization-button"
              >
                Retry
              </button>
            </div>
          </div>
        )}
        
        {isReady && (
          <div className="p-3 bg-green-50 border-b flex items-center gap-2">
            <CheckCircle className="w-4 h-4 text-green-600" />
            <span className="text-sm text-green-800">
              Ready to answer your questions about this judgment
            </span>
          </div>
        )}
        
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4" data-testid="chat-messages-area">
          {chatMessages.length === 0 && isReady && (
            <EmptyState onSuggestedQuestion={setSuggestedQuestion} />
          )}
          
          {chatMessages.map((message, index) => (
            <div key={index}>
              {message.role === 'user' ? (
                <UserMessage message={message} />
              ) : (
                <AIMessage message={message} />
              )}
            </div>
          ))}
          
          {isLoading && <LoadingIndicator />}
          
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
              <div className="flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-red-600" />
                <span className="text-sm text-red-800">{error}</span>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>
        
        {/* Input Area */}
        {isReady && (
          <div className="border-t p-4">
            <div className="flex gap-2">
              <textarea
                ref={inputRef}
                value={currentQuestion}
                onChange={(e) => setCurrentQuestion(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask a question about this judgment..."
                className="flex-1 px-3 py-2 border rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
                rows={2}
                disabled={isLoading}
                data-testid="chat-input-textarea"
              />
              <button
                onClick={handleSendQuestion}
                disabled={!currentQuestion.trim() || isLoading}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition"
                data-testid="chat-send-button"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
            
            {/* Disclaimer */}
            <p className="text-xs text-gray-500 mt-2">
              ⚠️ AI-generated answers may not be legally accurate. Always verify with the full judgment.
            </p>
          </div>
        )}
        
      </div>
    </div>
  );
};

// Empty State Component
const EmptyState = ({ onSuggestedQuestion }) => (
  <div className="flex flex-col items-center justify-center h-full text-center p-8">
    <MessageCircle className="w-16 h-16 text-gray-300 mb-4" />
    <h3 className="text-lg font-semibold text-gray-700 mb-2">
      Ask a Question
    </h3>
    <p className="text-sm text-gray-500 mb-4">
      I can help you understand this judgment better
    </p>
    <div className="space-y-2 text-left w-full max-w-sm">
      <p className="text-xs text-gray-600 mb-2">Try asking:</p>
      <button 
        onClick={() => onSuggestedQuestion("What was the main issue in this case?")}
        className="block w-full text-left text-sm text-blue-600 hover:text-blue-800 hover:bg-blue-50 px-3 py-2 rounded transition"
        data-testid="suggested-question-1"
      >
        • What was the main issue in this case?
      </button>
      <button 
        onClick={() => onSuggestedQuestion("How did the Court decide?")}
        className="block w-full text-left text-sm text-blue-600 hover:text-blue-800 hover:bg-blue-50 px-3 py-2 rounded transition"
        data-testid="suggested-question-2"
      >
        • How did the Court decide?
      </button>
      <button 
        onClick={() => onSuggestedQuestion("What is the legal principle established?")}
        className="block w-full text-left text-sm text-blue-600 hover:text-blue-800 hover:bg-blue-50 px-3 py-2 rounded transition"
        data-testid="suggested-question-3"
      >
        • What is the legal principle established?
      </button>
    </div>
  </div>
);

// User Message Component
const UserMessage = ({ message }) => (
  <div className="flex justify-end" data-testid="user-message">
    <div className="max-w-[80%] bg-blue-600 text-white rounded-lg px-4 py-2">
      <p className="text-sm whitespace-pre-wrap">{message.content}</p>
      <p className="text-xs opacity-75 mt-1">
        {new Date(message.timestamp).toLocaleTimeString()}
      </p>
    </div>
  </div>
);

// AI Message Component
const AIMessage = ({ message }) => {
  const [showReferences, setShowReferences] = useState(false);
  
  return (
    <div className="flex justify-start" data-testid="ai-message">
      <div className="max-w-[85%] bg-gray-100 rounded-lg px-4 py-3">
        <p className="text-sm text-gray-800 whitespace-pre-wrap">
          {message.content}
        </p>
        
        {message.references && message.references.length > 0 && (
          <div className="mt-3">
            <button
              onClick={() => setShowReferences(!showReferences)}
              className="text-xs text-blue-600 hover:text-blue-800 font-medium flex items-center gap-1"
              data-testid="toggle-references-button"
            >
              {showReferences ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
              References ({message.references.length})
            </button>
            
            {showReferences && (
              <div className="mt-2 space-y-2" data-testid="references-section">
                {message.references.map((ref, idx) => (
                  <div key={idx} className="bg-white p-2 rounded border border-gray-200">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-medium text-gray-600">
                        {ref.chunk_id}
                      </span>
                      <span className="text-xs text-gray-500">
                        {(ref.similarity_score * 100).toFixed(0)}% relevant
                      </span>
                    </div>
                    <p className="text-xs text-gray-700">
                      "{ref.chunk_text}"
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
        
        {message.has_sufficient_context === false && (
          <div className="mt-2 p-2 bg-yellow-50 border border-yellow-200 rounded">
            <p className="text-xs text-yellow-800">
              ⚠️ Limited relevant context found. The answer may not be comprehensive.
            </p>
          </div>
        )}
        
        <p className="text-xs text-gray-500 mt-2">
          {new Date(message.timestamp).toLocaleTimeString()}
        </p>
      </div>
    </div>
  );
};

// Loading Indicator Component
const LoadingIndicator = () => (
  <div className="flex justify-start" data-testid="loading-indicator">
    <div className="bg-gray-100 rounded-lg px-4 py-3">
      <div className="flex items-center gap-2">
        <div className="flex space-x-1">
          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
        <span className="text-xs text-gray-600">Thinking...</span>
      </div>
    </div>
  </div>
);

export default ChatWindow;
