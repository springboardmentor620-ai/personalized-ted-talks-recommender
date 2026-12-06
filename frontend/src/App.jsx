import { useState, useEffect } from "react";

import Signup from "./components/Signup";
import Login from "./components/Login";
import Onboarding from "./components/Onboarding";

import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Categories from "./pages/Categories";
import MyLearning from "./pages/MyLearning";
import AIAssistant from "./pages/AIAssistant";
import Profile from "./pages/Profile";
import TalkActions from "./components/TalkActions";
import { InlineVideoContext } from "./components/InlineVideoContext";
import "./components/CategoryMedia.css";

import { auth } from "./firebase";
import { onAuthStateChanged, signOut } from "firebase/auth";

import api from "./services/api";

import "./App.css";
import "./Integration.css";

const getTedEmbedUrl = (link) => {
    if (!link) return null;

    try {
        const url = new URL(link);
        if (url.protocol !== "https:" || !["ted.com", "www.ted.com", "embed.ted.com"].includes(url.hostname)) return null;
        const match = url.pathname.match(/^\/talks\/([a-zA-Z0-9_-]+)\/?$/);

        if (!match) return null;

        return `https://embed.ted.com/talks/${match[1]}`;
    } catch (error) {
        console.error("Invalid TED URL:", error);
        return null;
    }
};

