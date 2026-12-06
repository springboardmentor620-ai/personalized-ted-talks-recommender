import { Mic, Square, Volume2 } from "lucide-react";
import "./VoiceControls.css";

export function MicButton({ voice, disabled, beforeStart }) {
    return <button type="button" className={`ted-voice-mic ${voice.listening ? "is-listening" : ""}`}
        aria-label={voice.listening ? "Finish listening" : "Speak using microphone"}
        aria-pressed={voice.listening} title={voice.listening ? "Finish listening" : "Speak using microphone"}
        disabled={disabled && !voice.listening} onClick={() => { if (!voice.listening) beforeStart?.(); voice.toggle(); }}>
        {voice.listening ? <Square size={18} aria-hidden="true"/> : <Mic size={21} aria-hidden="true"/>}
    </button>;
}
export function ReadButton({ onClick, disabled }) {
    return <button type="button" className="ted-voice-read" disabled={disabled} onClick={onClick}><Volume2 size={16} aria-hidden="true"/> Read aloud</button>;
}
export function VoiceStatus({ voice }) {
    return <div className="ted-voice-status" role="status" aria-live="polite">{voice.status || (!voice.supported ? "Microphone unavailable in this browser. Try Chrome or type instead." : "")}</div>;
}
