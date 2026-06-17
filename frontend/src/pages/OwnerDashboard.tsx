import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { 
  Users, CheckCircle2, XCircle, Clock, 
  Briefcase, TrendingUp, AlertCircle, Sparkles 
} from 'lucide-react'
import { 
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer 
} from 'recharts'
import api from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'

// Dummy chart data for UI
const data = [
  { name: 'Mon', attendance: 40, tasks: 24 },
  { name: 'Tue', attendance: 30, tasks: 13 },
  { name: 'Wed', attendance: 20, tasks: 98 },
  { name: 'Thu', attendance: 27, tasks: 39 },
  { name: 'Fri', attendance: 18, tasks: 48 },
  { name: 'Sat', attendance: 23, tasks: 38 },
  { name: 'Sun', attendance: 34, tasks: 43 },
]

export default function OwnerDashboard() {
  const { data: stats, isLoading, error } = useQuery({
    queryKey: ['dashboardStats'],
    queryFn: async () => {
      const res = await api.get('/dashboard/stats/')
      return res.data
    }
  })

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map(i => <Skeleton key={i} className="h-32 rounded-xl bg-surface/50" />)}
        </div>
        <Skeleton className="h-[400px] rounded-xl bg-surface/50" />
      </div>
    )
  }

  if (error) {
    return (
      <Card className="border-danger/20 bg-danger/5">
        <CardContent className="flex items-center gap-2 p-6 text-danger">
          <AlertCircle />
          <p>Failed to load dashboard data.</p>
        </CardContent>
      </Card>
    )
  }

  const kpis = [
    { title: 'Total Employees', value: stats.total_employees, icon: Users, color: 'text-primary', bg: 'bg-primary/10' },
    { title: 'Present Today', value: stats.attendance.present, icon: CheckCircle2, color: 'text-success', bg: 'bg-success/10' },
    { title: 'Absent / Leave', value: stats.attendance.absent + stats.attendance.leave, icon: XCircle, color: 'text-danger', bg: 'bg-danger/10' },
    { title: 'Late Arrivals', value: stats.attendance.late, icon: Clock, color: 'text-warning', bg: 'bg-warning/10' },
  ]

  return (
    <div className="space-y-6">
      
      {/* Hero Welcome & AI Insight */}
      <div className="grid gap-6 md:grid-cols-3">
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="col-span-2 relative overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br from-surface to-background p-8 shadow-2xl shadow-primary/5"
        >
          <div className="relative z-10">
            <h1 className="text-3xl font-bold tracking-tight mb-2">Welcome to WorkTracker</h1>
            <p className="text-muted-foreground mb-6 max-w-lg">
              Here is what's happening with your team today. Your completion rate is trending upwards by 12%.
            </p>
            <div className="flex gap-4">
              <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 text-primary text-sm font-medium">
                <TrendingUp className="w-4 h-4" /> +12% Productivity
              </div>
              <div className="flex items-center gap-2 px-4 py-2 rounded-full bg-accent/10 text-accent text-sm font-medium">
                <Briefcase className="w-4 h-4" /> {stats.tasks.pending} Pending Tasks
              </div>
            </div>
          </div>
          {/* Abstract background shapes */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-primary/20 rounded-full blur-[80px] -z-10 translate-x-1/2 -translate-y-1/2" />
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <Card className="h-full border-accent/20 bg-gradient-to-br from-surface to-surface/50 overflow-hidden relative">
            <div className="absolute top-0 right-0 w-full h-full bg-accent/5 rounded-full blur-[40px] -z-10 translate-x-1/2 -translate-y-1/2" />
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-accent">
                <Sparkles className="w-5 h-5" /> AI Daily Insight
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-relaxed text-muted-foreground">
                {stats.ai_summary || "Everything looks good today! No major anomalies detected in attendance or task completion."}
              </p>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {kpis.map((kpi, index) => (
          <motion.div
            key={kpi.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 * index }}
            whileHover={{ y: -5 }}
            className="group"
          >
            <Card className="border-white/5 bg-surface/50 backdrop-blur-sm transition-all hover:border-white/10 hover:shadow-lg hover:bg-surface">
              <CardContent className="p-6 flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground mb-1">{kpi.title}</p>
                  <h3 className="text-3xl font-bold tracking-tight">{kpi.value}</h3>
                </div>
                <div className={`p-3 rounded-xl ${kpi.bg} transition-transform group-hover:scale-110`}>
                  <kpi.icon className={`w-6 h-6 ${kpi.color}`} />
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-7">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="lg:col-span-4"
        >
          <Card className="h-full border-white/5 bg-surface/50 backdrop-blur-sm">
            <CardHeader>
              <CardTitle>Attendance & Productivity Trend</CardTitle>
              <CardDescription>Performance metrics over the last 7 days</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-[300px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorAttendance" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#3B82F6" stopOpacity={0}/>
                      </linearGradient>
                      <linearGradient id="colorTasks" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#06B6D4" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#06B6D4" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" vertical={false} />
                    <XAxis dataKey="name" stroke="#ffffff50" axisLine={false} tickLine={false} dy={10} />
                    <YAxis stroke="#ffffff50" axisLine={false} tickLine={false} dx={-10} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: '#0F172A', border: '1px solid #ffffff10', borderRadius: '8px' }}
                      itemStyle={{ color: '#fff' }}
                    />
                    <Area type="monotone" dataKey="attendance" stroke="#3B82F6" strokeWidth={2} fillOpacity={1} fill="url(#colorAttendance)" />
                    <Area type="monotone" dataKey="tasks" stroke="#06B6D4" strokeWidth={2} fillOpacity={1} fill="url(#colorTasks)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Recent Tasks List */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="lg:col-span-3"
        >
          <Card className="h-full border-white/5 bg-surface/50 backdrop-blur-sm">
            <CardHeader>
              <CardTitle>Recent Activity</CardTitle>
              <CardDescription>Latest task updates</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="flex items-center gap-4 p-3 rounded-lg hover:bg-white/5 transition-colors cursor-pointer border border-transparent hover:border-white/5">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary/50 to-accent/50 flex items-center justify-center shrink-0">
                      <span className="text-sm font-semibold">T{i}</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">Update Marketing Campaign</p>
                      <p className="text-xs text-muted-foreground truncate">Assigned to Sarah M.</p>
                    </div>
                    <div className="text-xs font-medium px-2 py-1 rounded bg-success/10 text-success">
                      Completed
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
      
    </div>
  )
}
