import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useAuthStore } from './store/authStore'
import { Toaster } from 'sonner'
import MainLayout from './layouts/MainLayout'
import Login from './pages/Login'
import OwnerDashboard from './pages/OwnerDashboard'
// import EmployeeDashboard from './pages/EmployeeDashboard'
// import Tasks from './pages/Tasks'
// import Attendance from './pages/Attendance'

const queryClient = new QueryClient()

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          <Route path="/" element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
            <Route index element={<OwnerDashboard />} />
            {/* 
            <Route path="employee" element={<EmployeeDashboard />} />
            <Route path="tasks" element={<Tasks />} />
            <Route path="attendance" element={<Attendance />} />
            */}
          </Route>
        </Routes>
        <Toaster theme="dark" position="top-right" />
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App
