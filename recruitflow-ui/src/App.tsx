import { Routes, Route } from 'react-router-dom';
import { Sidebar } from './components/Sidebar';
import { Toasts } from './components/Toast';
import { useToast } from './hooks/useToast';
import { DashboardPage } from './pages/DashboardPage';
import { UploadPage } from './pages/UploadPage';
import { CandidatesPage } from './pages/CandidatesPage';
import { CandidateProfilePage } from './pages/CandidateProfilePage';

function App() {
  const { toasts } = useToast();

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 overflow-auto">
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/candidates" element={<CandidatesPage />} />
          <Route path="/candidates/:id" element={<CandidateProfilePage />} />
        </Routes>
      </div>
      <Toasts toasts={toasts} />
    </div>
  );
}

export default App;
