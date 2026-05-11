import { useState, useCallback, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { UploadCloud, File, X, CheckCircle, AlertCircle } from 'lucide-react'
import { cn } from '../lib/utils'
import { uploadTranscript } from '../lib/api'

export default function UploadPage() {
  const [dragOver, setDragOver] = useState(false)
  const [file, setFile] = useState<File | null>(null)
  const [progress, setProgress] = useState(0)
  const [status, setStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle')
  const [errorMsg, setErrorMsg] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  const validateAndSetFile = (f: File) => {
    const validExts = ['.txt', '.md', '.markdown']
    const validTypes = ['text/plain', 'text/markdown']
    const isValidExt = validExts.some((ext) => f.name.toLowerCase().endsWith(ext))
    const isValidType = validTypes.includes(f.type)
    if (!isValidExt && !isValidType) {
      setStatus('error')
      setErrorMsg('不支持的文件格式，请上传 TXT 或 Markdown 文件')
      setFile(null)
      return
    }
    if (f.size > 20 * 1024 * 1024) {
      setStatus('error')
      setErrorMsg('文件大小超过 20MB 限制')
      setFile(null)
      return
    }
    setFile(f)
    setStatus('idle')
    setErrorMsg('')
    setProgress(0)
  }

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const f = e.dataTransfer.files[0]
    if (f) validateAndSetFile(f)
  }, [])

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (f) validateAndSetFile(f)
  }

  const handleUpload = async () => {
    if (!file) return
    setStatus('uploading')
    setProgress(0)
    const interval = setInterval(() => {
      setProgress((p) => {
        if (p >= 90) return p
        return p + Math.random() * 15
      })
    }, 200)
    try {
      const res = await uploadTranscript(file, file.name.replace(/\.[^/.]+$/, ''))
      clearInterval(interval)
      setProgress(100)
      setStatus('success')
      setTimeout(() => {
        navigate(`/transcripts/${res.transcript_id}`)
      }, 1200)
    } catch (err: unknown) {
      clearInterval(interval)
      setStatus('error')
      setErrorMsg((err instanceof Error ? err.message : String(err)) || '上传失败，请重试')
      setProgress(0)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-semibold text-text mb-2">上传录音稿</h2>
      <p className="text-text-secondary mb-6">支持 TXT / Markdown 格式，最大 20MB</p>

      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={cn(
          'border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors',
          dragOver
            ? 'border-primary bg-primary-light'
            : 'border-border bg-card hover:border-primary/50'
        )}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".txt,.md,.markdown,text/plain,text/markdown"
          className="hidden"
          onChange={handleFileChange}
        />
        <UploadCloud className={cn('w-12 h-12 mx-auto mb-3', dragOver ? 'text-primary' : 'text-text-muted')} />
        <p className="text-text font-medium mb-1">点击或拖拽文件到此处上传</p>
        <p className="text-text-muted text-sm">支持 .txt, .md 格式，最大 20MB</p>
      </div>

      {file && status !== 'success' && (
        <div className="mt-6 bg-card border border-border rounded-xl p-4">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center">
                <File className="w-5 h-5 text-primary" />
              </div>
              <div>
                <p className="text-sm font-medium text-text">{file.name}</p>
                <p className="text-xs text-text-muted">{(file.size / 1024).toFixed(1)} KB</p>
              </div>
            </div>
            <button
              onClick={(e) => {
                e.stopPropagation()
                setFile(null)
                setStatus('idle')
                setProgress(0)
              }}
              className="p-1 rounded hover:bg-bg"
            >
              <X className="w-4 h-4 text-text-muted" />
            </button>
          </div>
          {status === 'uploading' && (
            <div className="w-full bg-bg rounded-full h-2 mb-3">
              <div
                className="bg-primary h-2 rounded-full transition-all"
                style={{ width: `${Math.min(progress, 100)}%` }}
              />
            </div>
          )}
          <button
            onClick={handleUpload}
            disabled={status === 'uploading'}
            className={cn(
              'w-full py-2.5 rounded-lg text-sm font-medium text-white transition-colors',
              status === 'uploading' ? 'bg-primary/60 cursor-not-allowed' : 'bg-primary hover:bg-primary-dark'
            )}
          >
            {status === 'uploading' ? '上传中...' : '开始上传'}
          </button>
        </div>
      )}

      {status === 'success' && (
        <div className="mt-6 bg-success/10 border border-success/20 rounded-xl p-4 flex items-center gap-3">
          <CheckCircle className="w-5 h-5 text-success flex-shrink-0" />
          <div>
            <p className="text-sm font-medium text-success">上传成功！</p>
            <p className="text-xs text-success/80">即将跳转到录音稿详情页...</p>
          </div>
        </div>
      )}

      {status === 'error' && errorMsg && (
        <div className="mt-6 bg-danger/10 border border-danger/20 rounded-xl p-4 flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-danger flex-shrink-0" />
          <p className="text-sm font-medium text-danger">{errorMsg}</p>
        </div>
      )}
    </div>
  )
}
