import { useEffect, useMemo, useState } from 'react';
import { Activity, BarChart3, Bell, Download, FileText, LayoutDashboard, Megaphone, MessageSquare, Search, Settings, ShieldCheck, UserCheck, UsersRound } from 'lucide-react';
import { SocialLogo } from './SocialLogo';
import { useAuth } from '../auth/AuthContext';

type DashboardReport = {
  summary: { empleados: number; publicaciones: number; conexiones: number; mensajes: number };
  departments: Array<{ nombre: string; empleados: number }>;
  weekly: Array<{ dia: string; publicaciones: number }>;
  recent: Array<{ publicacion_id: number; tipo_publicacion: string; contenido: string; creado_en: string; autor: string }>;
  matching: Array<{ estado: string; total: number }>;
  generatedAt: string;
};

export function AdminScreen() {
  const { profile, session } = useAuth();
  const [report, setReport] = useState<DashboardReport | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const displayName = profile ? `${profile.nombre} ${profile.apellido}`.trim() : 'Administrador';
  const initials = displayName.split(' ').map((value) => value[0]).join('').slice(0, 2).toUpperCase();

  useEffect(() => {
    if (!session?.access_token) return;
    const controller = new AbortController();
    setLoading(true);
    fetch('/api/reports/dashboard', {
      headers: { Authorization: `Bearer ${session.access_token}` },
      signal: controller.signal,
    }).then(async (response) => {
      const body = await response.json();
      if (!response.ok) throw new Error(body.error || 'No fue posible consultar los reportes.');
      setReport(body);
      setError('');
    }).catch((reason) => {
      if (reason.name !== 'AbortError') setError(reason.message);
    }).finally(() => setLoading(false));
    return () => controller.abort();
  }, [session?.access_token]);

  const maxDepartment = useMemo(() => Math.max(1, ...(report?.departments.map((item) => item.empleados) || [1])), [report]);
  const maxWeekly = useMemo(() => Math.max(1, ...(report?.weekly.map((item) => item.publicaciones) || [1])), [report]);

  const exportReport = () => {
    if (!report) return;
    const lines = [
      ['Indicador', 'Valor'],
      ['Empleados', report.summary.empleados],
      ['Publicaciones', report.summary.publicaciones],
      ['Conexiones', report.summary.conexiones],
      ['Mensajes', report.summary.mensajes],
      [],
      ['Departamento', 'Empleados'],
      ...report.departments.map((item) => [item.nombre, item.empleados]),
    ];
    const csv = lines.map((row) => row.map((cell) => `"${String(cell ?? '').replaceAll('"', '""')}"`).join(',')).join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `reporte-nexo-${new Date().toISOString().slice(0, 10)}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const metrics = report ? [
    ['Empleados activos', report.summary.empleados, UsersRound, 'purple'],
    ['Conexiones confirmadas', report.summary.conexiones, UserCheck, 'coral'],
    ['Publicaciones', report.summary.publicaciones, FileText, 'blue'],
    ['Mensajes enviados', report.summary.mensajes, Activity, 'green'],
  ] as const : [];

  return <div className="admin-shell">
    <aside className="admin-nav">
      <SocialLogo compact />
      <div className="admin-company"><span>NX</span><div><strong>Nexo Corporativo</strong><small>Panel cloud</small></div></div>
      <small className="nav-label">GENERAL</small>
      <nav>
        <button className="active"><LayoutDashboard /> Reportes</button>
        <button><UsersRound /> Empleados</button>
        <button><Megaphone /> Comunicados</button>
        <button><MessageSquare /> Publicaciones</button>
        <button><BarChart3 /> Analítica</button>
      </nav>
      <small className="nav-label">ADMINISTRACIÓN</small>
      <nav><button><ShieldCheck /> Roles y permisos</button><button><Settings /> Configuración</button></nav>
      <div className="admin-user"><span>{initials}</span><div><strong>{displayName}</strong><small>{profile?.rol}</small></div></div>
    </aside>

    <main className="admin-main">
      <header className="admin-top"><div className="admin-search"><Search /><input readOnly value="Datos en tiempo real desde Supabase" /></div><div><button className="icon-button"><Bell /></button><span>{report ? `Actualizado ${new Date(report.generatedAt).toLocaleString()}` : 'Consultando…'}</span></div></header>
      <div className="admin-content">
        <div className="admin-heading"><div><span className="eyebrow">PANEL CORPORATIVO EN LA NUBE</span><h1>Bienvenido, {displayName}</h1><p>Los indicadores se consultan desde PostgreSQL mediante la API autenticada.</p></div><button className="primary-button" onClick={exportReport} disabled={!report}><Download /> Exportar CSV</button></div>
        {loading && <div className="success-toast">Consultando reportes en Supabase…</div>}
        {error && <div className="form-error" role="alert">{error}</div>}

        <section className="metric-grid">{metrics.map(([label, value, Icon, color]) => <article className="metric-card" key={label}><span className={`metric-icon ${color}`}><Icon /></span><div className="metric-label">{label}</div><strong>{value}</strong><small>Dato real de la base cloud</small></article>)}</section>

        <section className="analytics-grid">
          <article className="departments-card"><div className="card-heading"><div><h3>1. Empleados por departamento</h3><p>Distribución organizacional actual</p></div></div>{report?.departments.map((item) => <div className="department-row" key={item.nombre}><div><span>{item.nombre}</span><b>{item.empleados}</b></div><i><em className="purple" style={{ width: `${item.empleados / maxDepartment * 100}%` }} /></i></div>)}</article>
          <article className="departments-card"><div className="card-heading"><div><h3>2. Publicaciones de los últimos 7 días</h3><p>Histórico diario</p></div></div>{report?.weekly.map((item) => <div className="department-row" key={item.dia}><div><span>{new Date(`${item.dia}T12:00:00`).toLocaleDateString('es-MX', { weekday: 'short', day: 'numeric' })}</span><b>{item.publicaciones}</b></div><i><em className="coral" style={{ width: `${item.publicaciones / maxWeekly * 100}%` }} /></i></div>)}</article>
        </section>

        <section className="admin-bottom">
          <article className="activity-card"><div className="card-heading"><div><h3>3. Historial de publicaciones</h3><p>Actividad reciente y autores</p></div></div>{report?.recent.map((item) => <div className="activity-row" key={item.publicacion_id}><span>✎</span><div><strong>{item.autor}</strong><p>{item.contenido}</p></div><small>{new Date(item.creado_en).toLocaleDateString('es-MX')}</small></div>)}</article>
          <article className="quick-card"><div className="card-heading"><div><h3>4. Estados de matching</h3><p>Estadística de conexiones</p></div></div>{report?.matching.length ? report.matching.map((item) => <button key={item.estado}><span className="purple"><UserCheck /></span><div><strong>{item.estado}</strong><small>{item.total} interacciones</small></div></button>) : <p>Sin interacciones registradas todavía.</p>}<div className="card-heading"><div><h3>5. Exportación</h3><p>Descarga CSV generada desde datos cloud.</p></div></div></article>
        </section>
      </div>
    </main>
  </div>;
}
