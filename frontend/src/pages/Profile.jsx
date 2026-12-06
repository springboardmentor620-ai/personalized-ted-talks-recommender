import { useEffect, useState } from "react";
import api from "../services/api";

export default function Profile({ user, onUpdated }) {
    const [form, setForm] = useState(null);
    const [busy, setBusy] = useState(false);
    const [message, setMessage] = useState("");
    const [attempt, setAttempt] = useState(0);
    useEffect(() => {
        let active = true;
        setMessage("");
        api.getProfile(user.uid).then(data => {
            const profile = data.profile || data.user_profile || data;
            if (active) setForm({ learning_goal: profile.learning_goal || "", preferred_topics: (profile.preferred_topics || []).join(", "), skill_level: profile.skill_level || "Beginner", daily_learning_minutes: profile.daily_learning_minutes || 30 });
        }).catch(error => { if (active) setMessage(error.message); });
        return () => { active = false; };
    }, [user.uid, attempt]);
    const field = (key, value) => setForm(old => ({ ...old, [key]: value }));
    async function save(event) {
        event.preventDefault();
        setBusy(true);
        setMessage("");
        try {
            await api.updateProfile({ ...form, user_id: user.uid, preferred_topics: form.preferred_topics.split(",").map(t => t.trim()).filter(Boolean), daily_learning_minutes: Number(form.daily_learning_minutes) });
            setMessage("Profile updated.");
            try { await onUpdated?.(); } catch { setMessage("Profile saved, but dashboard refresh failed. Reload to refresh."); }
        } catch (error) { setMessage(error.message); }
        finally { setBusy(false); }
    }
    return <section className="ted-profile">
        <header className="ted-profile-head"><div className="ted-profile-avatar">{(user.displayName || user.email || "U").charAt(0).toUpperCase()}</div><div><span className="section-label">LEARNING PREFERENCES</span><h1>Your Profile</h1><p>{user.displayName || "TED AI Learner"} — {user.email}</p></div></header>
        <p role="status">{message}</p>
        {form ? <form className="ted-profile-form" onSubmit={save}>
            <label>Learning goal<input required value={form.learning_goal} onChange={e => field("learning_goal", e.target.value)} /></label>
            <label>Preferred topics (comma-separated)<input value={form.preferred_topics} onChange={e => field("preferred_topics", e.target.value)} /></label>
            <label>Skill level<select value={form.skill_level} onChange={e => field("skill_level", e.target.value)}>{[...new Set(["Beginner", "Intermediate", "Advanced", form.skill_level])].map(level => <option key={level}>{level}</option>)}</select></label>
            <label>Daily learning minutes<input type="number" required min="5" max="600" value={form.daily_learning_minutes} onChange={e => field("daily_learning_minutes", e.target.value)} /></label>
            <button disabled={busy}>{busy ? "Saving..." : "Save learning preferences"}</button>
        </form> : message ? <button className="ted-secondary" onClick={() => setAttempt(v => v + 1)}>Retry</button> : <p>Loading profile...</p>}
    </section>;
}
