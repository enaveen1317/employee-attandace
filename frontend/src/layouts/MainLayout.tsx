import { useState, useEffect } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Building2, LayoutDashboard, Users, CheckSquare, 
  Calendar, Bell, Search, LogOut, UserCircle,
  Command, ChevronLeft, ChevronRight
} from 'lucide-react'
import { useAuthStore } from '@/store/authStore'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { 
  DropdownMenu, DropdownMenuContent, DropdownMenuItem, 
  DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger 
} from '@/components/ui/dropdown-menu'

export default function MainLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()
  const location = useLocation()

  // Ctrl+K Global Search
  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (e.key === 'k' && (e.metaKey || e.ctrlKey)) {
        e.preventDefault()
        // Here we would open a Command Palette dialog
        console.log("Ctrl+K pressed")
      }
    }
    document.addEventListener('keydown', down)
    return () => document.removeEventListener('keydown', down)
  }, [])

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const navItems = [
    { icon: LayoutDashboard, label: 'Dashboard', path: '/' },
    { icon: CheckSquare, label: 'Tasks', path: '/tasks' },
    { icon: Calendar, label: 'Attendance', path: '/attendance' },
    { icon: Users, label: 'Employees', path: '/employees' },
  ]

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      
      {/* Floating Glass Sidebar */}
      <motion.aside 
        initial={false}
        animate={{ width: sidebarOpen ? 240 : 80 }}
        className="relative z-20 flex flex-col h-full m-4 border rounded-2xl bg-surface/50 backdrop-blur-xl border-white/10"
      >
        <div className="flex items-center justify-between p-4 mb-4">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="p-2 rounded-lg bg-primary/20 shrink-0">
              <Building2 className="w-6 h-6 text-primary" />
            </div>
            <AnimatePresence>
              {sidebarOpen && (
                <motion.span 
                  initial={{ opacity: 0, width: 0 }}
                  animate={{ opacity: 1, width: 'auto' }}
                  exit={{ opacity: 0, width: 0 }}
                  className="font-bold whitespace-nowrap"
                >
                  WorkTracker
                </motion.span>
              )}
            </AnimatePresence>
          </div>
        </div>

        <nav className="flex-1 px-3 space-y-2 overflow-y-auto">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path
            return (
              <button
                key={item.path}
                onClick={() => navigate(item.path)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200 group relative
                  ${isActive 
                    ? 'bg-primary/10 text-primary' 
                    : 'text-muted-foreground hover:bg-white/5 hover:text-foreground'}`}
              >
                <item.icon className={`w-5 h-5 shrink-0 ${isActive ? 'text-primary' : 'text-muted-foreground group-hover:text-foreground'}`} />
                
                <AnimatePresence>
                  {sidebarOpen && (
                    <motion.span 
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                      className="font-medium whitespace-nowrap"
                    >
                      {item.label}
                    </motion.span>
                  )}
                </AnimatePresence>

                {isActive && (
                  <motion.div 
                    layoutId="activeNav"
                    className="absolute left-0 w-1 h-8 rounded-r-full bg-primary"
                  />
                )}
              </button>
            )
          })}
        </nav>

        <div className="p-4 border-t border-white/10">
          <button 
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="flex items-center justify-center w-full p-2 transition-colors rounded-lg hover:bg-white/5 text-muted-foreground hover:text-foreground"
          >
            {sidebarOpen ? <ChevronLeft className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
        </div>
      </motion.aside>

      {/* Main Content Area */}
      <div className="flex flex-col flex-1 h-screen py-4 pr-4 overflow-hidden">
        
        {/* Sticky Topbar */}
        <header className="z-10 flex items-center justify-between px-6 py-3 mb-6 border rounded-2xl bg-surface/50 backdrop-blur-xl border-white/10 shrink-0">
          <div className="flex items-center gap-4">
            <div className="relative flex items-center hidden md:flex">
              <Search className="absolute w-4 h-4 left-3 text-muted-foreground" />
              <Input 
                placeholder="Search anything..." 
                className="pl-9 w-64 bg-background/50 border-white/10 h-10 rounded-full"
              />
              <div className="absolute right-3 flex items-center gap-1 border border-white/10 bg-surface px-1.5 py-0.5 rounded text-[10px] text-muted-foreground font-mono">
                <Command className="w-3 h-3" />
                <span>K</span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon" className="relative rounded-full text-muted-foreground hover:text-foreground">
              <Bell className="w-5 h-5" />
              <span className="absolute top-1.5 right-2 w-2 h-2 bg-primary rounded-full ring-2 ring-surface"></span>
            </Button>

            <DropdownMenu>
              <DropdownMenuTrigger>
                <Button variant="ghost" className="flex items-center gap-2 px-2 py-1.5 rounded-full hover:bg-white/5">
                  <div className="flex items-center justify-center w-8 h-8 font-semibold rounded-full bg-gradient-to-br from-primary to-accent text-primary-foreground">
                    {user?.first_name?.[0] || 'U'}
                  </div>
                  <div className="hidden text-left md:block">
                    <p className="text-sm font-medium leading-none">{user?.first_name} {user?.last_name}</p>
                    <p className="text-xs text-muted-foreground">{user?.role}</p>
                  </div>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56 bg-surface/90 backdrop-blur-xl border-white/10">
                <DropdownMenuLabel>My Account</DropdownMenuLabel>
                <DropdownMenuSeparator className="bg-white/10" />
                <DropdownMenuItem className="cursor-pointer focus:bg-white/5">
                  <UserCircle className="w-4 h-4 mr-2" />
                  Profile
                </DropdownMenuItem>
                <DropdownMenuItem className="cursor-pointer text-danger focus:bg-danger/10 focus:text-danger" onClick={handleLogout}>
                  <LogOut className="w-4 h-4 mr-2" />
                  Log out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </header>

        {/* Page Content with Transitions */}
        <main className="flex-1 overflow-x-hidden overflow-y-auto rounded-2xl">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
              className="h-full pb-8"
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </main>

      </div>
    </div>
  )
}
