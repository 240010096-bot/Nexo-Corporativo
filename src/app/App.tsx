import { BrowserRouter, Navigate, Route, Routes } from 'react-router';
import { LoginScreen } from './social/LoginScreen';
import { EmployeeScreen } from './social/EmployeeScreen';
import { AdminScreen } from './social/AdminScreen';
import { AuthProvider } from './auth/AuthContext';
import { ProtectedRoute } from './auth/ProtectedRoute';
import './social/social.css';
import './social/admin.css';

export default function App() {
  return <BrowserRouter><AuthProvider><Routes>
    <Route path="/" element={<LoginScreen />} />
    <Route path="/app" element={<ProtectedRoute><EmployeeScreen /></ProtectedRoute>} />
    <Route path="/admin" element={<ProtectedRoute admin><AdminScreen /></ProtectedRoute>} />
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes></AuthProvider></BrowserRouter>;
}
