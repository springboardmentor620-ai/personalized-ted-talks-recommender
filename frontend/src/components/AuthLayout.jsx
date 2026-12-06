import { Brain, Compass, Route, Sparkles } from "lucide-react";
import "./AuthLayout.css";

export default function AuthLayout({ title, subtitle, children }) {
    return <main className="auth-screen"><div className="auth-shell">
        <section className="auth-brand-panel">
            <div className="auth-wordmark"><span><Brain size={25}/></span> TED <b>AI</b></div>
            <div className="auth-brand-copy"><p className="auth-kicker">YOUR PERSONAL LEARNING SPACE</p>
                <h1>Ideas that move you <em>forward.</em></h1>
                <p>Discover TED Talks and build a learning journey around your interests.</p>
            </div>
            <div className="auth-benefits">
                <div><Compass size={20}/><span>Intelligent TED Talk discovery</span></div>
                <div><Route size={20}/><span>Personalized learning roadmaps</span></div>
                <div><Sparkles size={20}/><span>AI-powered learning assistance</span></div>
            </div>
            <small>TED AI · Learning platform</small>
        </section>
        <section className="auth-form-panel"><div className="auth-form-inner"><p className="auth-kicker">LET'S KEEP LEARNING</p><h2>{title}</h2><p className="auth-subtitle">{subtitle}</p>{children}</div></section>
    </div></main>;
}
