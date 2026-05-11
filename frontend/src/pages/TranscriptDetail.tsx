import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import {
  ArrowLeft,
  FileText,
  Loader2,
  AlertCircle,
  ChevronDown,
  ChevronUp,
  Share2,
  Lightbulb,
  BookOpen,
  CheckCircle,
  XCircle,
} from 'lucide-react'
import { cn } from '../lib/utils'
import { formatDate } from '../lib/utils'
import { getTranscript, getTranscriptSegments, generateSocialMedia, extractSkills, generateCourse } from '../lib/api'

export default function TranscriptDetailPage() {
  const { id } = useParams<{ id: string }>()
  const [showRaw, setShowRaw] = useState(false)

  const { data: transcript, isLoading, isError, error } = useQuery({
    queryKey: ['transcript', id],
    queryFn: () => getTranscript(id!),
    enabled: !!id,
  })

  const { data: segments } = useQuery({
    queryKey: ['transcript-segments', id],
    queryFn: () => getTranscriptSegments(id!),
    enabled: !!id,
  })

  const socialMutation = useMutation({
    mutationFn: () => generateSocialMedia(id!),
  })

  const skillMutation = useMutation({
    mutationFn: () => extractSkills(id!),
  })

  const courseMutation = useMutation({
    mutationFn: () => generateCourse(undefined, true),
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 text-primary animate-spin" />
      </div>
    )
  }

  if (isError || !transcript) {
    return (
      <div className="flex items-center justify-center gap-2 py-20 text-danger">
        <AlertCircle className="w-5 h-5" />
        <span>{(error as Error)?.message || '加载失败'}</span>
      </div>
    )
  }

  const statusBadge = (status: string) => {
    const map: Record<string, string> = {
      pending: 'bg-text-muted/10 text-text-muted',
      processing: 'bg-info/10 text-info',
      completed: 'bg-success/10 text-success',
      failed: 'bg-danger/10 text-danger',
    }
    const labels: Record<string, string> = {
      pending: '待处理',
      processing: '处理中',
      completed: '已完成',
      failed: '失败',
    }
    return (
      <span className={cn('px-2 py-1 rounded-full text-xs font-medium', map[status] || map.pending)}>
        {labels[status] || status}
      </span>
    )
  }

  const displayText = transcript.processed_text || transcript.raw_text || ''

  return (
    <div className="max-w-4xl">
      <Link
        to="/transcripts"
        className="inline-flex items-center gap-1 text-sm text-text-secondary hover:text-primary mb-4"
      >
        <ArrowLeft className="w-4 h-4" />
        返回列表
      </Link>

      <div className="bg-card border border-border rounded-xl p-5 mb-6">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
            <FileText className="w-6 h-6 text-primary" />
          </div>
          <div className="flex-1 min-w-0">
            <h2 className="text-xl font-semibold text-text truncate">{transcript.title || transcript.filename}</h2>
            <div className="flex flex-wrap items-center gap-3 mt-2 text-sm text-text-secondary">
              {statusBadge(transcript.status)}
              <span>{transcript.word_count} 字</span>
              <span>上传于 {formatDate(transcript.created_at)}</span>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex flex-wrap gap-2 mt-5 pt-5 border-t border-border">
          <button
            onClick={() => socialMutation.mutate()}
            disabled={socialMutation.isPending}
            className="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 text-primary text-sm font-medium rounded-lg hover:bg-primary/20 transition-colors disabled:opacity-50"
          >
            {socialMutation.isPending ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : socialMutation.isSuccess ? (
              <CheckCircle className="w-4 h-4" />
            ) : (
              <Share2 className="w-4 h-4" />
            )}
            生成社媒内容
          </button>
          <button
            onClick={() => skillMutation.mutate()}
            disabled={skillMutation.isPending}
            className="inline-flex items-center gap-2 px-4 py-2 bg-warning/10 text-warning text-sm font-medium rounded-lg hover:bg-warning/20 transition-colors disabled:opacity-50"
          >
            {skillMutation.isPending ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : skillMutation.isSuccess ? (
              <CheckCircle className="w-4 h-4" />
            ) : (
              <Lightbulb className="w-4 h-4" />
            )}
            提取 Skill
          </button>
          <button
            onClick={() => courseMutation.mutate()}
            disabled={courseMutation.isPending}
            className="inline-flex items-center gap-2 px-4 py-2 bg-success/10 text-success text-sm font-medium rounded-lg hover:bg-success/20 transition-colors disabled:opacity-50"
          >
            {courseMutation.isPending ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : courseMutation.isSuccess ? (
              <CheckCircle className="w-4 h-4" />
            ) : (
              <BookOpen className="w-4 h-4" />
            )}
            生成课程
          </button>
        </div>
      </div>

      {/* Raw text */}
      <div className="bg-card border border-border rounded-xl overflow-hidden mb-6">
        <button
          onClick={() => setShowRaw(!showRaw)}
          className="w-full flex items-center justify-between px-5 py-4 hover:bg-bg/50 transition-colors"
        >
          <span className="font-medium text-text">原始文本</span>
          {showRaw ? <ChevronUp className="w-5 h-5 text-text-muted" /> : <ChevronDown className="w-5 h-5 text-text-muted" />}
        </button>
        {showRaw && (
          <div className="px-5 pb-5">
            <pre className="whitespace-pre-wrap text-sm text-text-secondary leading-relaxed bg-bg rounded-lg p-4 max-h-96 overflow-y-auto">
              {displayText}
            </pre>
          </div>
        )}
      </div>

      {/* Segments */}
      {segments && segments.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-text mb-4">内容片段</h3>
          <div className="space-y-3">
            {segments.map((seg) => (
              <div key={seg.id} className="bg-card border border-border rounded-xl p-4">
                <div className="flex items-center gap-2 mb-2">
                  <span className="px-2 py-0.5 bg-primary/10 text-primary text-xs font-medium rounded">
                    {seg.topic}
                  </span>
                </div>
                <p className="text-sm text-text-secondary leading-relaxed">{seg.content}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {socialMutation.isSuccess && (
        <div className="mt-4 bg-success/10 border border-success/20 rounded-xl p-4 flex items-center gap-3">
          <CheckCircle className="w-5 h-5 text-success flex-shrink-0" />
          <p className="text-sm text-success">社媒内容生成任务已提交，请前往社媒内容页查看</p>
        </div>
      )}
      {socialMutation.isError && (
        <div className="mt-4 bg-danger/10 border border-danger/20 rounded-xl p-4 flex items-center gap-3">
          <XCircle className="w-5 h-5 text-danger flex-shrink-0" />
          <p className="text-sm text-danger">{(socialMutation.error as Error)?.message || '社媒生成失败'}</p>
        </div>
      )}

      {skillMutation.isSuccess && (
        <div className="mt-4 bg-success/10 border border-success/20 rounded-xl p-4 flex items-center gap-3">
          <CheckCircle className="w-5 h-5 text-success flex-shrink-0" />
          <p className="text-sm text-success">Skill 提取任务已提交，请前往 Skill 库查看</p>
        </div>
      )}
      {skillMutation.isError && (
        <div className="mt-4 bg-danger/10 border border-danger/20 rounded-xl p-4 flex items-center gap-3">
          <XCircle className="w-5 h-5 text-danger flex-shrink-0" />
          <p className="text-sm text-danger">{(skillMutation.error as Error)?.message || 'Skill 提取失败'}</p>
        </div>
      )}

      {courseMutation.isSuccess && (
        <div className="mt-4 bg-success/10 border border-success/20 rounded-xl p-4 flex items-center gap-3">
          <CheckCircle className="w-5 h-5 text-success flex-shrink-0" />
          <p className="text-sm text-success">课程生成任务已提交，请前往课程体系页查看</p>
        </div>
      )}
      {courseMutation.isError && (
        <div className="mt-4 bg-danger/10 border border-danger/20 rounded-xl p-4 flex items-center gap-3">
          <XCircle className="w-5 h-5 text-danger flex-shrink-0" />
          <p className="text-sm text-danger">{(courseMutation.error as Error)?.message || '课程生成失败'}</p>
        </div>
      )}
    </div>
  )
}
