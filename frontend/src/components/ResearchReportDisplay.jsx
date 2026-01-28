import React, { useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Download, RefreshCw, ExternalLink, FileText, File } from 'lucide-react'
import html2pdf from 'html2pdf.js'
import { asBlob } from 'html-docx-js-typescript'
import { saveAs } from 'file-saver'

/**
 * Research Report Display Component
 * Renders markdown report with proper styling and clickable links
 */
const ResearchReportDisplay = ({ report, onNewResearch }) => {
    const reportRef = useRef(null)

    const handleDownloadPDF = async () => {
        const element = reportRef.current
        const opt = {
            margin: [0.5, 0.5],
            filename: `legal-research-${new Date().toISOString().split('T')[0]}.pdf`,
            image: { type: 'jpeg', quality: 0.98 },
            html2canvas: { scale: 2 },
            jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
        }

        html2pdf().set(opt).from(element).save()
    }

    const handleDownloadWord = async () => {
        // Convert the rendered HTML content to Word
        // We clone the report element to clean it up if needed, but for now direct conversion
        const content = reportRef.current.innerHTML

        // Wrap in complete HTML for the docx converter
        const htmlString = `
            <!DOCTYPE html>
            <html>
                <head>
                    <meta charset="utf-8">
                    <title>Legal Research Report</title>
                </head>
                <body>
                    ${content}
                </body>
            </html>
        `

        try {
            const buffer = await asBlob(htmlString)
            saveAs(buffer, `legal-research-${new Date().toISOString().split('T')[0]}.docx`)
        } catch (error) {
            console.error('Error generating Word document:', error)
            alert('Failed to generate Word document. Please try again.')
        }
    }

    // Custom renderers for markdown
    const components = {
        // Headers
        h1: ({ children }) => (
            <h1 className="text-3xl font-bold text-gray-900 mt-8 mb-4 pb-2 border-b-2 border-indigo-200">
                {children}
            </h1>
        ),
        h2: ({ children }) => (
            <h2 className="text-2xl font-bold text-gray-800 mt-6 mb-3 pb-1 border-b border-gray-200">
                {children}
            </h2>
        ),
        h3: ({ children }) => (
            <h3 className="text-xl font-semibold text-gray-800 mt-5 mb-2">
                {children}
            </h3>
        ),
        h4: ({ children }) => (
            <h4 className="text-lg font-semibold text-gray-700 mt-4 mb-2">
                {children}
            </h4>
        ),

        // Paragraphs
        p: ({ children }) => (
            <p className="text-gray-700 leading-relaxed mb-4">
                {children}
            </p>
        ),

        // Links - make them clickable and styled
        a: ({ href, children }) => (
            <a
                href={href}
                target="_blank"
                rel="noopener noreferrer"
                className="text-indigo-600 hover:text-indigo-800 underline decoration-indigo-300 hover:decoration-indigo-500 inline-flex items-center gap-1"
            >
                {children}
                <ExternalLink size={14} className="inline" />
            </a>
        ),

        // Lists
        ul: ({ children }) => (
            <ul className="list-disc list-inside space-y-2 mb-4 text-gray-700">
                {children}
            </ul>
        ),
        ol: ({ children }) => (
            <ol className="list-decimal list-inside space-y-2 mb-4 text-gray-700">
                {children}
            </ol>
        ),
        li: ({ children }) => (
            <li className="ml-2">
                {children}
            </li>
        ),

        // Blockquotes - for case excerpts
        blockquote: ({ children }) => (
            <blockquote className="border-l-4 border-indigo-400 bg-indigo-50 pl-4 py-2 my-4 italic text-gray-700">
                {children}
            </blockquote>
        ),

        // Strong/Bold
        strong: ({ children }) => (
            <strong className="font-bold text-gray-900">
                {children}
            </strong>
        ),

        // Code/Technical terms
        code: ({ children, inline }) => {
            if (inline) {
                return (
                    <code className="bg-gray-100 px-1.5 py-0.5 rounded text-sm font-mono text-indigo-700">
                        {children}
                    </code>
                )
            }
            return (
                <code className="block bg-gray-100 p-4 rounded-lg text-sm font-mono overflow-x-auto my-4">
                    {children}
                </code>
            )
        },

        // Horizontal rule
        hr: () => (
            <hr className="my-6 border-t-2 border-gray-200" />
        ),

        // Tables
        table: ({ children }) => (
            <div className="overflow-x-auto my-4">
                <table className="min-w-full border border-gray-200 rounded-lg">
                    {children}
                </table>
            </div>
        ),
        th: ({ children }) => (
            <th className="bg-gray-100 px-4 py-2 text-left font-semibold text-gray-700 border-b">
                {children}
            </th>
        ),
        td: ({ children }) => (
            <td className="px-4 py-2 border-b border-gray-100">
                {children}
            </td>
        ),
    }

    return (
        <div className="bg-white rounded-xl shadow-lg">
            {/* Header */}
            <div className="bg-gradient-to-r from-indigo-600 to-purple-600 p-4 rounded-t-xl flex flex-col sm:flex-row items-center justify-between gap-4">
                <h2 className="text-xl font-bold text-white">📄 Research Report</h2>
                <div className="flex gap-2">
                    <button
                        onClick={handleDownloadPDF}
                        className="flex items-center gap-2 px-3 py-2 bg-white/20 hover:bg-white/30 text-white rounded-lg transition-colors text-sm font-medium"
                        title="Download as PDF"
                    >
                        <FileText size={16} />
                        PDF
                    </button>
                    <button
                        onClick={handleDownloadWord}
                        className="flex items-center gap-2 px-3 py-2 bg-white/20 hover:bg-white/30 text-white rounded-lg transition-colors text-sm font-medium"
                        title="Download as Word"
                    >
                        <File size={16} />
                        Word
                    </button>
                    <button
                        onClick={onNewResearch}
                        className="flex items-center gap-2 px-3 py-2 bg-pink-500 hover:bg-pink-600 text-white rounded-lg transition-colors text-sm font-medium ml-2"
                    >
                        <RefreshCw size={16} />
                        New Research
                    </button>
                </div>
            </div>

            {/* Report Content */}
            <div className="p-8 prose prose-indigo max-w-none">
                <div ref={reportRef} id="research-report-content">
                    <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        components={components}
                    >
                        {report}
                    </ReactMarkdown>
                </div>
            </div>
        </div>
    )
}

export default ResearchReportDisplay
