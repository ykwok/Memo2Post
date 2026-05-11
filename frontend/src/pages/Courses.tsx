import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import {
  BookOpen,
  Loader2,
  AlertCircle,
  ChevronRight,
  ChevronDown,
  PlayCircle,
  Plus,
  X,
  FileText,
  CheckCircle,
  XCircle,
} from 'lucide-react'
import { formatDate } from '../lib/utils'
import { getCourses, getCourse, generateCourse } from '../lib/api'
import type { CourseDetail } from '../lib/types'

interface CourseModalProps {
  course: CourseDetail
  onClose: () => void
}

function CourseModal({ course, onClose }: CourseModalProps) {
  const [expandedLessons, setExpandedLessons] = useState<Set<string>>(new Set())

  const toggleLesson = (id: string) => {
    setExpandedLessons((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-card rounded-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-xl">
        <div className="flex items-center justify-between p-5 border-b border-border">
          <div>
            <h3 className="text-lg font-semibold text-text">{course.title}</h3>
            {course.description && (
              <p className="text-sm text-text-secondary mt-1">{course.description}</p>
            )}
            <div className="flex items-center gap-3 mt-2 text-sm text-text-secondary">
              <span className="flex items-center gap-1">
                <FileText className="w-3.5 h-3.5" />
                {course.total_lessons} 课时
              </span>
              <span className="px-2 py-0.5 bg-primary/10 text-primary text-xs rounded">
                {course.status === 'completed' ? '已完成' : course.status === 'processing' ? '处理中' : '待处理'}
              </span>
            </div>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-bg">
            <X className="w-5 h-5 text-text-muted" />
          </button>
        </div>
        <div className="p-5 space-y-3">
          {course.lessons.map((lesson) => (
            <div key={lesson.id} className="border border-border rounded-xl overflow-hidden">
              <button
                onClick={() => toggleLesson(lesson.id)}
                className="w-full flex items-center justify-between px-4 py-3 bg-bg hover:bg-bg/80 transition-colors"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <PlayCircle className="w-4 h-4 text-primary flex-shrink-0" />
                  <span className="text-sm text-text-muted flex-shrink-0">第{lesson.lesson_number}课</span>
                  <span className="font-medium text-text text-sm truncate">{lesson.title}</span>
                </div>
                {expandedLessons.has(lesson.id) ? (
                  <ChevronDown className="w-4 h-4 text-text-muted flex-shrink-0" />
                ) : (
                  <ChevronRight className="w-4 h-4 text-text-muted flex-shrink-0" />
                )}
              </button>
              {expandedLessons.has(lesson.id) && (
                <div className="px-4 py-3 border-t border-border">
                  <div className="mb-3">
                    <label className="text-xs font-medium text-text-muted uppercase">大纲</label>
                    <p className="text-sm text-text-secondary mt-1">{lesson.outline}</p>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-text-muted uppercase">讲义内容</label>
                    <pre className="text-sm text-text-secondary mt-1 whitespace-pre-wrap bg-bg rounded-lg p-3 max-h-64 overflow-y-auto">
                      {lesson.content}
                    </pre>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

interface CreateModalProps {
  onClose: () => void
  onSubmit: (topic: string) => void
  isPending: boolean
}

function CreateModal({ onClose, onSubmit, isPending }: CreateModalProps) {
  const [topic, setTopic] = useState('')

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-card rounded-xl w-full max-w-md shadow-xl">
        <div className="flex items-center justify-between p-5 border-b border-border">
          <h3 className="text-lg font-semibold text-text">生成新课程</h3>
          <button onClick={onClose} className="p-1 rounded hover:bg-bg">
            <X className="w-5 h-5 text-text-muted" />
          </button>
        </div>
        <div className="p-5">
          <label className="block text-sm font-medium text-text mb-1">课程主题</label>
          <input
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="例如：面试技巧、团队管理、产品经理方法论"
            className="w-full px-3 py-2 bg-bg border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
          />
        </div>
        <div className="flex justify-end gap-2 p-5 border-t border-border">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm font-medium text-text-secondary hover:bg-bg rounded-lg transition-colors"
          >
            取消
          </button>
          <button
            onClick={() => onSubmit(topic)}
            disabled={isPending || !topic.trim()}
            className="px-4 py-2 text-sm font-medium text-white bg-primary hover:bg-primary-dark rounded-lg transition-colors disabled:opacity-50"
          >
            {isPending ? '生成中...' : '开始生成'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default function CoursesPage() {
  const [detailId, setDetailId] = useState<string | null>(null)
  const [showCreate, setShowCreate] = useState(false)
  const [toast, setToast] = useState<{ type: 'success' | 'error'; message: string } | null>(null)

  const { data: coursesData, isLoading, isError, error, refetch } = useQuery({
    queryKey: ['courses'],
    queryFn: () => getCourses(1, 50),
  })

  const { data: detailCourse } = useQuery({
    queryKey: ['course', detailId],
    queryFn: () => getCourse(detailId!),
    enabled: !!detailId,
  })

  const generateMutation = useMutation({
    mutationFn: (topic: string) => generateCourse(topic || undefined, false),
    onSuccess: () => {
      setToast({ type: 'success', message: '课程生成任务已提交，请稍后刷新查看' })
      setShowCreate(false)
      refetch()
    },
    onError: (err: Error) => {
      setToast({ type: 'error', message: err.message || '课程生成失败' })
    },
  })

  const handleCreate = (topic: string) => {
    generateMutation.mutate(topic)
  }

  const courses = coursesData?.items || []

  return (
    <div>
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <h2 className="text-2xl font-semibold text-text">课程体系</h2>
          <p className="text-text-secondary text-sm mt-1">基于录音稿生成的结构化课程</p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="inline-flex items-center justify-center gap-2 px-4 py-2.5 bg-primary text-white text-sm font-medium rounded-lg hover:bg-primary-dark transition-colors"
        >
          <Plus className="w-4 h-4" />
          生成课程
        </button>
      </div>

      {/* Toast */}
      {toast && (
        <div className={`mb-4 rounded-xl p-4 flex items-center gap-3 ${
          toast.type === 'success'
            ? 'bg-success/10 border border-success/20'
            : 'bg-danger/10 border border-danger/20'
        }`}>
          {toast.type === 'success' ? (
            <CheckCircle className="w-5 h-5 text-success flex-shrink-0" />
          ) : (
            <XCircle className="w-5 h-5 text-danger flex-shrink-0" />
          )}
          <p className={`text-sm ${toast.type === 'success' ? 'text-success' : 'text-danger'}`}>
            {toast.message}
          </p>
          <button onClick={() => setToast(null)} className="ml-auto">
            <X className="w-4 h-4 text-text-muted" />
          </button>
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
          {courses.length === 0 ? (
            <div className="text-center py-20 text-text-muted">
              <BookOpen className="w-10 h-10 mx-auto mb-3 opacity-40" />
              <p>暂无课程</p>
              <p className="text-sm mt-1">点击右上角生成新课程</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {courses.map((course) => (
                <div
                  key={course.id}
                  onClick={() => setDetailId(course.id)}
                  className="bg-card border border-border rounded-xl p-5 cursor-pointer hover:shadow-md hover:border-primary/30 transition-all"
                >
                  <div className="flex items-start gap-3 mb-4">
                    <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
                      <BookOpen className="w-5 h-5 text-primary" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-text truncate">{course.title}</h3>
                      <span className="inline-block mt-1 px-2 py-0.5 bg-primary/10 text-primary text-xs rounded">
                        {course.status === 'completed' ? '已完成' : course.status === 'processing' ? '处理中' : '待处理'}
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center gap-4 text-sm text-text-secondary">
                    <span className="flex items-center gap-1">
                      <FileText className="w-3.5 h-3.5" />
                      {course.total_lessons} 课时
                    </span>
                  </div>
                  <div className="mt-4 pt-3 border-t border-border flex items-center justify-between">
                    <span className="text-xs text-text-muted">{formatDate(course.created_at)}</span>
                    <span className="text-xs text-primary font-medium flex items-center gap-1">
                      查看详情
                      <ChevronRight className="w-3.5 h-3.5" />
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {detailCourse && <CourseModal course={detailCourse} onClose={() => setDetailId(null)} />}
      {showCreate && (
        <CreateModal
          onClose={() => setShowCreate(false)}
          onSubmit={handleCreate}
          isPending={generateMutation.isPending}
        />
      )}
    </div>
  )
}
