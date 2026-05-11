import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import {
  Share2,
  Loader2,
  AlertCircle,
  Edit3,
  Copy,
  CheckCircle,
  Search,
  X,
} from 'lucide-react'
import { cn } from '../lib/utils'
import { formatDate } from '../lib/utils'
import { getSocialMediaPosts, updateSocialMediaPost } from '../lib/api'
import type { SocialMediaStatus } from '../lib/types'

const statusOptions: { value: SocialMediaStatus | ''; label: string }[] = [
  { value: '', label: '全部' },
  { value: 'draft', label: '草稿' },
  { value: 'published', label: '已发布' },
]

function getPostStatus(isPublished: boolean): SocialMediaStatus {
  return isPublished ? 'published' : 'draft'
}

const statusBadge = (status: SocialMediaStatus) => {
  const map: Record<SocialMediaStatus, string> = {
    draft: 'bg-text-muted/10 text-text-muted',
    published: 'bg-success/10 text-success',
    archived: 'bg-danger/10 text-danger',
  }
  const labels: Record<SocialMediaStatus, string> = {
    draft: '草稿',
    published: '已发布',
    archived: '已废弃',
  }
  return (
    <span className={cn('px-2 py-0.5 rounded-full text-xs font-medium', map[status])}>
      {labels[status]}
    </span>
  )
}

interface EditModalProps {
  post: {
    id: string
    title: string
    body: string
    tags: string[]
    is_published: boolean
  }
  onClose: () => void
  onSave: (data: { title: string; body: string; tags: string[]; is_published: boolean }) => void
}

function EditModal({ post, onClose, onSave }: EditModalProps) {
  const [title, setTitle] = useState(post.title)
  const [body, setBody] = useState(post.body)
  const [tags, setTags] = useState(post.tags.join(', '))
  const [isPublished, setIsPublished] = useState(post.is_published)

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-card rounded-xl w-full max-w-lg max-h-[90vh] overflow-y-auto shadow-xl">
        <div className="flex items-center justify-between p-5 border-b border-border">
          <h3 className="text-lg font-semibold text-text">编辑社媒内容</h3>
          <button onClick={onClose} className="p-1 rounded hover:bg-bg">
            <X className="w-5 h-5 text-text-muted" />
          </button>
        </div>
        <div className="p-5 space-y-4">
          <div>
            <label className="block text-sm font-medium text-text mb-1">标题</label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-3 py-2 bg-bg border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-text mb-1">正文</label>
            <textarea
              value={body}
              onChange={(e) => setBody(e.target.value)}
              rows={8}
              className="w-full px-3 py-2 bg-bg border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary resize-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-text mb-1">标签（逗号分隔）</label>
            <input
              value={tags}
              onChange={(e) => setTags(e.target.value)}
              placeholder="面试技巧, 职场干货, ..."
              className="w-full px-3 py-2 bg-bg border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-text mb-1">状态</label>
            <select
              value={isPublished ? 'published' : 'draft'}
              onChange={(e) => setIsPublished(e.target.value === 'published')}
              className="w-full px-3 py-2 bg-bg border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
            >
              {statusOptions.filter((s) => s.value !== '').map((s) => (
                <option key={s.value} value={s.value}>{s.label}</option>
              ))}
            </select>
          </div>
        </div>
        <div className="flex justify-end gap-2 p-5 border-t border-border">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm font-medium text-text-secondary hover:bg-bg rounded-lg transition-colors"
          >
            取消
          </button>
          <button
            onClick={() =>
              onSave({
                title,
                body,
                tags: tags.split(/[,，]/).map((t) => t.trim()).filter(Boolean),
                is_published: isPublished,
              })
            }
            className="px-4 py-2 text-sm font-medium text-white bg-primary hover:bg-primary-dark rounded-lg transition-colors"
          >
            保存
          </button>
        </div>
      </div>
    </div>
  )
}

