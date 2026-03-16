import { useCallback, useState } from 'react'
import { Upload, File, X, Loader2 } from 'lucide-react'

interface FileUploaderProps {
  onUpload: (file: File) => Promise<void>
  accept?: string
  maxSize?: number
  label?: string
  isUploading?: boolean
}

export function FileUploader({
  onUpload,
  accept = '.pdf,.doc,.docx',
  maxSize = 10 * 1024 * 1024, // 10MB
  label = 'Upload your CV',
  isUploading: externalUploading,
}: FileUploaderProps) {
  const [isDragging, setIsDragging] = useState(false)
  const [file, setFile] = useState<File | null>(null)
  const [internalUploading, setInternalUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const isUploading = externalUploading ?? internalUploading

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
  }, [])

  const validateFile = (file: File): string | null => {
    if (file.size > maxSize) {
      return `File size exceeds ${maxSize / 1024 / 1024}MB limit`
    }
    const allowedTypes = accept.split(',').map((t) => t.trim())
    const fileExt = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!allowedTypes.some((t) => t === fileExt || file.type.includes(t.replace('.', '')))) {
      return `File type not allowed. Accepted: ${accept}`
    }
    return null
  }

  const handleFile = async (selectedFile: File) => {
    const validationError = validateFile(selectedFile)
    if (validationError) {
      setError(validationError)
      return
    }

    setFile(selectedFile)
    setError(null)
    setInternalUploading(true)

    try {
      await onUpload(selectedFile)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setInternalUploading(false)
    }
  }

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragging(false)
      const droppedFile = e.dataTransfer.files[0]
      if (droppedFile) {
        handleFile(droppedFile)
      }
    },
    [handleFile]
  )

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      handleFile(selectedFile)
    }
  }

  const clearFile = () => {
    setFile(null)
    setError(null)
  }

  return (
    <div className="w-full">
      <label className="block text-sm font-medium text-gray-700 mb-2">
        {label}
      </label>
      
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`
          relative border-2 border-dashed rounded-lg p-8 text-center transition-colors
          ${isDragging ? 'border-purple-500 bg-purple-50' : 'border-gray-300 hover:border-gray-400'}
          ${error ? 'border-red-300 bg-red-50' : ''}
        `}
      >
        {isUploading ? (
          <div className="flex flex-col items-center gap-2">
            <Loader2 className="w-8 h-8 text-purple-500 animate-spin" />
            <p className="text-sm text-gray-600">Uploading and parsing CV...</p>
          </div>
        ) : file ? (
          <div className="flex items-center justify-center gap-3">
            <File className="w-8 h-8 text-green-500" />
            <div className="text-left">
              <p className="text-sm font-medium text-gray-900">{file.name}</p>
              <p className="text-xs text-gray-500">
                {(file.size / 1024).toFixed(1)} KB
              </p>
            </div>
            <button
              onClick={clearFile}
              className="p-1 hover:bg-gray-100 rounded-full"
            >
              <X className="w-4 h-4 text-gray-500" />
            </button>
          </div>
        ) : (
          <>
            <Upload className="w-10 h-10 text-gray-400 mx-auto mb-3" />
            <p className="text-sm text-gray-600 mb-1">
              Drag and drop your file here, or{' '}
              <span className="text-purple-600 font-medium">browse</span>
            </p>
            <p className="text-xs text-gray-500">
              Supported formats: PDF, DOC, DOCX (Max {maxSize / 1024 / 1024}MB)
            </p>
          </>
        )}
        
        <input
          type="file"
          accept={accept}
          onChange={handleInputChange}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
          disabled={isUploading}
        />
      </div>
      
      {error && (
        <p className="mt-2 text-sm text-red-600">{error}</p>
      )}
    </div>
  )
}
