import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import ChatPage from './pages/ChatPage'
import AgentsPage from './pages/AgentsPage'
import SchedulerPage from './pages/SchedulerPage'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<ChatPage />} />
          <Route path="agents" element={<AgentsPage />} />
          <Route path="scheduler" element={<SchedulerPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