export default function SocialMediaPage() {
  const [status, setStatus] = useState<SocialMediaStatus | ''>('')
  const [search, setSearch] = useState('')
  const [editingId, setEditingId] = useState<string | null>(null)
  const [copiedId, setCopiedId] = useState<string | null>(null)
  const [updateError, setUpdateError] = useState<string | null>(null)

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['social-media'],
    queryFn: () => getSocialMediaPosts(1, 100),
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Parameters<typeof updateSocialMediaPost>[1] }) =>
      updateSocialMediaPost(id, data),
    onSuccess: () => {
      setEditingId(null)
      setUpdateError(null)
    },
    onError: (err: Error) => {
      setUpdateError(err.message)
      setEditingId(null)
    },
  })

  const handleCopy = (post: { id: string; title: string; body: string; tags: string[] }) => {
    const markdown = `# ${post.title}\n\n${post.body}\n\n${post.tags.map((t) => `#${t}`).join(' ')}`
    navigator.clipboard.writeText(markdown).then(() => {
      setCopiedId(post.id)
      setTimeout(() => setCopiedId(null), 2000)
    })
  }

  const filteredItems = data?.items.filter((p) => {
    const postStatus = getPostStatus(p.is_published)
    const matchesStatus = !status || postStatus === status
    const matchesSearch = !search ||
      p.title.toLowerCase().includes(search.toLowerCase()) ||
      p.body.toLowerCase().includes(search.toLowerCase())
    return matchesStatus && matchesSearch
  })

  const editingPost = data?.items.find((p) => p.id === editingId)

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-2xl font-semibold text-text">社媒内容</h2>
        <p className="text-text-secondary text-sm mt-1">管理所有生成的社交媒体草稿</p>
      </div>

      <div className="flex flex-col sm:flex-row gap-3 mb-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="text"
            placeholder="搜索标题或内容..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2.5 bg-card border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
          />
        </div>
        <div className="flex gap-2">
          {statusOptions.map((opt) => (
            <button
              key={opt.value}
              onClick={() => setStatus(opt.value as SocialMediaStatus | '')}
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

      {updateError && (
        <div className="mb-4 bg-warning/10 border border-warning/20 rounded-xl p-4 flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-warning flex-shrink-0" />
          <p className="text-sm text-warning">{updateError}</p>
        </div>
      )}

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
      {!isLoading && !isError && (
        <>
          {filteredItems?.length === 0 ? (
            <div className="text-center py-20 text-text-muted">
              <Share2 className="w-10 h-10 mx-auto mb-3 opacity-40" />
              <p>暂无社媒内容</p>
              <p className="text-sm mt-1">前往录音稿详情页生成社媒内容</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {filteredItems?.map((post) => (
                <div key={post.id} className="bg-card border border-border rounded-xl p-5 flex flex-col">
                  <div className="flex items-start justify-between gap-3 mb-3">
                    <h3 className="font-semibold text-text leading-snug">{post.title}</h3>
                    {statusBadge(getPostStatus(post.is_published))}
                  </div>
                  <p className="text-sm text-text-secondary leading-relaxed line-clamp-4 mb-3 flex-1">
                    {post.body}
                  </p>
                  <div className="flex flex-wrap gap-1.5 mb-4">
                    {post.tags.map((tag) => (
                      <span key={tag} className="px-2 py-0.5 bg-primary/10 text-primary text-xs rounded">
                        #{tag}
                      </span>
                    ))}
                  </div>
                  <div className="flex items-center justify-between pt-3 border-t border-border">
                    <span className="text-xs text-text-muted">{formatDate(post.created_at)}</span>
                    <div className="flex gap-2">
                      <button
                        onClick={() => setEditingId(post.id)}
                        className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-medium text-primary bg-primary/10 rounded-lg hover:bg-primary/20 transition-colors"
                      >
                        <Edit3 className="w-3.5 h-3.5" />
                        编辑
                      </button>
                      <button
                        onClick={() => handleCopy(post)}
                        className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-medium text-success bg-success/10 rounded-lg hover:bg-success/20 transition-colors"
                      >
                        {copiedId === post.id ? (
                          <CheckCircle className="w-3.5 h-3.5" />
                        ) : (
                          <Copy className="w-3.5 h-3.5" />
                        )}
                        {copiedId === post.id ? '已复制' : '复制'}
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {editingPost && (
        <EditModal
          post={editingPost}
          onClose={() => setEditingId(null)}
          onSave={(data) => updateMutation.mutate({ id: editingPost.id, data })}
        />
      )}
    </div>
  )
}
