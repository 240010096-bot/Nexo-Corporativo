import { ReactNode } from 'react';
import { Navigate } from 'react-router';
import { useAuth } from './AuthContext';

export function ProtectedRoute({ children, admin = false }: { children: ReactNode; admin?: boolean }) {
  const { user, profile, loading, configured, signOut } = useAuth();
  if (loading) return <div className="auth-loading"><span>✦</span><p>Validando sesión…</p></div>;
  if (!configured || !user) return <Navigate to="/" replace />;
  if (admin && profile?.rol !== 'ADMIN_RRHH') return <Navigate to="/app" replace />;
  return <><button className="session-logout" onClick={() => void signOut()} aria-label="Cerrar sesión">Salir</button>{children}</>;
}
