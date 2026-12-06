import { useState } from "react";
import { signInWithEmailAndPassword, signInWithPopup, sendPasswordResetEmail } from "firebase/auth";
import { Eye, EyeOff, ArrowRight } from "lucide-react";
import { auth, googleProvider } from "../firebase";
import AuthLayout from "./AuthLayout";
import { authError } from "./authErrors";
import "./Login.css";

export default function Login({ onSwitchToSignup }) {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [visible, setVisible] = useState(false);
    const [busy, setBusy] = useState("");
    const [error, setError] = useState("");
    const [notice, setNotice] = useState("");
    async function run(action, fn) {
        if (busy) return;
        setBusy(action); setError(""); setNotice("");
        try { await fn(); } catch (err) { setError(authError(err)); }
        finally { setBusy(""); }
    }
    function reset() {
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) { setNotice(""); setError("Enter your email address first."); return; }
        run("reset", async () => {
            try { await sendPasswordResetEmail(auth, email.trim()); }
            catch (err) { if (err.code !== "auth/user-not-found") throw err; }
            setNotice("If an account exists for this email, a password reset message will be sent.");
        });
    }
    return <AuthLayout title="Welcome back" subtitle="Sign in to continue your learning journey.">
        <form className="auth-form" onSubmit={e => { e.preventDefault(); run("login", () => signInWithEmailAndPassword(auth, email.trim(), password)); }}>
            <label htmlFor="login-email">Email address</label><input id="login-email" type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com" disabled={!!busy}/>
            <label htmlFor="login-password">Password</label><div className="auth-password"><input id="login-password" type={visible?"text":"password"} autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter password" disabled={!!busy}/><button type="button" aria-label={visible?"Hide password":"Show password"} onClick={()=>setVisible(v=>!v)}>{visible?<EyeOff size={19}/>:<Eye size={19}/>}</button></div>
            <button type="button" className="auth-text-button auth-forgot" disabled={!!busy} onClick={reset}>{busy==="reset"?"Sending…":"Forgot password?"}</button>
            {error && <p className="auth-error" role="alert">{error}</p>}{notice && <p className="auth-notice" role="status">{notice}</p>}
            <button className="auth-primary" disabled={!!busy}>{busy==="login"?"Signing in…":"Sign in"}<ArrowRight size={18}/></button>
        </form>
        <div className="auth-divider">or continue with</div>
        <button type="button" className="auth-google" disabled={!!busy} onClick={()=>run("google",()=>signInWithPopup(auth,googleProvider))}><span aria-hidden="true">G</span>{busy==="google"?"Connecting…":"Google"}</button>
        <p className="auth-switch">New to TED AI? <button type="button" className="auth-text-button" disabled={!!busy} onClick={onSwitchToSignup}>Create an account</button></p>
    </AuthLayout>;
}
