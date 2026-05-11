import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Search, FileText, Loader2, AlertCircle, ChevronLeft, ChevronRight } from 'lucide-react'
import { cn } from '../lib/utils'
import { formatDate } from '../lib/utils'
import { getTranscripts } from '../lib/api'
import type { TranscriptStatus } from '../lib/types'

const statusOptions: { value: TranscriptStatus | ''; label: string; color: string }[] = [
  { value: '', label: '全部', color: 'bg-text-muted' },
  { value: 'pending', label: '待处理', color: 'bg-text-muted' },
  { value: 'processing', label: '处理中', color: 'bg-info' },
  { value: 'completed', label: '已完成', color: 'bg-success' },
  { value: 'failed', label: '失败', color: 'bg-danger' },
]

const statusBadge = (status: TranscriptStatus) => {
  const map: Record<TranscriptStatus, string> = {
    pending: 'bg-text-muted/10 text-text-muted',
    processing: 'bg-info/10 text-info',
    completed: 'bg-success/10 text-success',
    failed: 'bg-danger/10 text-danger',
  }
  return map[status] || map.pending
}

export default function TranscriptsPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<TranscriptStatus | ''>('')
  const pageSize = 10

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['transcripts', page, search, status],
    queryFn: () => getTranscripts(page, pageSize, search || undefined, status || undefined),
  })

  return (
    <div>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-semibold text-text">录音稿列表</h2>
          <p className="text-text-secondary text-sm mt-1">管理所有上传的录音文字稿</p>
        </div>
        <Link
          to="/upload"
          className="inline-flex items-center justify-center gap-2 px-4 py-2.5 bg-primary text-white text-sm font-medium rounded-lg hover:bg-primary-dark transition-colors"
        >
          <FileText className="w-4 h-4" />
          上传新文件
        </Link>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-3 mb-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="text"
            placeholder="搜索文件名..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value)
              setPage(1)
            }}
            className="w-full pl-9 pr-4 py-2.5 bg-card border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
          />
        </div>
        <div className="flex gap-2">
          {statusOptions.map((opt) => (
            <button
              key={opt.value}
              onClick={() => {
                setStatus(opt.value as TranscriptStatus | '')
                setPage(1)
              }}
              className={cn(
                'px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                status === opt.value
                  ? 'bg-primary text-white'
                  : 'bg-card border border-border text-text-secondary hover:bg-bg'
              )}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="bg-card border border-border rounded-xl overflow-hidden">
        {isLoading && (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-8 h-8 text-primary animate-spin" />
          </div>
        )}
        {isError && (
          <div className="flex items-center justify-center gap-2 py-20 text-danger">
            <AlertCircle className="w-5 h-5" />
            <span>{(error as Error)?.message || '加载失败'}</span>
          </div>
        )}
        {!isLoading && !isError && data && (
          <>
            {data.items.length === 0 ? (
              <div className="text-center py-20 text-text-muted">
                <FileText className="w-10 h-10 mx-auto mb-3 opacity-40" />
                <p>暂无录音稿</p>
                <p className="text-sm mt-1">点击右上角上传新文件</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-bg border-b border-border">
                    <tr>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary">文件名</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary">状态</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary hidden sm:table-cell">字数</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary hidden md:table-cell">上传时间</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {data.items.map((t) => (
                      <tr
                        key={t.id}
                        className="hover:bg-bg/50 transition-colors cursor-pointer"
                      >
                        <td className="px-4 py-3">
                          <Link to={`/transcripts/${t.id}`} className="flex items-center gap-3">
                            <div className="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
                              <FileText className="w-4 h-4 text-primary" />
                            </div>
                            <span className="font-medium text-text truncate max-w-[200px] sm:max-w-xs">
                              {t.filename}
                            </span>
                          </Link>
                        </td>
                        <td className="px-4 py-3">
                          <span className={cn('px-2 py-1 rounded-full text-xs font-medium', statusBadge(t.status))}>
                            {statusOptions.find((s) => s.value === t.status)?.label || t.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-text-secondary hidden sm:table-cell">{t.word_count}</td>
                        <td className="px-4 py-3 text-text-secondary hidden md:table-cell">{formatDate(t.created_at)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Pagination */}
            {data.total > pageSize && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-border">
                <span className="text-sm text-text-muted">
                  共 {data.total} 条，第 {page} 页
                </span>
                <div className="flex gap-2">
                  <button
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                    disabled={page <= 1}
                    className="p-2 rounded-lg border border-border hover:bg-bg disabled:opacity-40 disabled:cursor-not-allowed"
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => setPage((p) => p + 1)}
                    disabled={!data.has_more}
                    className="p-2 rounded-lg border border-border hover:bg-bg disabled:opacity-40 disabled:cursor-not-allowed"
                  >
                    <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
