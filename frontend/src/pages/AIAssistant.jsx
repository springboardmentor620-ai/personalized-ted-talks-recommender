import { useEffect, useRef, useState } from "react";
import { backendV31 } from "../services/backendV31";
import ChatMarkdown from "./ChatMarkdown";
import "./AIAssistant.css";
import { useVoiceInput, useVoiceOutput } from "../hooks/useVoice";
import { MicButton, ReadButton, VoiceStatus } from "../components/VoiceControls";

const welcome = { role: "assistant", content: "Hello! I'm your TED AI learning assistant. Ask me to explain a concept, find TED Talks, or plan your learning." };
const suggestions = ["Explain machine learning with a simple example", "Create a Python learning roadmap", "Recommend TED Talks about deep learning", "What should I study today?"];
const intentLabel = value => String(value || "general").replaceAll("_", " ");

export default function AIAssistant({ user, onVideoSelect }) {
    const uid = user?.uid;
    const [messages, setMessages] = useState([welcome]);
    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const [historyLoading, setHistoryLoading] = useState(true);
    const [historyReady, setHistoryReady] = useState(false);
    const [error, setError] = useState("");
    const [clearing, setClearing] = useState(false);
    const [reload, setReload] = useState(0);
    const controller = useRef(null);
    const chatRef = useRef(null);
    const inputRef = useRef(null);
    const stickBottom = useRef(true);
    const [autoSpeak, setAutoSpeak] = useState(true);
    const audio = useVoiceOutput();
    const voice = useVoiceInput(transcript => {
        const question = transcript.slice(0, 4000);
        if (!historyReady || loading || clearing || controller.current) { setInput(question); return; }
        sendQuestion(question, autoSpeak);
    });

    useEffect(() => {
        if (!uid) return;
        const abort = new AbortController();
        setHistoryLoading(true); setHistoryReady(false); setError("");
        backendV31.history(uid, abort.signal).then(data => {
            if (abort.signal.aborted) return;
            const turns = Array.isArray(data.history) ? data.history : [];
            setMessages(turns.length ? turns.flatMap(turn => [
                { role: "user", content: turn.question },
                { role: "assistant", content: turn.answer, intent: turn.intent },
            ]) : [welcome]);
            stickBottom.current = true;
            setHistoryReady(true);
        }).catch(err => { if (!abort.signal.aborted) setError(err.message); })
          .finally(() => { if (!abort.signal.aborted) setHistoryLoading(false); });
        return () => abort.abort();
    }, [uid, reload]);
    useEffect(() => () => controller.current?.abort(), []);
    useEffect(() => {
        const panel = chatRef.current;
        if (panel && stickBottom.current) panel.scrollTop = panel.scrollHeight;
    }, [messages, historyLoading]);

    function send(event) {
        event.preventDefault();
        voice.cancel();
        sendQuestion(input);
    }
    async function sendQuestion(value, readReply = false) {
        const question = value.trim();
        if (!uid || !question || question.length > 4000 || loading || controller.current || !historyReady || clearing) return;
        audio.stop();
        const abort = new AbortController();
        controller.current = abort;
        setLoading(true); setError(""); setInput(""); stickBottom.current = true;
        setMessages(old => [...old, {role:"user", content:question}, {role:"assistant", content:""}]);
        const update = patch => setMessages(old => [...old.slice(0,-1), {...old.at(-1), ...patch}]);
        try {
            const done = await backendV31.streamChat(uid, question, event => {
                if (event.type === "meta") update({intent:event.detected_intent});
                if (event.type === "delta") setMessages(old => [...old.slice(0,-1), {...old.at(-1), content: old.at(-1).content + (event.delta || "")}]);
            }, abort.signal);
            update({content:done.response, intent:done.detected_intent, talks:done.detected_intent === "recommendations" ? done.data?.recommendations : []});
            if (!abort.signal.aborted && readReply) audio.speak(done.response);
        } catch (err) {
            if (!abort.signal.aborted) { setError(err.message); update({failed:true}); setHistoryReady(false); }
        } finally {
            if (controller.current === abort) controller.current = null;
            if (!abort.signal.aborted) { setLoading(false); inputRef.current?.focus(); }
        }
    }
    async function clear() {
        if (loading || clearing || !historyReady) return;
        if (!window.confirm("Delete your saved conversation history?")) return;
        voice.cancel(); audio.stop();
        setClearing(true); setError("");
        try { await backendV31.clearHistory(uid); setMessages([welcome]); setInput(""); }
        catch (err) { setError(err.message); }
        finally { setClearing(false); }
    }
    const canSend = historyReady && !loading && !clearing;
    return <section className="ai-assistant-page">
        <header className="ai-header"><div className="ai-header-icon" aria-hidden="true">✦</div><div><span>PERSONALIZED LEARNING · QWEN</span><h1>TED AI Assistant</h1><p>Explore ideas, get grounded TED recommendations and plan your next steps.</p></div><div className="ai-status">{loading ? "Responding" : historyReady ? "History synced" : "Connecting"}</div></header>
        <section className="ai-chat-container">
            <div className="ai-chat-topbar"><div><strong>Your learning conversation</strong><p>Saved to your learning profile on the backend.</p></div><button type="button" disabled={!historyReady || loading || clearing} onClick={clear}>{clearing ? "Clearing…" : "Clear history"}</button></div>
            <div className="voice-settings"><label><input type="checkbox" checked={autoSpeak} disabled={!audio.supported || loading} onChange={e => setAutoSpeak(e.target.checked)}/> Speak replies to voice questions</label>{audio.speaking && <button type="button" onClick={audio.stop}>Stop audio</button>}{!audio.supported && <span>Audio playback unavailable</span>}<span role="status">{audio.status}</span></div>
            {error && <div className="chat-error" role="alert">{error} {!loading && <button type="button" onClick={() => setReload(v => v+1)}>Reload history</button>}</div>}
            <div className="ai-messages" ref={chatRef} onScroll={e => {const el=e.currentTarget; stickBottom.current=el.scrollHeight-el.scrollTop-el.clientHeight<90;}} aria-label="Conversation" >
                {historyLoading ? <p role="status">Loading saved conversations…</p> : messages.map((message,index) => <article key={index} className={`ai-message ${message.role}`}><div className="ai-message-avatar" aria-hidden="true">{message.role === "assistant" ? "✦" : "U"}</div><div className="ai-message-content"><span>{message.role === "assistant" ? "TED AI" : "You"}{message.intent ? ` · ${intentLabel(message.intent)}` : ""}</span>{message.role === "user" ? <p>{message.content}</p> : <ChatMarkdown content={message.content || (message.failed ? "Response could not be completed." : "Thinking…")} />}{message.role === "assistant" && message.content && !message.failed && !(loading && index === messages.length - 1) && <ReadButton disabled={!audio.supported || voice.listening || loading} onClick={() => audio.speak(message.content)}/>}{message.failed && <small>Incomplete response. Reload saved history to continue.</small>}{Array.isArray(message.talks) && message.talks.length > 0 && <div className="chat-talks">{message.talks.map((talk,i) => <button type="button" key={i} onClick={() => onVideoSelect?.(talk)} disabled={!(talk.link || talk.Link)}><strong>{talk.title || "TED Talk"}</strong><span>{talk.speaker_name || talk.speaker || "TED speaker"} · Open talk</span></button>)}</div>}</div></article>)}
            </div>
            {!historyLoading && messages.length === 1 && <div className="ai-suggestions"><h3>Start exploring</h3><div>{suggestions.map(question => <button type="button" key={question} disabled={!canSend} onClick={() => {setInput(question); inputRef.current?.focus();}}>{question}</button>)}</div></div>}
            <form className="ai-input-container" onSubmit={send}><textarea ref={inputRef} rows="2" aria-label="Message" placeholder="Ask about your learning journey…" value={input} maxLength={4000} onChange={e => {if(voice.listening)voice.cancel();setInput(e.target.value);}} disabled={!canSend} onKeyDown={e => {if(e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {e.preventDefault(); e.currentTarget.form?.requestSubmit();}}}/><MicButton voice={voice} disabled={!canSend} beforeStart={audio.stop}/><button type="submit" aria-label="Send message" disabled={!canSend || !input.trim()}>{loading ? "…" : "➤"}</button></form>
            <div className="chat-voice-status"><VoiceStatus voice={voice}/></div>
            <p className="ai-disclaimer" role="status">{loading ? "Generating a response…" : "Enter to send · Shift+Enter for a new line. Verify important AI-generated information."}</p>
        </section>
    </section>;
}
