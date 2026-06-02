import { Navigate, Route, Routes } from 'react-router-dom'

import Layout from './components/Layout'
import DashboardPage from './pages/DashboardPage'
import FallHistoryPage from './pages/FallHistoryPage'
import LiveMonitoringPage from './pages/LiveMonitoringPage'
import SystemStatusPage from './pages/SystemStatusPage'

const App = () => {
  return (
    <Layout>
      <Routes>
        <Route path='/' element={<Navigate to='/dashboard' replace />} />
        <Route path='/dashboard' element={<DashboardPage />} />
        <Route path='/live-monitoring' element={<LiveMonitoringPage />} />
        <Route path='/fall-history' element={<FallHistoryPage />} />
        <Route path='/system-status' element={<SystemStatusPage />} />
      </Routes>
    </Layout>
  )
}

export default App
