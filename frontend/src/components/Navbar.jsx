import { useState } from "react";
import { Home, Compass, BookOpen, Sparkles, User, LogOut, Brain } from "lucide-react";
import "./Navbar.css";
const items=[["home","Home",Home],["categories","Categories",Compass],["learning","My Learning",BookOpen],["assistant","AI Assistant",Sparkles],["profile","Profile",User]];
export default function Navbar({activePage,onNavigate,user,onLogout}){
    const [busy,setBusy]=useState(false);
    const name=user?.displayName||user?.email||"Learner";
    async function logout(){if(busy)return;setBusy(true);try{await onLogout?.();}finally{setBusy(false);}}
    return <header className="main-navbar">
        <button className="navbar-logo" type="button" onClick={()=>onNavigate("home")} aria-label="TED AI home"><span className="logo-icon"><Brain size={23}/></span><span>TED<span className="logo-highlight">AI</span></span></button>
        <nav className="navbar-links" aria-label="Main navigation">{items.map(([id,label,Icon])=><button type="button" key={id} aria-current={activePage===id?"page":undefined} className={`nav-link ${activePage===id?"active":""}`} onClick={()=>onNavigate(id)}><Icon size={17}/><span>{label}</span></button>)}</nav>
        <div className="navbar-user"><button type="button" className="user-avatar" title={name} aria-label="Open profile" onClick={()=>onNavigate("profile")}>{name.charAt(0).toUpperCase()}</button><button type="button" className="logout-button" disabled={busy} onClick={logout}><LogOut size={16}/><span>{busy?"Signing out…":"Logout"}</span></button></div>
    </header>;
}
