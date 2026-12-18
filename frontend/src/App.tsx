import { FormEvent, useState } from 'react';
import { Button, Card, Compartments, Status } from './design-system';
import './app.css';

type Route = 'home'|'about'|'products'|'technology'|'how-it-works'|'applications'|'contact'|'faq'|'privacy'|'terms';
const routes: Array<{id: Route; label: string}> = [
  { id: 'home', label: 'Home' }, { id: 'about', label: 'About' }, { id: 'products', label: 'Products' },
  { id: 'technology', label: 'Technology' }, { id: 'how-it-works', label: 'How It Works' },
  { id: 'applications', label: 'Applications' }, { id: 'contact', label: 'Contact' }, { id: 'faq', label: 'FAQ' },
];
function routeFromHash(): Route { const value = window.location.hash.slice(1) as Route; return routes.some((r) => r.id === value) || value === 'privacy' || value === 'terms' ? value : 'home'; }

function ContactForm() {
  const [submitted, setSubmitted] = useState(false); const [error, setError] = useState('');
  function submit(event: FormEvent<HTMLFormElement>) { event.preventDefault(); setError(''); const form = new FormData(event.currentTarget); if (!form.get('name') || !form.get('email') || !form.get('message')) { setError('Please complete your name, email and message.'); return; } setSubmitted(true); }
  return <Card title="Request information"><p className="kb-muted">[PLACEHOLDER COPY] Contact delivery is not configured yet; this form validates locally and does not send data.</p>{submitted ? <div role="status" className="kb-feedback kb-success">Your inquiry is ready, but no delivery service is configured. Please contact the project owner directly.</div> : <form onSubmit={submit} noValidate><label>Name<input name="name" required /></label><label>Email<input name="email" type="email" required /></label><label>Message<textarea name="message" rows={5} required /></label>{error && <div role="alert" className="kb-feedback kb-error">{error}</div>}<Button type="submit">Validate inquiry</Button></form>}</Card>;
}

function Page({ page }: { page: Route }) {
  if (page === 'contact') return <section className="kb-section"><p className="eyebrow">CONTACT</p><h1>Start a conversation.</h1><ContactForm /></section>;
  if (page === 'privacy' || page === 'terms') return <section className="kb-section"><p className="eyebrow">{page.toUpperCase()}</p><h1>{page === 'privacy' ? 'Privacy Policy' : 'Terms'}</h1><p>[PLACEHOLDER COPY] Final legal text must reflect the actual data collection, storage, processing and service terms before publication.</p></section>;
  const titles: Record<string, [string,string]> = { about: ['About Smart Bin','A project exploring accountable, technology-assisted waste sorting.'], products: ['Products','Smart Bin is currently a software simulation and prototype-stage project.'], technology: ['Technology','Software, classification and hardware interfaces are being developed incrementally.'], 'how-it-works': ['How It Works','A classification result is evaluated by safety and confidence rules before a simulated operation.'], applications: ['Applications','Potential applications will be validated through prototypes and field evidence.'], faq: ['Frequently asked questions','What is production-ready today? The simulation software foundation; physical hardware and production AI remain unverified.'] };
  const [title, intro] = titles[page] || ['Smarter waste systems for a cleaner future.','[PLACEHOLDER COPY] Replace with approved Smart Bin positioning and verified capabilities.'];
  return <><section className="kb-hero"><div><p className="eyebrow">SMART BIN / {page.toUpperCase()}</p><h1>{title}</h1><p>{intro}</p>{page === 'home' && <Button onClick={() => { window.location.hash = 'products'; }}>Explore the platform</Button>}</div></section><section className="kb-section"><div className="kb-grid"><Card title="Verified scope"><p>Simulation and software behavior are documented. No physical actuator, sensor, deployment or product-performance claim is made here.</p><Status label="SIMULATION MODE" state="simulated" /></Card><Card title="Four-compartment model"><Compartments /></Card></div></section></>;
}

export default function App() { const [page, setPage] = useState<Route>(routeFromHash()); const navigate = (id: Route) => { window.location.hash = id; setPage(id); }; window.onhashchange = () => setPage(routeFromHash()); return <><header className="kb-nav"><a className="kb-brand" href="#home" onClick={() => navigate('home')}>SMART BIN</a><button className="kb-menu" aria-label="Open navigation" onClick={() => document.body.classList.toggle('kb-menu-open')}>☰</button><nav aria-label="Primary">{routes.slice(0, 6).map((item) => <a className={page === item.id ? 'active' : ''} key={item.id} href={`#${item.id}`} onClick={() => navigate(item.id)}>{item.label}</a>)}</nav><Button variant="secondary" onClick={() => navigate('contact')}>Request information</Button></header><main><Page page={page} /></main><footer><div><strong>SMART BIN</strong><p>[PLACEHOLDER COPY] Responsible sorting technology, transparently documented.</p></div><nav aria-label="Legal"><a href="#privacy" onClick={() => navigate('privacy')}>Privacy Policy</a><a href="#terms" onClick={() => navigate('terms')}>Terms</a></nav></footer></>; }
