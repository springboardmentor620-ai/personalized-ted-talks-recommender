import { useEffect, useRef, useState } from "react";

const recognitionErrors = {
    "not-allowed": "Microphone access denied. Allow microphone access in your browser and Windows settings.",
    "service-not-allowed": "Speech recognition is unavailable in this browser. Try Google Chrome.",
    "audio-capture": "No microphone detected. Check your audio input device.",
    "no-speech": "No speech detected. Tap the microphone and try again.",
    network: "Speech recognition could not connect. Check your internet connection or type instead.",
    "language-not-supported": "Speech recognition does not support this language on your device.",
};

export function useVoiceInput(onTranscript, lang = "en-IN") {
    const [listening, setListening] = useState(false);
    const [status, setStatus] = useState("");
    const active = useRef(null);
    const callback = useRef(onTranscript);
    callback.current = onTranscript;
    const Recognition = typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);
    function cancel() {
        const session = active.current;
        active.current = null;
        if (session) { clearTimeout(session.timer); try { session.recognition.abort(); } catch {} }
        setListening(false); setStatus("");
    }
    useEffect(() => () => {
        const session = active.current;
        active.current = null;
        if (session) { clearTimeout(session.timer); try { session.recognition.abort(); } catch {} }
    }, []);
    function toggle() {
        if (active.current) {
            setStatus("Finishing…");
            try { active.current.recognition.stop(); } catch { cancel(); }
            return;
        }
        if (!Recognition) { setStatus("Voice input is not supported here. Try Google Chrome or type instead."); return; }
        let recognition;
        try { recognition = new Recognition(); } catch { setStatus("Could not initialize the microphone. Type instead."); return; }
        const session = { recognition, timer: null, final: "", failed: false };
        active.current = session;
        recognition.lang = lang;
        recognition.continuous = false;
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;
        setListening(true); setStatus("Opening microphone…");
        const isActive = () => active.current === session;
        recognition.onstart = () => { if (isActive()) setStatus("Listening… Speak now."); };
        recognition.onresult = event => {
            if (!isActive()) return;
            const final = [], interim = [];
            for (let i = 0; i < event.results.length; i++) {
                const result = event.results[i];
                (result.isFinal ? final : interim).push(result[0].transcript);
            }
            session.final = final.join(" ").trim();
            setStatus([...final, ...interim].join(" ").trim() || "Listening…");
        };
        recognition.onerror = event => {
            if (!isActive()) return;
            session.failed = true;
            setStatus(recognitionErrors[event.error] || "Voice recognition failed. Please try again or type instead.");
        };
        recognition.onend = () => {
            if (!isActive()) return;
            clearTimeout(session.timer); active.current = null; setListening(false);
            if (session.failed) return;
            if (session.final) { setStatus(""); callback.current(session.final); }
            else setStatus("No speech recognized. Please try again.");
        };
        session.timer = setTimeout(() => {
            if (!isActive()) return;
            active.current = null; setListening(false);
            try { recognition.abort(); } catch {}
            if (!session.failed && session.final) { setStatus(""); callback.current(session.final); }
            else setStatus("Listening timed out. Tap the microphone to try again.");
        }, 25000);
        try { recognition.start(); } catch {
            clearTimeout(session.timer); active.current = null; setListening(false);
            setStatus("Could not start speech recognition. Check microphone permissions.");
        }
    }
    return { supported: Boolean(Recognition), listening, status, toggle, cancel };
}

export function speechText(text) {
    return String(text || "").replace(/```[\s\S]*?```/g, " Code example is shown on screen. ")
        .replace(/\[([^\]]+)\]\(https?:\/\/[^)]+\)/g, "$1")
        .replace(/https?:\/\/[^\s]+/g, "")
        .replace(/^[\s]*#{1,6}\s+/gm, "")
        .replace(/^[\s]*[-*+]\s+/gm, "")
        .replace(/[*_`~|]/g, " ").replace(/\s+/g, " ").trim();
}

export function splitSpeech(text, limit = 180) {
    const parts = [];
    let remaining = speechText(text);
    while (remaining.length > limit) {
        const prefix = remaining.slice(0, limit + 1);
        const boundary = Math.max(prefix.lastIndexOf(". "), prefix.lastIndexOf("? "), prefix.lastIndexOf("! "));
        const space = prefix.lastIndexOf(" ");
        const cut = boundary > limit / 2 ? boundary + 1 : space > 0 ? space : limit;
        parts.push(remaining.slice(0, cut).trim());
        remaining = remaining.slice(cut).trim();
    }
    if (remaining) parts.push(remaining);
    return parts;
}

export function useVoiceOutput(lang = "en-IN") {
    const supported = typeof window !== "undefined" && Boolean(window.speechSynthesis && window.SpeechSynthesisUtterance);
    const [speaking, setSpeaking] = useState(false);
    const [status, setStatus] = useState("");
    const generation = useRef(0);
    const utteranceRef = useRef(null);
    function stop() {
        generation.current++;
        if (supported) window.speechSynthesis.cancel();
        utteranceRef.current = null;
        setSpeaking(false); setStatus("");
    }
    useEffect(() => () => {
        generation.current++;
        if (supported) window.speechSynthesis.cancel();
        utteranceRef.current = null;
    }, [supported]);
    function speak(text) {
        stop();
        if (!supported) { setStatus("Audio playback is not supported in this browser."); return; }
        const parts = splitSpeech(text);
        if (!parts.length) return;
        const id = generation.current;
        setSpeaking(true); setStatus("Reading response aloud…");
        const synth = window.speechSynthesis;
        const voices = synth.getVoices();
        const voice = voices.find(v => v.lang.toLowerCase() === lang.toLowerCase() && v.localService) || voices.find(v => v.lang.toLowerCase() === lang.toLowerCase()) || voices.find(v => v.lang.toLowerCase().startsWith("en") && v.localService) || voices.find(v => v.lang.toLowerCase().startsWith("en"));
        function next(index) {
            if (generation.current !== id) return;
            if (index === parts.length) { setSpeaking(false); setStatus(""); utteranceRef.current = null; return; }
            const utterance = new window.SpeechSynthesisUtterance(parts[index]);
            utteranceRef.current = utterance;
            utterance.lang = voice?.lang || lang;
            if (voice) utterance.voice = voice;
            utterance.rate = 0.95;
            utterance.onend = () => next(index + 1);
            utterance.onerror = () => {
                if (generation.current !== id) return;
                setSpeaking(false); setStatus("Audio playback failed. Use Read aloud to try again."); utteranceRef.current = null;
            };
            try { synth.speak(utterance); } catch { utterance.onerror(); }
        }
        next(0);
    }
    return { supported, speaking, status, speak, stop };
}
