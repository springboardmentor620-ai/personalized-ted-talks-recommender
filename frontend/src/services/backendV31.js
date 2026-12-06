import { auth } from "../firebase";

const base = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function request(path, options = {}) {
    const headers = new Headers(options.headers || {});
    if (options.body) headers.set("Content-Type", "application/json");
    if (path.startsWith("/agent/")) {
        const user = auth.currentUser;
        if (!user) throw new Error("Please sign in again.");
        headers.set("Authorization", `Bearer ${await user.getIdToken()}`);
    }
    const response = await fetch(`${base}${path}`, { ...options, headers });
    if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        const error = new Error(typeof body.detail === "string" ? body.detail : `Request failed (${response.status}).`);
        error.status = response.status;
        throw error;
    }
    return response;
}

async function json(path, options) {
    const data = await (await request(path, options)).json();
    if (data.status === "error") throw new Error(data.message || "Request failed.");
    return data;
}

// The backend streams one JSON event per line, not SSE. Decode across network chunk boundaries.
export async function consumeNDJSON(body, onEvent) {
    if (!body) throw new Error("No streaming response body received.");
    const reader = body.getReader();
    const decoder = new TextDecoder();
    let buffer = "", final = null;
    function process(line) {
        if (!line.trim()) return;
        const event = JSON.parse(line);
        if (event.type === "error") throw new Error(event.message || "AI request failed.");
        if (event.type === "done") final = event;
        onEvent?.(event);
    }
    try {
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });
            let boundary;
            while ((boundary = buffer.indexOf("\n")) >= 0) {
                process(buffer.slice(0, boundary));
                buffer = buffer.slice(boundary + 1);
            }
        }
        buffer += decoder.decode();
        process(buffer);
        if (!final || final.status !== "success") throw new Error("The response ended before it was completed. Reload chat history before retrying.");
        return final;
    } finally {
        await reader.cancel().catch(() => {});
        reader.releaseLock();
    }
}

export const backendV31 = {
    popular: (limit = 9, signal) => json(`/talks/popular?limit=${limit}`, { signal }),
    history: (userId, signal) => json(`/agent/chat/history/${encodeURIComponent(userId)}?limit=100`, { signal }),
    clearHistory: userId => json(`/agent/chat/history/${encodeURIComponent(userId)}`, { method: "DELETE" }),
    removeInteraction: payload => json("/agent/interactions/remove", { method: "POST", body: JSON.stringify(payload) }),
    async streamChat(userId, message, onEvent, signal) {
        const response = await request("/agent/chat/stream", {
            method: "POST", body: JSON.stringify({ user_id: userId, message }), signal,
            headers: { Accept: "application/x-ndjson" },
        });
        return consumeNDJSON(response.body, onEvent);
    },
};
