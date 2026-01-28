import React, { useState, useRef } from 'react'
import { Upload, X, FileText, Image, Search, Loader2 } from 'lucide-react'

/**
 * Research Input Form Component
 * Handles query input, case context, and file uploads
 */
const ResearchInputForm = ({ onSubmit, disabled, isLoading }) => {
    const [query, setQuery] = useState('')
    const [caseContext, setCaseContext] = useState('')
    const [files, setFiles] = useState([])
    const [dragActive, setDragActive] = useState(false)
    const fileInputRef = useRef(null)

    const allowedExtensions = ['.pdf', '.png', '.jpg', '.jpeg', '.gif', '.webp']

    const handleDrag = (e) => {
        e.preventDefault()
        e.stopPropagation()
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true)
        } else if (e.type === 'dragleave') {
            setDragActive(false)
        }
    }

    const validateFile = (file) => {
        const extension = '.' + file.name.split('.').pop().toLowerCase()
        return allowedExtensions.includes(extension)
    }

    const handleDrop = (e) => {
        e.preventDefault()
        e.stopPropagation()
        setDragActive(false)

        const droppedFiles = Array.from(e.dataTransfer.files)
        const validFiles = droppedFiles.filter(validateFile)

        if (validFiles.length !== droppedFiles.length) {
            alert('Some files were skipped. Only PDF and image files are allowed.')
        }

        setFiles(prev => [...prev, ...validFiles])
    }

    const handleFileSelect = (e) => {
        const selectedFiles = Array.from(e.target.files)
        const validFiles = selectedFiles.filter(validateFile)
        setFiles(prev => [...prev, ...validFiles])
    }

    const removeFile = (index) => {
        setFiles(prev => prev.filter((_, i) => i !== index))
    }

    const handleSubmit = (e) => {
        e.preventDefault()

        if (!query.trim()) {
            alert('Please enter a research query')
            return
        }

        onSubmit({
            query: query.trim(),
            caseContext: caseContext.trim() || null,
            files: files.length > 0 ? files : null
        })
    }

    const getFileIcon = (file) => {
        if (file.type === 'application/pdf') {
            return <FileText className="text-red-500" size={20} />
        }
        return <Image className="text-blue-500" size={20} />
    }

    return (
        <form onSubmit={handleSubmit} className="space-y-6">
            {/* Research Query */}
            <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                    Research Query <span className="text-red-500">*</span>
                </label>
                <textarea
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Describe your legal research question in detail. For example: 'What are the legal principles governing anticipatory bail under Section 438 CrPC? Include recent Supreme Court judgments on this topic.'"
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 transition-all resize-none"
                    rows={4}
                    disabled={disabled || isLoading}
                />
                <p className="text-xs text-gray-500 mt-1">
                    Be as specific as possible. Include relevant legal provisions, case context, or specific issues you want researched.
                </p>
            </div>

            {/* Case Context (Optional) */}
            <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                    Additional Case Context <span className="text-gray-400">(Optional)</span>
                </label>
                <textarea
                    value={caseContext}
                    onChange={(e) => setCaseContext(e.target.value)}
                    placeholder="Provide any additional context about your case, such as facts, parties involved, or specific legal issues..."
                    className="w-full px-4 py-3 border-2 border-gray-200 rounded-lg focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 transition-all resize-none"
                    rows={3}
                    disabled={disabled || isLoading}
                />
            </div>

            {/* File Upload */}
            <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">
                    Upload Documents <span className="text-gray-400">(Optional)</span>
                </label>

                {/* Drop Zone */}
                <div
                    onDragEnter={handleDrag}
                    onDragLeave={handleDrag}
                    onDragOver={handleDrag}
                    onDrop={handleDrop}
                    onClick={() => fileInputRef.current?.click()}
                    className={`
            border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all
            ${dragActive
                            ? 'border-indigo-500 bg-indigo-50'
                            : 'border-gray-300 hover:border-indigo-400 hover:bg-gray-50'
                        }
            ${disabled || isLoading ? 'opacity-50 cursor-not-allowed' : ''}
          `}
                >
                    <input
                        ref={fileInputRef}
                        type="file"
                        multiple
                        accept=".pdf,.png,.jpg,.jpeg,.gif,.webp"
                        onChange={handleFileSelect}
                        className="hidden"
                        disabled={disabled || isLoading}
                    />
                    <Upload className="mx-auto text-gray-400 mb-3" size={40} />
                    <p className="text-gray-600 font-medium">
                        Drag & drop files here, or click to browse
                    </p>
                    <p className="text-xs text-gray-500 mt-2">
                        Supported: PDF, PNG, JPG, JPEG, GIF, WebP
                    </p>
                </div>

                {/* File List */}
                {files.length > 0 && (
                    <div className="mt-4 space-y-2">
                        <p className="text-sm font-medium text-gray-700">
                            {files.length} file(s) selected:
                        </p>
                        {files.map((file, index) => (
                            <div
                                key={index}
                                className="flex items-center justify-between bg-gray-50 px-4 py-2 rounded-lg"
                            >
                                <div className="flex items-center gap-3">
                                    {getFileIcon(file)}
                                    <span className="text-sm text-gray-700 truncate max-w-xs">
                                        {file.name}
                                    </span>
                                    <span className="text-xs text-gray-400">
                                        ({(file.size / 1024).toFixed(1)} KB)
                                    </span>
                                </div>
                                <button
                                    type="button"
                                    onClick={() => removeFile(index)}
                                    className="text-gray-400 hover:text-red-500 transition-colors"
                                    disabled={disabled || isLoading}
                                >
                                    <X size={18} />
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Submit Button */}
            <button
                type="submit"
                disabled={disabled || isLoading || !query.trim()}
                className={`
          w-full py-4 rounded-lg font-bold text-lg flex items-center justify-center gap-3 transition-all
          ${disabled || isLoading || !query.trim()
                        ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                        : 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white hover:from-indigo-700 hover:to-purple-700 shadow-lg hover:shadow-xl'
                    }
        `}
            >
                {isLoading ? (
                    <>
                        <Loader2 className="animate-spin" size={24} />
                        Conducting Research...
                    </>
                ) : (
                    <>
                        <Search size={24} />
                        Start Research
                    </>
                )}
            </button>

            <p className="text-center text-sm text-gray-500">
                Research typically takes 30-90 seconds depending on complexity
            </p>
        </form>
    )
}

export default ResearchInputForm
