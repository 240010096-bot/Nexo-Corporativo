import { Sparkles } from 'lucide-react';
export function SocialLogo({ compact = false }: { compact?: boolean }) {
  return <div className="brand-lockup"><span className="brand-mark"><Sparkles size={compact ? 18 : 23} /></span><span className={compact ? 'brand-name small' : 'brand-name'}>nexo</span></div>;
}