function App() {

    // AUTHENTICATION
    const [user, setUser] = useState(null);
    const [showSignup, setShowSignup] = useState(false);
    const [authLoading, setAuthLoading] = useState(true);

    // DASHBOARD AND PROFILE
    const [dashboard, setDashboard] = useState(null);
    const [profileLoading, setProfileLoading] = useState(false);
    const [showOnboarding, setShowOnboarding] = useState(false);
    const [profileError, setProfileError] = useState("");

    // NAVIGATION
    const [activePage, setActivePage] = useState("home");
    const [selectedCategory, setSelectedCategory] = useState("");
    const [learningTab, setLearningTab] = useState("overview");
    const [activityVersion, setActivityVersion] = useState(0);
    const refreshActivity = () => setActivityVersion(v => v + 1);

    useEffect(() => {
        if (!user?.uid || !activityVersion) return;
        let cancelled = false;
        Promise.allSettled([api.getRecommendations(user.uid), api.getProgress(user.uid)]).then(([recs, progress]) => {
            if (!cancelled) setDashboard(old => old ? { ...old, ...(recs.status === "fulfilled" ? { recommendations: recs.value } : {}), ...(progress.status === "fulfilled" ? { progress: progress.value } : {}) } : old);
        });
        return () => { cancelled = true; };
    }, [user?.uid, activityVersion]);

    // VIDEO PLAYER
    const [selectedTalk, setSelectedTalk] = useState(null);
    const [inlineVideoId, setInlineVideoId] = useState(null);
    const startInlineVideo = id => { setSelectedTalk(null); setInlineVideoId(id); };
    const stopInlineVideo = id => setInlineVideoId(current => current === id ? null : current);
    useEffect(() => {
        if (selectedTalk) document.getElementById("ted-player")?.scrollIntoView({ behavior: "smooth", block: "start" });
    }, [selectedTalk]);

    const handleVideoSelect = (talk) => {
        setInlineVideoId(null);
        setSelectedTalk({ ...talk, title: talk.title || talk.talk_title || "TED Talk" });
    };

    // FIREBASE AUTHENTICATION
    useEffect(() => {

        const unsubscribe = onAuthStateChanged(auth, (currentUser) => {
            setUser(currentUser);
            setAuthLoading(false);
        });

        return () => unsubscribe();

    }, []);

    // LOGOUT
    const handleLogout = async () => {

        try {
            await signOut(auth);

            setDashboard(null);
            setSelectedTalk(null);
            setInlineVideoId(null);
            setActivePage("home");
            setSelectedCategory("");
            setActivityVersion(0);

        } catch (error) {
            console.error("Logout error:", error);
            alert("Unable to logout. Please try again.");
        }
    };

    // LOAD USER PROFILE AND DASHBOARD
    useEffect(() => {

        if (!user) {
            setDashboard(null);
            setShowOnboarding(false);
            setProfileError("");
            setProfileLoading(false);
            return;
        }

        let cancelled = false;

        const loadUserDashboard = async () => {

            setProfileLoading(true);
            setProfileError("");
            setShowOnboarding(false);

            try {

                const profileData = await api.getProfile(user.uid);

                if (cancelled) return;

                if (profileData.status !== "success") {
                    setShowOnboarding(true);
                    return;
                }

                const dashboardData = await api.getDashboard(user.uid);

                if (cancelled) return;

                setDashboard(dashboardData);
                setShowOnboarding(false);
                setActivePage("home");

            } catch (error) {

                console.error("Dashboard loading error:", error);

                if (!cancelled) {

                    const message = error.message?.toLowerCase() || "";

                    if (
                        error.status === 404 ||
                        message.includes("profile not found") ||
                        message.includes("404")
                    ) {
                        setShowOnboarding(true);
                    } else {
                        setProfileError(
                            "Unable to connect to your learning dashboard. Please check your backend."
                        );
                    }
                }

            } finally {

                if (!cancelled) {
                    setProfileLoading(false);
                }
            }
        };

        loadUserDashboard();

        return () => {
            cancelled = true;
        };

    }, [user]);

    // REGISTER NEW USER
    const handleOnboardingSubmit = async (userData) => {

        setProfileLoading(true);
        setProfileError("");

        try {

            await api.register({ ...userData, user_id: user.uid });

            const dashboardData = await api.getDashboard(user.uid);

            setDashboard(dashboardData);
            setShowOnboarding(false);
            setActivePage("home");

        } catch (error) {

            console.error("Registration error:", error);

            setProfileError(
                error.message || "Unable to create your learning profile."
            );

        } finally {
            setProfileLoading(false);
        }
    };

    // NAVIGATION
    const handleNavigation = (page, category = "") => {
        setSelectedCategory(page === "categories" ? category : "");
        setLearningTab(page === "learning" && category ? category : "overview");
        setActivePage(page);
        setSelectedTalk(null);
        setInlineVideoId(null);

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    };

    // AUTHENTICATION LOADING
    if (authLoading) {
        return (
            <div className="profile-loading">
                Loading TED AI...
            </div>
        );
    }

    // LOGIN / SIGNUP
    if (!user) {

        return showSignup ? (

            <Signup
                onSwitchToLogin={() => setShowSignup(false)}
            />

        ) : (

            <Login
                onSwitchToSignup={() => setShowSignup(true)}
            />

        );
    }

    // PROFILE LOADING
    if (profileLoading && !showOnboarding) {
        return (
            <div className="profile-loading">
                <h2>Preparing Your Learning Experience</h2>
                <p>
                    Loading your personalized TED AI dashboard...
                </p>
            </div>
        );
    }

    // NEW USER ONBOARDING
    if (showOnboarding) {
        return (
            <Onboarding
                user={user}
                onSubmit={handleOnboardingSubmit}
                loading={profileLoading}
                error={profileError}
            />
        );
    }

    // BACKEND ERROR
    if (profileError && !dashboard) {
        return (
            <div className="profile-loading">
                <h2>Unable to Load Your Dashboard</h2>
                <p>{profileError}</p>

                <button onClick={() => window.location.reload()}>Try Again</button>
                <button onClick={handleLogout}>Sign out</button>
            </div>
        );
    }

    // MAIN APPLICATION
    return (
        <div className="learning-layout">

            {/* TOP NAVIGATION */}
            <Navbar
                activePage={activePage}
                onNavigate={handleNavigation}
                user={user}
                onLogout={handleLogout}
            />

            <InlineVideoContext.Provider value={{ activeId: inlineVideoId, start: startInlineVideo, stop: stopInlineVideo, user, onRecorded: refreshActivity }}>
            <main className="app-main">

                {/* SHARED TED VIDEO PLAYER */}
                {selectedTalk && (
                    <section className="video-section" id="ted-player">

                        <p className="subtitle">
                            NOW PLAYING
                        </p>

                        <h2>{selectedTalk.title}</h2>

                        <p className="speaker">
                            By {
                                selectedTalk.speaker_name ||
                                selectedTalk.speaker ||
                                "Unknown Speaker"
                            }
                        </p>

                        {getTedEmbedUrl(
                            selectedTalk.Link || selectedTalk.link
                        ) ? (

                            <div className="video-container">
                                <iframe
                                    src={getTedEmbedUrl(
                                        selectedTalk.Link || selectedTalk.link
                                    )}
                                    title={selectedTalk.title}
                                    allow="autoplay; fullscreen; picture-in-picture"
                                    allowFullScreen
                                    loading="lazy"
                                />
                            </div>

                        ) : (

                            <p>TED video link is missing or invalid.</p>

                        )}

                        {getTedEmbedUrl(selectedTalk.Link || selectedTalk.link) && (
                            <a
                                href={
                                    selectedTalk.Link ||
                                    selectedTalk.link
                                }
                                target="_blank"
                                rel="noopener noreferrer"
                                className="ted-link"
                            >
                                Watch on Original TED Website
                            </a>
                        )}

                        <TalkActions key={`${user.uid}:${selectedTalk.title}:${selectedTalk.speaker_name || selectedTalk.speaker || ""}`} user={user} talk={selectedTalk} onRecorded={refreshActivity} />

                        <div className="talk-details">

                            <h3>About This Talk</h3>

                            <p>
                                {selectedTalk.about_talk ||
                                    "No description available."}
                            </p>

                            <h3>About the Speaker</h3>

                            <p>
                                {selectedTalk.about_speaker ||
                                    "No speaker information available."}
                            </p>

                            <h3>Topics</h3>

                            <p>
                                {selectedTalk.tags ||
                                    "No tags available."}
                            </p>

                        </div>

                        <button
                            className="close-button"
                            onClick={() => setSelectedTalk(null)}
                        >
                            Close Video
                        </button>

                    </section>
                )}


                {/* HOME PAGE */}
                {activePage === "home" && (
                    <Home
                        user={user}
                        dashboard={dashboard}
                        recommendations={
                            Array.isArray(dashboard?.recommendations)
                                ? dashboard.recommendations
                                : dashboard?.recommendations?.recommendations || []
                        }
                        onVideoSelect={handleVideoSelect}
                        onNavigate={handleNavigation}
                    />
                )}

                {/* CATEGORIES PAGE */}
                {activePage === "categories" && (
                    <Categories
                        selectedCategory={selectedCategory}
                        onVideoSelect={handleVideoSelect}
                    />
                )}

                {/* MY LEARNING PAGE */}
                {activePage === "learning" && (
                    <MyLearning
                        activityVersion={activityVersion}
                        initialTab={learningTab}
                        onActivity={refreshActivity}
                        user={user}
                        dashboard={dashboard}
                        onVideoSelect={handleVideoSelect}
                    />
                )}

                {/* AI ASSISTANT PAGE */}
                {activePage === "assistant" && (
                    <AIAssistant key={user.uid} user={user} onVideoSelect={handleVideoSelect} />
                )}

                {activePage === "profile" && (
                    <Profile user={user} onUpdated={async () => {
                        setDashboard(await api.getDashboard(user.uid));
                    }} />
                )}


            </main>
            </InlineVideoContext.Provider>

        </div>
    );
}

export default App;
