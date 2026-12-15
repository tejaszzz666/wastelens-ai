import { ArrowRight, BadgeCheck, Boxes, Camera, CircleDot, Leaf, Recycle, ScanLine, ShieldCheck, Sparkles, Workflow } from 'lucide-react';
import './home.css';

type Props = { assessed:number; weight:number; reuse:number; onLive:()=>void; onNew:()=>void };

export function HomeLanding({ assessed, weight, reuse, onLive, onNew }: Props) {
  return <div className="site-home">
    <section className="site-hero">
      <div className="hero-copy">
        <div className="hero-kicker"><span className="pulse-dot"/> E-WASTE INTELLIGENCE PLATFORM</div>
        <h2>Turn discarded electronics into <em>clear decisions.</em></h2>
        <p className="hero-lede">WasteLens helps collection teams identify, assess, and route electronic waste with computer vision built for the real world — from the first camera frame to the final recovery path.</p>
        <div className="hero-actions"><button className="primary" onClick={onLive}><Camera size={18}/> Open live monitoring <ArrowRight size={16}/></button><button className="secondary" onClick={onNew}>Start an assessment</button></div>
        <div className="hero-proof"><span><ShieldCheck size={15}/> Local-first inference</span><span><BadgeCheck size={15}/> Human confirmation</span><span><CircleDot size={12}/> Traceable records</span></div>
      </div>
      <div className="hero-console"><div className="console-glow"/><div className="console-top"><span><span className="pulse-dot"/> LIVE SYSTEM</span><small>WL / 01</small></div><div className="console-visual"><div className="console-grid"/><div className="console-orbit orbit-a"/><div className="console-orbit orbit-b"/><div className="console-core"><Leaf size={40}/><b>W<span>L</span></b></div><div className="console-tag tag-a"><ScanLine size={14}/> OBJECT DETECTION</div><div className="console-tag tag-b"><Recycle size={14}/> RECOVERY PATH</div></div><div className="console-foot"><span>CAMERA READY</span><b>98.4%</b><small>MODEL SIGNAL</small></div></div>
    </section>
    <section className="impact-strip"><div><strong>{assessed}</strong><span>assessments recorded</span></div><div><strong>{weight.toFixed(1)}<small> kg</small></strong><span>material tracked</span></div><div><strong>{reuse}</strong><span>reuse pathways</span></div><div className="impact-note"><Sparkles size={19}/><span>Designed to keep people in the decision loop.</span></div></section>
    <section className="story-section"><div className="section-heading"><p className="eyebrow">WHY WASTELENS</p><h3>The missing layer between a camera and a better outcome.</h3><p>Electronic waste is not just a pile of objects. It is a stream of recoverable value, hazardous materials, and decisions that need context. WasteLens makes that context visible.</p></div><div className="story-cards"><article><span className="story-icon green"><Camera size={20}/></span><b>See clearly</b><p>Live detection puts a readable label around the objects entering your workflow.</p></article><article><span className="story-icon amber"><Workflow size={20}/></span><b>Decide confidently</b><p>Capture evidence, review the model signal, and confirm the category before recording.</p></article><article><span className="story-icon blue"><Boxes size={20}/></span><b>Build intelligence</b><p>Turn every confirmed assessment into a better operational record for your team.</p></article></div></section>
    <section className="workflow-section"><div className="workflow-heading"><p className="eyebrow">ONE CONTINUOUS WORKFLOW</p><h3>From first sight to next action.</h3></div><div className="workflow-steps"><div><span>01</span><b>Detect</b><p>Point a camera at the waste stream and let the vision layer surface what matters.</p></div><div><span>02</span><b>Review</b><p>Capture only important items, inspect the label, and correct it when needed.</p></div><div><span>03</span><b>Route</b><p>Record condition and context to guide reuse, recovery, or safe handling.</p></div></div></section>
    <section className="closing-cta"><div><p className="eyebrow">READY WHEN YOU ARE</p><h3>Make the next item count.</h3><p>Start with a live camera or create a structured assessment manually.</p></div><button className="primary" onClick={onLive}>Enter live workspace <ArrowRight size={17}/></button></section>
  </div>;
}
