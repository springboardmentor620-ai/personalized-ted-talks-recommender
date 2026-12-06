import { auth } from "../firebase";

const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function apiRequest(endpoint, options = {}) {
    const headers = new Headers(options.headers || {});
    if (options.body) headers.set("Content-Type", "application/json");
    if (endpoint.startsWith("/agent/")) {
        const user = auth.currentUser;
        if (!user) throw new Error("Please sign in again.");
        headers.set("Authorization", `Bearer ${await user.getIdToken()}`);
    }
    const response = await fetch(`${API_URL}${endpoint}`, { ...options, headers });
    const data = await response.json().catch(() => null);
    if (!response.ok || !data || data.status === "error") {
        const detail = data?.detail || data?.message;
        const error = new Error(typeof detail === "string" ? detail : `Backend request failed (${response.status}).`);
        error.status = response.status;
        throw error;
    }

    return data;
}

export const api = {
    // User
    register: (userData) =>
        apiRequest("/agent/register", {
            method: "POST",
            body: JSON.stringify(userData),
        }),

    getProfile: (userId) =>
        apiRequest(`/agent/profile/${encodeURIComponent(userId)}`),

    // Dashboard
    getDashboard: (userId) =>
        apiRequest(`/agent/dashboard/${encodeURIComponent(userId)}`),

    // Learning
    getRecommendations: (userId) =>
        apiRequest(`/agent/recommendations/${encodeURIComponent(userId)}`),

    getLearningPath: (userId) =>
        apiRequest(`/agent/learning-path/${encodeURIComponent(userId)}`),

    getDailyPlan: (userId) =>
        apiRequest(`/agent/daily-plan/${encodeURIComponent(userId)}`),

    // Progress
    getProgress: (userId) =>
        apiRequest(`/agent/progress/${encodeURIComponent(userId)}`),

    updateProgress: (progressData) =>
        apiRequest("/agent/progress/update", {
            method: "POST",
            body: JSON.stringify(progressData),
        }),

    // Interest and adaptation
    getInterests: (userId) =>
        apiRequest(`/agent/interests/${encodeURIComponent(userId)}`),

    getAdaptiveReport: (userId) =>
        apiRequest(`/agent/adaptive/${encodeURIComponent(userId)}`),

    // AI Assistant
    chat: (userId, message) =>
        apiRequest("/agent/chat", {
            method: "POST",
            body: JSON.stringify({
                user_id: userId,
                message,
            }),
        }),

    // User interactions
    getInteractions: (userId) => apiRequest(`/agent/interactions/${encodeURIComponent(userId)}`),
    recordInteraction: (payload) => apiRequest("/agent/interactions", {
        method: "POST", body: JSON.stringify(payload),
    }),
    updateProfile: (payload) => apiRequest("/agent/profile", {
        method: "PUT", body: JSON.stringify(payload),
    }),

    removeInteraction: (payload) => apiRequest("/agent/interactions/remove", { method: "POST", body: JSON.stringify(payload) }),

    // TED Talks
    getCategories: () =>
        apiRequest("/categories"),

    searchTalks: (query, limit = 5) =>
        apiRequest(`/search?query=${encodeURIComponent(query)}&n=${limit}`),

    getCategoryTalks: (category, limit = 20, offset = 0) =>
        apiRequest(
            `/category/${encodeURIComponent(category)}?limit=${limit}&offset=${offset}`
        ),
};

export default api;
