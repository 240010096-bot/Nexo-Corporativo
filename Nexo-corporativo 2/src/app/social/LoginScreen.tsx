import { FormEvent, useEffect, useState } from 'react';
import { ArrowRight, CheckCircle2, Eye, EyeOff, ShieldCheck, UsersRound } from 'lucide-react';
import { useNavigate } from 'react-router';
import { useAuth } from '../auth/AuthContext';
import { isCorporateEmail, supabase } from '../../lib/supabase';
import { SocialLogo } from './SocialLogo';

type Mode = 'login' | 'register';

function friendlyError(message: string) {
  const value = message.toLowerCase();
  if (value.includes('invalid login credentials')) return 'Correo o contraseña incorrectos.';
  if (value.includes('email not confirmed')) return 'Confirma tu correo desde el mensaje que enviamos antes de ingresar.';
  if (value.includes('user already registered')) return 'Este correo ya tiene una cuenta. Inicia sesión o recupera tu contraseña.';
  if (value.includes('password should be')) return 'La contraseña debe contener al menos 8 caracteres.';
  if (value.includes('rate limit')) return 'Demasiados intentos. Espera unos minutos y vuelve a intentarlo.';
  return message || 'No fue posible completar la operación.';
}

export function LoginScreen() {
  const navigate = useNavigate();
  const { user, profile, loading: authLoading, configured } = useAuth();
  const [mode, setMode] = useState<Mode>('login');
  const [email, setEmail] = useState(''); const [password, setPassword] = useState('');
  const [name, setName] = useState(''); const [lastName, setLastName] = useState('');
  const [show, setShow] = useState(false); const [error, setError] = useState('');
  const [notice, setNotice] = useState(''); const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!authLoading && user && profile) {
      navigate(profile.rol === 'ADMIN_RRHH' ? '/admin' : '/app', { replace: true });
    }
  }, [user, profile, authLoading, navigate]);

  const validate = () => {
    if (!email.trim() || !password) return 'Ingresa tu correo corporativo y contraseña.';
    if (!isCorporateEmail(email)) return 'Ingresa una dirección de correo válida.';
    if (password.length < 8) return 'La contraseña debe contener al menos 8 caracteres.';
    if (mode === 'register' && (!name.trim() || !lastName.trim())) return 'Ingresa tu nombre y apellido.';
    return '';
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault(); setError(''); setNotice('');
    if (!configured || !supabase) return setError('Falta configurar la conexión pública con Supabase.');
    const validation = validate(); if (validation) return setError(validation);
    setLoading(true);
    try {
      if (mode === 'login') {
        const { data, error: signInError } = await supabase.auth.signInWithPassword({ email: email.trim().toLowerCase(), password });
        if (signInError) throw signInError;
        if (!data.user) throw new Error('No fue posible validar la cuenta.');
      } else {
        const { data, error: signUpError } = await supabase.auth.signUp({
          email: email.trim().toLowerCase(), password,
          options: { data: { nombre: name.trim(), apellido: lastName.trim() } },
        });
        if (signUpError) throw signUpError;
        if (!data.session) {
          setNotice('Cuenta creada. Revisa tu correo corporativo y confirma el enlace antes de iniciar sesión.');
          setMode('login'); setPassword('');
        }
      }
    } catch (e) { setError(friendlyError(e instanceof Error ? e.message : 'Error inesperado.')); }
    finally { setLoading(false); }
  };

  const recoverPassword = async () => {
    setError(''); setNotice('');
    if (!supabase || !configured) return setError('Falta configurar Supabase.');
    if (!isCorporateEmail(email)) return setError('Escribe primero una dirección de correo válida.');
    setLoading(true);
    const { error: resetError } = await supabase.auth.resetPasswordForEmail(email.trim().toLowerCase(), { redirectTo: `${window.location.origin}/` });
    setLoading(false);
    if (resetError) setError(friendlyError(resetError.message)); else setNotice('Te enviamos un enlace seguro para restablecer tu contraseña.');
  };

  return <main className="login-page">
    <section className="login-hero"><div className="hero-orb one"/><div className="hero-orb two"/><div className="login-hero-content"><SocialLogo/><div className="hero-copy"><span className="eyebrow light">TU EMPRESA, MÁS CERCA</span><h1>Conecta con las personas<br/>que hacen posible todo.</h1><p>Descubre intereses en común, crea nuevas conexiones y mantente al día con lo que sucede en tu empresa.</p><div className="hero-points"><span><UsersRound/> Conecta más allá de tu área</span><span><CheckCircle2/> Comparte ideas y momentos</span><span><ShieldCheck/> Una comunidad privada y segura</span></div></div><p className="hero-foot">Nexo para empresas · Conversaciones que conectan</p></div></section>
    <section className="login-panel"><div className="mobile-brand"><SocialLogo compact/></div><form className="login-card" onSubmit={submit}><div className="login-heading"><span>✦</span><h2>{mode === 'login' ? 'Qué gusto verte' : 'Crea tu cuenta'}</h2><p>{mode === 'login' ? 'Ingresa a tu comunidad corporativa' : 'Regístrate con cualquier dirección de correo válida'}</p></div>
      <div className="auth-tabs"><button type="button" className={mode==='login'?'active':''} onClick={()=>{setMode('login');setError('');setNotice('')}}>Iniciar sesión</button><button type="button" className={mode==='register'?'active':''} onClick={()=>{setMode('register');setError('');setNotice('')}}>Crear cuenta</button></div>
      {!configured && <div className="config-warning"><strong>Configuración pendiente</strong><span>Agrega VITE_SUPABASE_ANON_KEY en el archivo .env.local.</span></div>}
      {mode==='register' && <div className="name-grid"><label>Nombre<input value={name} onChange={e=>setName(e.target.value)} autoComplete="given-name" placeholder="Andrea"/></label><label>Apellido<input value={lastName} onChange={e=>setLastName(e.target.value)} autoComplete="family-name" placeholder="Ramírez"/></label></div>}
      <label>Correo electrónico<input value={email} onChange={e=>{setEmail(e.target.value);setError('')}} type="email" autoComplete="email" placeholder="tu.nombre@dominio.com"/></label>
      <label>Contraseña<div className="password-field"><input value={password} onChange={e=>{setPassword(e.target.value);setError('')}} type={show?'text':'password'} autoComplete={mode==='login'?'current-password':'new-password'} placeholder="Mínimo 8 caracteres"/><button type="button" onClick={()=>setShow(!show)} aria-label={show?'Ocultar contraseña':'Mostrar contraseña'}>{show?<EyeOff/>:<Eye/>}</button></div></label>
      {mode==='login' && <div className="form-row"><label className="remember"><input type="checkbox" defaultChecked disabled/> <span>Mantener sesión</span></label><button type="button" className="link-button" onClick={recoverPassword}>¿Olvidaste tu contraseña?</button></div>}
      {error&&<div className="form-error" role="alert">{error}</div>}{notice&&<div className="form-notice" role="status">{notice}</div>}
      <button className="primary-button" type="submit" disabled={loading||authLoading}>{loading?'Procesando…':mode==='login'?'Entrar a Nexo':'Crear cuenta'} {!loading&&<ArrowRight/>}</button>
      <p className="access-help">Al continuar aceptas los Términos de uso y la Política de privacidad.</p>
    </form></section>
  </main>;
}
