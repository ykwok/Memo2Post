import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  Lightbulb,
  Loader2,
  AlertCircle,
  Search,
  Eye,
  X,
  UserCheck,
  Users,
} from 'lucide-react'
import { cn } from '../lib/utils'
import { formatDate } from '../lib/utils'
import { getSkills } from '../lib/api'
import type { Perspective, Skill } from '../lib/types'

const perspectiveOptions: { value: Perspective | ''; label: string; icon: typeof UserCheck }[] = [
  { value: '', label: '全部视角', icon: Users },
  { value: 'interviewer', label: '面试官', icon: UserCheck },
  { value: 'candidate', label: '候选人', icon: UserCheck },
]

const perspectiveBadge = (p: Perspective) => {
  return p === 'interviewer'
    ? 'bg-primary/10 text-primary'
    : 'bg-warning/10 text-warning'
}

interface DetailModalProps {
  skill: Skill
  onClose: () => void
}

function DetailModal({ skill, onClose }: DetailModalProps) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-card rounded-xl w-full max-w-lg shadow-xl">
        <div className="flex items-center justify-between p-5 border-b border-border">
          <div className="flex items-center gap-2">
            <Lightbulb className="w-5 h-5 text-primary" />
            <h3 className="text-lg font-semibold text-text">Skill 详情</h3>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-bg">
            <X className="w-5 h-5 text-text-muted" />
          </button>
        </div>
        <div className="p-5 space-y-4">
          <div>
            <label className="text-xs font-medium text-text-muted uppercase">场景</label>
            <p className="text-sm text-text mt-1">{skill.scenario}</p>
          </div>
          <div>
            <label className="text-xs font-medium text-text-muted uppercase">动作</label>
            <p className="text-sm text-text mt-1">{skill.action}</p>
          </div>
          <div>
            <label className="text-xs font-medium text-text-muted uppercase">预期结果</label>
            <p className="text-sm text-text mt-1">{skill.expected_result}</p>
          </div>
          <div className="flex items-center gap-4">
            <div>
              <label className="text-xs font-medium text-text-muted uppercase">视角</label>
              <div className="mt-1">
                <span className={cn('px-2 py-0.5 rounded-full text-xs font-medium', perspectiveBadge(skill.perspective))}>
                  {skill.perspective === 'interviewer' ? '面试官' : '候选人'}
                </span>
              </div>
            </div>
            <div>
              <label className="text-xs font-medium text-text-muted uppercase">创建时间</label>
              <p className="text-sm text-text mt-1">{formatDate(skill.created_at)}</p>
            </div>
          </div>
        </div>
        <div className="flex justify-end p-5 border-t border-border">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm font-medium text-white bg-primary hover:bg-primary-dark rounded-lg transition-colors"
          >
            关闭
          </button>
        </div>
      </div>
    </div>
  )
}

export default function SkillsPage() {
  const [perspective, setPerspective] = useState<Perspective | ''>('')
  const [search, setSearch] = useState('')
  const [detailId, setDetailId] = useState<string | null>(null)

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['skills', search, perspective],
    queryFn: () => getSkills(1, 50, search || undefined, perspective || undefined),
  })

  const detailSkill = data?.items.find((s) => s.id === detailId)

  return (
    <div>
      <div className="mb-6">
        <h2 className="text-2xl font-semibold text-text">Skill 库</h2>
        <p className="text-text-secondary text-sm mt-1">从录音稿中提取的技能与方法论</p>
      </div>

      <div className="flex flex-col sm:flex-row gap-3 mb-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="text"
            placeholder="全文搜索场景、动作、预期结果..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2.5 bg-card border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary"
          />
        </div>
        <div className="flex gap-2">
          {perspectiveOptions.map((opt) => (
            <button
              key={opt.value}
              onClick={() => setPerspective(opt.value as Perspective | '')}
              className={cn(
                'inline-flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                perspective === opt.value
                  ? 'bg-primary text-white'
                  : 'bg-card border border-border text-text-secondary hover:bg-bg'
              )}
            >
              <opt.icon className="w-4 h-4" />
              {opt.label}
            </button>
          ))}
        </div>
      </div>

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
        {!isLoading && !isError && (
          <>
            {data?.items.length === 0 ? (
              <div className="text-center py-20 text-text-muted">
                <Lightbulb className="w-10 h-10 mx-auto mb-3 opacity-40" />
                <p>暂无 Skill 记录</p>
                <p className="text-sm mt-1">前往录音稿详情页提取 Skill</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-bg border-b border-border">
                    <tr>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary">场景</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary">动作</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary hidden lg:table-cell">预期结果</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary">视角</th>
                      <th className="text-left px-4 py-3 font-medium text-text-secondary hidden md:table-cell">创建时间</th>
                      <th className="text-right px-4 py-3 font-medium text-text-secondary">操作</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border">
                    {data?.items.map((skill) => (
                      <tr key={skill.id} className="hover:bg-bg/50 transition-colors">
                        <td className="px-4 py-3 text-text font-medium max-w-[180px] truncate">
                          {skill.scenario}
                        </td>
                        <td className="px-4 py-3 text-text-secondary max-w-[200px] truncate">
                          {skill.action}
                        </td>
                        <td className="px-4 py-3 text-text-secondary max-w-[240px] truncate hidden lg:table-cell">
                          {skill.expected_result}
                        </td>
                        <td className="px-4 py-3">
                          <span className={cn('px-2 py-0.5 rounded-full text-xs font-medium', perspectiveBadge(skill.perspective))}>
                            {skill.perspective === 'interviewer' ? '面试官' : '候选人'}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-text-muted hidden md:table-cell">
                          {formatDate(skill.created_at)}
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button
                            onClick={() => setDetailId(skill.id)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-medium text-primary bg-primary/10 rounded-lg hover:bg-primary/20 transition-colors"
                          >
                            <Eye className="w-3.5 h-3.5" />
                            详情
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </div>

      {detailSkill && <DetailModal skill={detailSkill} onClose={() => setDetailId(null)} />}
    </div>
  )
}
