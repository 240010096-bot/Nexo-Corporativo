import { createContext, ReactNode, useContext, useEffect, useMemo, useState } from 'react';
import type { Session, User } from '@supabase/supabase-js';
import { isSupabaseConfigured, supabase } from '../../lib/supabase';

export type AppRole = 'EMPLEADO' | 'ADMIN_RRHH';
export type EmployeeProfile = {
  empleado_id: string;
  nombre: string;
  apellido: string;
  puesto: string;
  rol: AppRole;
  departamento_id: number;
  foto_url: string | null;
  habilidades: string[];
  ubicacion: string | null;
  modalidad_trabajo: 'PRESENCIAL' | 'HIBRIDO' | 'REMOTO' | null;
  fecha_ingreso: string | null;
  contacto_corporativo: string | null;
};

type AuthContextValue = {
  user: User | null;
  session: Session | null;
  profile: EmployeeProfile | null;
  loading: boolean;
  configured: boolean;
  refreshProfile: () => Promise<void>;
  signOut: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfile] = useState<EmployeeProfile | null>(null);
  const [loading, setLoading] = useState(true);

  const loadProfile = async (accessToken?: string) => {
    if (!accessToken) { setProfile(null); return; }
    const response = await fetch('/api/profile', {
      headers: { Authorization: `Bearer ${accessToken}` },
    });
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(body.error || 'No fue posible recuperar el perfil.');
    setProfile(body as EmployeeProfile);
  };

  useEffect(() => {
    if (!supabase) { setLoading(false); return; }
    let mounted = true;
    supabase.auth.getSession().then(async ({ data }) => {
      if (!mounted) return;
      setSession(data.session);
      try { await loadProfile(data.session?.access_token); } catch { setProfile(null); }
      if (mounted) setLoading(false);
    });
    const { data: listener } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setLoading(true);
      setSession(nextSession);
      window.setTimeout(() => void loadProfile(nextSession?.access_token).finally(() => setLoading(false)), 0);
    });
    return () => { mounted = false; listener.subscription.unsubscribe(); };
  }, []);

  const value = useMemo<AuthContextValue>(() => ({
    user: session?.user ?? null,
    session,
    profile,
    loading,
    configured: isSupabaseConfigured,
    refreshProfile: () => loadProfile(session?.access_token),
    signOut: async () => { if (supabase) await supabase.auth.signOut(); setSession(null); setProfile(null); },
  }), [session, profile, loading]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error('useAuth debe utilizarse dentro de AuthProvider.');
  return value;
}
