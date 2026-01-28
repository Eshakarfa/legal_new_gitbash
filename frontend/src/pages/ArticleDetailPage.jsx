import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, Loader2, AlertCircle, Home } from 'lucide-react'
import { getArticleByNumber } from '../services/constitutionService'
import ArticleViewer from '../components/ArticleViewer'

const ArticleDetailPage = () => {
  const { articleNumber } = useParams()
  const navigate = useNavigate()
  
  const [article, setArticle] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Decode article number from URL
  const decodedArticleNumber = decodeURIComponent(articleNumber)

  useEffect(() => {
    fetchArticle()
  }, [articleNumber])

  const fetchArticle = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await getArticleByNumber(decodedArticleNumber)
      setArticle(data)
    } catch (err) {
      console.error('Error fetching article:', err)
      setError('Failed to load article. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleNavigatePrev = () => {
    if (article?.prev_article) {
      navigate(`/constitution/article/${encodeURIComponent(article.prev_article)}`)
    }
  }

  const handleNavigateNext = () => {
    if (article?.next_article) {
      navigate(`/constitution/article/${encodeURIComponent(article.next_article)}`)
    }
  }

  const handleViewCases = () => {
    // Navigate to ProvisionCasesPage with article filter
    navigate(`/provision/article/${encodeURIComponent(decodedArticleNumber)}`)
  }

  const handleBackToConstitution = () => {
    navigate('/constitution?view=parts')
  }

  const handleGoHome = () => {
    navigate('/')
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="animate-spin h-12 w-12 text-indigo-600 mx-auto mb-4" />
          <p className="text-gray-600">Loading article...</p>
        </div>
      </div>
    )
  }

  if (error || !article) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md">
          <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Article Not Found</h2>
          <p className="text-gray-600 mb-6">{error || 'The requested article could not be found.'}</p>
          <div className="flex gap-3 justify-center">
            <button
              onClick={handleBackToConstitution}
              className="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
            >
              Browse Constitution
            </button>
            <button
              onClick={handleGoHome}
              className="px-6 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
            >
              Go Home
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8 max-w-5xl">
        {/* Breadcrumb Navigation */}
        <nav className="mb-6" data-testid="breadcrumb">
          <ol className="flex items-center gap-2 text-sm text-gray-600">
            <li>
              <button
                onClick={handleGoHome}
                className="hover:text-indigo-600 flex items-center gap-1"
              >
                <Home size={16} />
                Home
              </button>
            </li>
            <li className="text-gray-400">/</li>
            <li>
              <button
                onClick={handleBackToConstitution}
                className="hover:text-indigo-600"
              >
                Constitution
              </button>
            </li>
            {article.part_number && (
              <>
                <li className="text-gray-400">/</li>
                <li>
                  <button
                    onClick={handleBackToConstitution}
                    className="hover:text-indigo-600"
                  >
                    {article.part_number}
                  </button>
                </li>
              </>
            )}
            <li className="text-gray-400">/</li>
            <li className="font-medium text-gray-900">{article.article_number}</li>
          </ol>
        </nav>

        {/* Back Button */}
        <button
          onClick={handleBackToConstitution}
          className="flex items-center text-indigo-600 hover:text-indigo-800 mb-6 transition-colors font-medium"
          data-testid="back-to-constitution-button"
        >
          <ArrowLeft size={20} className="mr-2" />
          Back to Constitution
        </button>

        {/* Article Viewer */}
        <ArticleViewer
          articleData={article}
          onNavigatePrev={handleNavigatePrev}
          onNavigateNext={handleNavigateNext}
          onViewCases={handleViewCases}
        />

        {/* Related Information */}
        {article.part_number && (
          <div className="mt-6 bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-3">About This Article</h3>
            <div className="space-y-2 text-sm text-gray-700">
              <p>
                This article is part of <strong>{article.part_number}: {article.part_title}</strong> of the Constitution of India.
              </p>
              {article.cases_count > 0 && (
                <p>
                  This article has been cited in <strong>{article.cases_count}</strong> Supreme Court case{article.cases_count !== 1 ? 's' : ''} in our database.
                </p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default ArticleDetailPage
