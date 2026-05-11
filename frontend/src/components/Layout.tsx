import { useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  Upload,
  FileText,
  Share2,
  Lightbulb,
  BookOpen,
  Menu,
  X,
  ChevronRight,
  User,
} from 'lucide-react'
import { cn } from '../lib/utils'

const navItems = [
  { path: '/upload', label: '文件上传', icon: Upload },
  { path: '/transcripts', label: '录音稿', icon: FileText },
  { path: '/social-media', label: '社媒内容', icon: Share2 },
  { path: '/skills', label: 'Skill 库', icon: Lightbulb },
  { path: '/courses', label: '课程体系', icon: BookOpen },
]

function Breadcrumb() {
  const { pathname } = useLocation()
  const segments = pathname.split('/').filter(Boolean)
  const labels: Record<string, string> = {
    upload: '文件上传',
    transcripts: '录音稿',
    'social-media': '社媒内容',
    skills: 'Skill 库',
    courses: '课程体系',
  }

  return (
    <nav className="flex items-center gap-1 text-sm text-text-secondary">
      <span className="text-text-muted">首页</span>
      {segments.map((seg, i) => (
        <span key={i} className="flex items-center gap-1">
          <ChevronRight className="w-4 h-4" />
          <span className={i === segments.length - 1 ? 'text-text font-medium' : ''}>
            {labels[seg] || seg}
          </span>
        </span>
      ))}
    </nav>
  )
}

export default function Layout({ children }: { children: React.ReactNode }) {
  const [mobileOpen, setMobileOpen] = useState(false)

  return (
    <div className="flex min-h-screen">
      {/* Sidebar - desktop */}
      <aside className="hidden lg:flex flex-col w-64 bg-sidebar text-white fixed h-screen z-20">
        <div className="p-6 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
            <FileText className="w-5 h-5 text-white" />
          </div>
          <h1 className="text-lg font-semibold tracking-tight">录音收益系统</h1>
        </div>
        <nav className="flex-1 px-3 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors',
                  isActive
                    ? 'bg-primary text-white font-medium'
                    : 'text-white/70 hover:bg-sidebar-hover hover:text-white'
                )
              }
            >
              <item.icon className="w-5 h-5" />
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center">
              <User className="w-4 h-4" />
            </div>
            <div className="text-sm">
              <div className="font-medium">管理员</div>
              <div className="text-white/50 text-xs">admin@example.com</div>
            </div>
          </div>
        </div>
      </aside>

      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-30 lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Sidebar - mobile */}
      <aside
        className={cn(
          'fixed inset-y-0 left-0 w-64 bg-sidebar text-white z-40 transform transition-transform lg:hidden',
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        )}
      >
        <div className="p-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
              <FileText className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-lg font-semibold">录音收益系统</h1>
          </div>
          <button onClick={() => setMobileOpen(false)}>
            <X className="w-6 h-6" />
          </button>
        </div>
        <nav className="px-3 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors',
                  isActive
                    ? 'bg-primary text-white font-medium'
                    : 'text-white/70 hover:bg-sidebar-hover hover:text-white'
                )
              }
            >
              <item.icon className="w-5 h-5" />
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <div className="flex-1 lg:ml-64 flex flex-col min-h-screen">
        <header className="sticky top-0 z-10 bg-card/80 backdrop-blur border-b border-border px-4 sm:px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              className="lg:hidden p-2 -ml-2 rounded-lg hover:bg-bg"
              onClick={() => setMobileOpen(true)}
            >
              <Menu className="w-5 h-5 text-text" />
            </button>
            <Breadcrumb />
          </div>
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center lg:hidden">
              <User className="w-4 h-4 text-primary" />
            </div>
          </div>
        </header>
        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  )
}
