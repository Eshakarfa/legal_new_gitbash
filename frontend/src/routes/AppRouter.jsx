import React from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import HomePage from '../pages/HomePage'
import SearchResultsPage from '../pages/SearchResultsPage'
import CaseDetailPage from '../pages/CaseDetailPage'
import ProvisionCasesPage from '../pages/ProvisionCasesPage'
import ConstitutionPage from '../pages/ConstitutionPage'
import ArticleDetailPage from '../pages/ArticleDetailPage'
import AnalyticsPage from '../pages/AnalyticsPage'
import LegalResearchAssistantPage from '../pages/LegalResearchAssistantPage'

const AppRouter = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/search" element={<SearchResultsPage />} />
        <Route path="/case/:caseId" element={<CaseDetailPage />} />
        <Route path="/provision/:type/:value" element={<ProvisionCasesPage />} />
        <Route path="/constitution" element={<ConstitutionPage />} />
        <Route path="/constitution/article/:articleNumber" element={<ArticleDetailPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/legal-research" element={<LegalResearchAssistantPage />} />
      </Routes>
    </BrowserRouter>
  )
}

export default AppRouter