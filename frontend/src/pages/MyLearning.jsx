import { useEffect, useState } from "react";
import api from "../services/api";
import "./MyLearning.css";

const arr = value => Array.isArray(value) ? value : [];
const distinct = rows => [...new Map(rows.slice().reverse().map(row => [`${row.talk_title}:${row.speaker_name}`, row])).values()].reverse();
const text = value => typeof value === "string" ? value : "";

export default function MyLearning({ user, dashboard, onVideoSelect, activityVersion, initialTab = "overview", onActivity }) {
    const [tab, setTab] = useState(initialTab);
    useEffect(() => setTab(initialTab), [initialTab]);
    const [data, setData] = useState({});
    const [loading, setLoading] = useState(true);
    const [errors, setErrors] = useState([]);
    const [updating, setUpdating] = useState(false);
    const [reload, setReload] = useState(0);
    const [taskMessage, setTaskMessage] = useState("");
    useEffect(() => {
        if (!user?.uid) return;
        let active = true;
        setLoading(true);
        const requests = {
            interactions: api.getInteractions(user.uid),
            progress: api.getProgress(user.uid),
            path: api.getLearningPath(user.uid),
            interests: api.getInterests(user.uid),
            plan: api.getDailyPlan(user.uid),
            adaptive: api.getAdaptiveReport(user.uid),
        };
        Promise.allSettled(Object.values(requests)).then(results => {
            if (!active) return;
            const next = {}, failed = [];
            Object.keys(requests).forEach((key, i) => {
                if (results[i].status === "fulfilled") next[key] = results[i].value;
                else failed.push(`${key}: ${results[i].reason?.message || "Request failed"}`);
            });
            setData(next); setErrors(failed); setLoading(false);
        });
        return () => { active = false; };
    }, [user?.uid, activityVersion, reload]);
    const history = arr(data.interactions?.interactions);
    const byType = type => distinct(history.filter(row => row.interaction_type === type));
    const watched = distinct(history.filter(row => ["watched", "completed"].includes(row.interaction_type)));
    const liked = byType("liked"), saved = byType("saved"), completed = byType("completed");
    const path = data.path || dashboard?.learning_path || {};
    const stages = arr(path.learning_path || path.stages || path.path);
    const progress = data.progress?.overall_progress || data.progress || {};
    const plan = data.plan?.daily_plan || data.plan?.plan || data.plan || {};
    const interests = data.interests || {};
    const top = interests.top_interests || interests.interests || interests.categories;
    const topics = Array.isArray(top) ? top : top && typeof top === "object" ? Object.keys(top) : [];
    const stageStats = arr(data.progress?.stage_progress?.stages);
    const adaptive = data.adaptive || {};
    const suggestions = arr(adaptive.learning_suggestions || adaptive.suggestions);
    async function update(task) {
        setUpdating(true); setTaskMessage("");
        try {
            const payload = { user_id: user.uid, task_title: task.title, completed: !task.completed };
            if (plan.plan_date) payload.plan_date = plan.plan_date;
            await api.updateProgress(payload);
            // Reload the persisted plan and progress after the write.
            setReload(v => v + 1);
            setTaskMessage("Progress saved.");
            onActivity?.();
        } catch (error) { setTaskMessage(error.message); }
        finally { setUpdating(false); }
    }
    function renderTalks(talks) {
        if (!talks.length) return <div className="learning-empty">No recorded talks yet.</div>;
        return <div className="learning-talk-grid">{talks.map((talk, i) => <article className="learning-talk-card" key={talk.interaction_id || `${talk.title}-${i}`}>
            <div className="learning-talk-info"><h3>{talk.title || talk.talk_title || "TED Talk"}</h3><p>{talk.speaker_name || talk.speaker || "TED Speaker"}</p>
                {(talk.Link || talk.link) ? <button className="watch-button" onClick={() => onVideoSelect?.({ ...talk, title: talk.title || talk.talk_title })}>Watch Talk</button> : <p>Video link unavailable</p>}</div>
        </article>)}</div>;
    }
    const counts = [["Watched", watched.length], ["Liked", liked.length], ["Saved", saved.length], ["Completed", completed.length]];
    return <div className="learning-page ted-learning">
        <section className="learning-welcome"><p className="subtitle">YOUR PERSONAL LEARNING SPACE</p><h1>My Learning</h1><p>Track your learning journey, goals and TED Talks.</p><p className="ted-goal">Goal: {dashboard?.profile?.learning_goal || "Set a goal in your profile"}</p></section>
        <section className="learning-stats">{counts.map(([name, value]) => <div className="learning-stat-card" key={name}><h2>{data.interactions ? value : "—"}</h2><p>{name}</p></div>)}</section>
        <section className="learning-tabs">{[["overview", "Overview"], ["history", "Watch History"], ["liked", "Liked"], ["saved", "Saved"], ["completed", "Completed"], ["path", "Learning Path"], ["daily", "Daily Planner"], ["adaptive", "AI Insights"]].map(([id,label]) => <button key={id} className={tab === id ? "active" : ""} aria-pressed={tab === id} onClick={() => setTab(id)}>{label}</button>)}</section>
        {loading && <p role="status">Loading your learning information...</p>}
        {!!errors.length && <div className="ted-notice" role="alert">Some sections could not load: {errors.join("; ")} <button onClick={() => setReload(v => v + 1)}>Retry</button></div>}
        {!loading && <section className="learning-panel">
            {tab === "overview" && <><h2>Learning Overview</h2><div className="ted-metrics"><div><strong>{progress.completed_tasks ?? "—"}</strong><span>Completed tasks</span></div><div><strong>{progress.total_tasks ?? "—"}</strong><span>Planned tasks</span></div><div><strong>{progress.total_learning_minutes ?? "—"}</strong><span>Minutes learned</span></div></div>{typeof progress.completion_percentage === "number" && <><p>{progress.completion_percentage}% task completion</p><progress max="100" value={progress.completion_percentage} /></>}
                <h3>Recently watched</h3>{renderTalks(watched.slice(0,4))}<h3>Your interests</h3><div className="interest-list">{topics.map((item,i) => <span key={i}>{typeof item === "string" ? item : item.name || item.category || item.topic || item.interest || "Interest"}</span>)}</div></>}
            {tab === "history" && <><h2>Watch History</h2>{renderTalks(watched)}</>}
            {tab === "liked" && <><h2>Liked Talks</h2>{renderTalks(liked)}</>}
            {tab === "saved" && <><h2>Saved Talks</h2>{renderTalks(saved)}</>}
            {tab === "completed" && <><h2>Completed Talks</h2>{renderTalks(completed)}</>}
            {tab === "path" && <><h2>Your Learning Path</h2><p>{path.total_stages ?? stages.length} stages · {path.estimated_completion_days ?? "—"} estimated days</p>{!stages.length && <p>No learning stages available.</p>}{stages.map((stage,i) => <article className="learning-stage" key={stage.stage || i}><h3>{stage.stage || i+1}. {stage.topic || stage.title || stage.name || "Learning stage"}</h3><p>{stage.level} {stage.estimated_days ? `· ${stage.estimated_days} days` : ""}</p><p>{text(stage.description)}</p>{stageStats.filter(stat => stat.stage === stage.stage && stat.topic === stage.topic).map(stat => <div key={stat.stage}><p>{stat.completed_tasks} of {stat.total_tasks} planned tasks completed</p><progress max="100" value={stat.completion_percentage} /></div>)}{renderTalks(arr(stage.recommended_talks || stage.talks))}{arr(stage.learning_resources).map((resource,j) => <p key={j}>{/^https?:\/\//i.test(resource.url || "") ? <a href={resource.url} target="_blank" rel="noreferrer">{resource.name}</a> : resource.name}</p>)}</article>)}</>}
            {tab === "daily" && <><h2>Daily Learning Planner</h2><p>{plan.plan_date || "Today's plan"} {plan.stage_topic ? `· ${plan.stage_topic}` : ""}</p><div className="ted-metrics"><div><strong>{plan.daily_learning_minutes ?? "—"}</strong><span>Daily budget (min)</span></div><div><strong>{plan.total_planned_minutes ?? "—"}</strong><span>Planned minutes</span></div><div><strong>{arr(plan.tasks).filter(task => task.completed).length}/{arr(plan.tasks).length}</strong><span>Tasks complete</span></div></div><p role="status">{taskMessage}</p>{!arr(plan.tasks).length && <p>No daily tasks returned by the planner.</p>}{arr(plan.tasks).map((task,i) => <article className="learning-stage" key={task.title || i}><h3>{task.title}</h3><p>{task.task_type?.replaceAll("_", " ")} · {task.estimated_minutes} minutes {task.completed ? "· Completed" : ""}</p>{task.link && <button className="ted-secondary" onClick={() => onVideoSelect?.(stages.flatMap(stage => arr(stage.recommended_talks || stage.talks)).find(talk => talk.title === task.title && (talk.link || talk.Link) === task.link) || {title: task.title, link: task.link})}>Open TED Talk</button>}<button className="watch-button" disabled={updating} onClick={() => update(task)}>{task.completed ? "Mark incomplete" : "Mark complete"}</button></article>)}</>}
            {tab === "adaptive" && <><h2>Adaptive Learning Insights</h2><div className="ted-metrics"><div><strong>{adaptive.current_skill_level || "—"}</strong><span>Current level</span></div><div><strong>{adaptive.recommended_skill_level || "—"}</strong><span>Suggested level</span></div></div><p>Suggestions reflect recorded task completion, not a test of subject mastery.</p>{suggestions.length ? suggestions.map((item,i) => <p key={i}>{typeof item === "string" ? item : item.message || item.suggestion || JSON.stringify(item)}</p>) : <p>No learning suggestions returned yet.</p>}</>}
        </section>}
    </div>;
}
