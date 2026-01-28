import React from 'react'
import { Users, Calendar, FileText, ExternalLink } from 'lucide-react'
import ProvisionTag from './ProvisionTag'

const CaseMetadataSection = ({ caseData }) => {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 space-y-6">
      <h2 className="text-xl font-bold text-gray-900 mb-4">Case Metadata</h2>

      {/* Basic Information */}
      <div>
        <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
          <FileText size={16} className="mr-2" />
          Basic Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <p className="text-xs text-gray-500 mb-1">Case Number</p>
            <p className="text-sm font-medium text-gray-900">{caseData.case_number}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 mb-1">Date of Judgment</p>
            <p className="text-sm font-medium text-gray-900">
              {new Date(caseData.date_of_judgment).toLocaleDateString('en-IN', {
                year: 'numeric',
                month: 'long',
                day: 'numeric'
              })}
            </p>
          </div>
          <div>
            <p className="text-xs text-gray-500 mb-1">Case Type</p>
            <p className="text-sm font-medium text-gray-900">{caseData.case_type}</p>
          </div>
          <div>
            <p className="text-xs text-gray-500 mb-1">Category</p>
            <p className="text-sm font-medium text-gray-900">{caseData.category}</p>
          </div>
        </div>
      </div>

      {/* Bench Information */}
      <div className="border-t pt-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
          <Users size={16} className="mr-2" />
          Bench Information
        </h3>
        <div className="mb-2">
          <p className="text-xs text-gray-500 mb-1">Bench Size: {caseData.bench_size} Judge(s)</p>
        </div>
        <div className="space-y-1">
          {caseData.bench_judges && caseData.bench_judges.map((judge, idx) => (
            <div key={idx} className="flex items-center text-sm text-gray-700">
              <span className="w-2 h-2 bg-indigo-600 rounded-full mr-2"></span>
              {judge}
            </div>
          ))}
        </div>
      </div>

      {/* Citations */}
      {caseData.citations && caseData.citations.length > 0 && (
        <div className="border-t pt-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Citations</h3>
          <div className="space-y-2">
            {caseData.citations.map((citation, idx) => (
              <div key={idx} className="flex items-start">
                <span className="text-indigo-600 mr-2">•</span>
                <p className="text-sm text-gray-700">{citation}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Provisions Mentioned */}
      <div className="border-t pt-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-3">Provisions Mentioned</h3>
        
        {/* Articles */}
        {caseData.articles_mentioned && caseData.articles_mentioned.length > 0 && (
          <div className="mb-3">
            <p className="text-xs text-gray-500 mb-2">Constitution Articles:</p>
            <div className="flex flex-wrap gap-2">
              {caseData.articles_mentioned.map((article, idx) => (
                <ProvisionTag key={idx} provision={article} type="article" variant="default" />
              ))}
            </div>
          </div>
        )}
        
        {/* Sections */}
        {caseData.sections_mentioned && caseData.sections_mentioned.length > 0 && (
          <div className="mb-3">
            <p className="text-xs text-gray-500 mb-2">Sections:</p>
            <div className="flex flex-wrap gap-2">
              {caseData.sections_mentioned.map((section, idx) => (
                <ProvisionTag key={idx} provision={section} type="section" variant="default" />
              ))}
            </div>
          </div>
        )}
        
        {/* Acts */}
        {caseData.acts_mentioned && caseData.acts_mentioned.length > 0 && (
          <div>
            <p className="text-xs text-gray-500 mb-2">Acts Cited:</p>
            <ul className="list-disc list-inside space-y-1">
              {caseData.acts_mentioned.map((act, idx) => (
                <li key={idx} className="text-sm text-gray-700">{act}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Decision Outcome */}
      <div className="border-t pt-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-2">Decision Outcome</h3>
        <div className="inline-flex items-center px-4 py-2 rounded-lg bg-gradient-to-r from-indigo-50 to-purple-50 border border-indigo-200">
          <span className="text-base font-semibold text-indigo-900">
            {caseData.decision_outcome?.replace(/_/g, ' ').toUpperCase()}
          </span>
        </div>
      </div>
    </div>
  )
}

export default CaseMetadataSection