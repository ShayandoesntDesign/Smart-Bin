import type { ReactNode } from 'react';
import './components.css';

export function Button({ children, variant = 'primary', loading = false, disabled = false, type = 'button', onClick }: { children: ReactNode; variant?: 'primary'|'secondary'; loading?: boolean; disabled?: boolean; type?: 'button'|'submit'|'reset'; onClick?: () => void }) {
  return <button type={type} className={`kb-button kb-button-${variant}`} disabled={disabled || loading} onClick={onClick}>{loading ? 'Loading…' : children}</button>;
}
export function Card({ title, children }: { title?: string; children: ReactNode }) { return <section className="kb-card">{title && <h2>{title}</h2>}{children}</section>; }
export function Status({ label, state }: { label: string; state: 'online'|'warning'|'fault'|'simulated' }) { return <span className={`kb-status kb-status-${state}`}><span aria-hidden="true">●</span> {label}</span>; }
export function Compartments({ levels = [0, 0, 0, 0], simulated = true }: { levels?: number[]; simulated?: boolean }) { return <div aria-label="Four bin compartments" className="kb-compartments">{levels.slice(0, 4).map((level, index) => <div className="kb-compartment" key={index}><strong>{index + 1}</strong><span>{level}% full</span></div>)}{simulated && <Status label="SIMULATED" state="simulated" />}</div>; }
