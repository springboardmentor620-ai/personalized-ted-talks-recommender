import { useState } from "react";
import { createUserWithEmailAndPassword, updateProfile, signInWithPopup } from "firebase/auth";
import { Eye, EyeOff, ArrowRight } from "lucide-react";
import { auth, googleProvider } from "../firebase";
import AuthLayout from "./AuthLayout";
import { authError } from "./authErrors";
import "./Signup.css";

export default function Signup({ onSwitchToLogin }) {
    const [form,setForm]=useState({name:"",email:"",password:"",confirm:""});
    const [visible,setVisible]=useState(false);
    const [busy,setBusy]=useState("");
    const [error,setError]=useState("");
    const change=(key,value)=>setForm(old=>({...old,[key]:value}));
    async function signup(e) {
        e.preventDefault(); if (busy) return; setError("");
        if (!form.name.trim()) return setError("Enter your name.");
        if (form.password.length<6) return setError("Use at least 6 characters for your password.");
        if (form.password!==form.confirm) return setError("Passwords do not match.");
        setBusy("signup");
        try { const result=await createUserWithEmailAndPassword(auth,form.email.trim(),form.password); await updateProfile(result.user,{displayName:form.name.trim()}); }
        catch(err){setError(authError(err));} finally{setBusy("");}
    }
    async function google(){if(busy)return;setBusy("google");setError("");try{await signInWithPopup(auth,googleProvider);}catch(err){setError(authError(err));}finally{setBusy("");}}
    return <AuthLayout title="Create your account" subtitle="Start your personalized learning journey.">
        <form className="auth-form" onSubmit={signup}>
            <label htmlFor="signup-name">Full name</label><input id="signup-name" autoComplete="name" required maxLength={100} value={form.name} onChange={e=>change("name",e.target.value)} disabled={!!busy} placeholder="Your name"/>
            <label htmlFor="signup-email">Email address</label><input id="signup-email" type="email" autoComplete="email" required value={form.email} onChange={e=>change("email",e.target.value)} disabled={!!busy} placeholder="you@example.com"/>
            <label htmlFor="signup-password">Password</label><div className="auth-password"><input id="signup-password" type={visible?"text":"password"} autoComplete="new-password" required minLength={6} value={form.password} onChange={e=>change("password",e.target.value)} disabled={!!busy} placeholder="At least 6 characters"/><button type="button" aria-label={visible?"Hide passwords":"Show passwords"} onClick={()=>setVisible(v=>!v)}>{visible?<EyeOff size={19}/>:<Eye size={19}/>}</button></div>
            <label htmlFor="signup-confirm">Confirm password</label><input id="signup-confirm" type={visible?"text":"password"} autoComplete="new-password" required value={form.confirm} onChange={e=>change("confirm",e.target.value)} disabled={!!busy} placeholder="Repeat your password"/>
            {error&&<p role="alert" className="auth-error">{error}</p>}
            <button className="auth-primary" disabled={!!busy}>{busy==="signup"?"Creating account…":"Create account"}<ArrowRight size={18}/></button>
        </form><div className="auth-divider">or continue with</div><button className="auth-google" type="button" disabled={!!busy} onClick={google}><span aria-hidden="true">G</span>{busy==="google"?"Connecting…":"Google"}</button>
        <p className="auth-switch">Already registered? <button type="button" className="auth-text-button" disabled={!!busy} onClick={onSwitchToLogin}>Sign in</button></p>
    </AuthLayout>;
}
