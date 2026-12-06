import { useEffect, useRef, useState } from "react";
import api from "../services/api";
import { backendV31 } from "../services/backendV31";
import TalkCard from "./TalkCard";
import { CategoryTile } from "../components/CategoryArt";
import "./Home.css";
import { useVoiceInput } from "../hooks/useVoice";
import { MicButton, VoiceStatus } from "../components/VoiceControls";

const names = category => typeof category === "string" ? category : category.name || category.category;
const list = value => Array.isArray(value) ? value : [];
const key = (talk,i) => `${talk.title || "talk"}:${talk.speaker_name || talk.speaker || ""}:${i}`;

export default function Home({ user, dashboard, recommendations, onVideoSelect, onNavigate }) {
    const [search,setSearch] = useState("");
    const [query,setQuery] = useState("");
    const [searchResults,setSearchResults] = useState([]);
    const [categories,setCategories] = useState([]);
    const [popular,setPopular] = useState([]);
    const [loading,setLoading] = useState(false);
    const [initialLoading,setInitialLoading] = useState(true);
    const [error,setError] = useState("");
    const [loadErrors,setLoadErrors] = useState([]);
    const [retry,setRetry] = useState(0);
    const requestId = useRef(0);
    useEffect(() => {
        let active=true; const abort=new AbortController();
        setInitialLoading(true); setLoadErrors([]);
        Promise.allSettled([api.getCategories(),backendV31.popular(9,abort.signal)]).then(([cats,talks])=>{
            if (!active) return;
            const errors=[];
            if(cats.status === "fulfilled") setCategories(list(cats.value.categories || cats.value)); else errors.push(`Categories: ${cats.reason.message}`);
            if(talks.status === "fulfilled") setPopular(list(talks.value.talks)); else errors.push(`Popular talks: ${talks.reason.message}`);
            setLoadErrors(errors); setInitialLoading(false);
        });
        return ()=>{active=false;abort.abort();};
    },[retry]);
    useEffect(() => () => { requestId.current++; }, []);
    const voice = useVoiceInput(transcript => {
        const text = transcript.slice(0, 300);
        setSearch(text);
        runSearch(text);
    });
    function handleSearch(event) {
        event.preventDefault();
        voice.cancel();
        runSearch(search);
    }
    async function runSearch(value) {
        const text=value.trim(); if(!text) return;
        const id=++requestId.current;
        setQuery(text);setLoading(true);setError("");setSearchResults([]);
        try {const result=await api.searchTalks(text,12);if(id===requestId.current) setSearchResults(list(result.recommendations || result.results));}
        catch(err){if(id===requestId.current) setError(err.message || "Search failed.");}
        finally{if(id===requestId.current)setLoading(false);}
    }
    function clear(){voice.cancel();requestId.current++;setSearch("");setQuery("");setSearchResults([]);setError("");setLoading(false);}
    const renderTalks=(talks,showReason=false)=>list(talks).length ? <div className="ted-card-grid">{talks.map((talk,i)=><TalkCard key={key(talk,i)} talk={talk} onVideoSelect={onVideoSelect} showReason={showReason}/>)}</div> : <p className="empty-message">No talks available yet.</p>;
    const recs=list(recommendations);
    return <section className="home-page">
        <header className="home-hero"><div><span className="hero-label">YOUR PERSONAL LEARNING SPACE</span><h1>Discover ideas.<br/><span>Learn with purpose.</span></h1><p>Explore TED Talks with intelligent search and recommendations tailored to your learning goal.</p><div className="ted-hero-actions"><button onClick={()=>onNavigate?.("learning","daily")}>Today's learning plan →</button><button className="ted-secondary" onClick={()=>onNavigate?.("assistant")}>Ask AI Assistant ✦</button></div></div><div className="hero-decoration" aria-hidden="true">TED<span>AI</span></div></header>
        <form className="home-search" onSubmit={handleSearch}><span aria-hidden="true">⌕</span><input aria-label="Search TED Talks" placeholder="Search topics, speakers or ideas…" value={search} maxLength={300} onChange={e=>{if(voice.listening)voice.cancel();setSearch(e.target.value);}}/><MicButton voice={voice} disabled={loading}/><button type="submit" disabled={loading || !search.trim()}>{loading?"Searching…":"Search"}</button></form>
        <div className="home-voice-status"><VoiceStatus voice={voice}/></div>
        {query && <section className="home-section"><div className="section-heading"><div><span className="section-label">HYBRID V2 SEARCH</span><h2>Results for “{query}”</h2></div><button onClick={clear}>Clear search</button></div>{loading?<p role="status">Finding relevant TED Talks…</p>:error?<p role="alert" className="ted-notice">{error}</p>:renderTalks(searchResults)}</section>}
        {!!loadErrors.length && <div className="ted-notice" role="alert">{loadErrors.join(" · ")} <button onClick={()=>setRetry(v=>v+1)}>Retry</button></div>}
        <section className="home-section"><div className="section-heading"><div><span className="section-label">EXPLORE TOPICS</span><h2>Browse categories</h2></div><button onClick={()=>onNavigate?.("categories")}>All categories →</button></div>{initialLoading?<p role="status">Loading categories…</p>:<div className="ted-topic-grid">{categories.filter(cat=>names(cat)).map(cat=>{const name=names(cat);return <CategoryTile key={name} name={name} count={typeof cat === "object" ? cat.count ?? cat.total_talks : undefined} onClick={()=>onNavigate?.("categories",name)}/>;})}</div>}</section>
        <section className="home-section"><div className="section-heading"><div><span className="section-label">PERSONALIZED · HYBRID V2</span><h2>Recommended for you</h2>{dashboard?.profile?.learning_goal && <p className="ted-subtle">Based on your goal: {dashboard.profile.learning_goal}</p>}</div><button onClick={()=>onNavigate?.("learning")}>My Learning →</button></div>{renderTalks(recs,true)}</section>
        <section className="home-section"><div className="section-heading"><div><span className="section-label">DISCOVER IDEAS</span><h2>Popular TED Talks</h2></div></div>{initialLoading?<p role="status">Loading talks…</p>:renderTalks(popular)}</section>
    </section>;
}
