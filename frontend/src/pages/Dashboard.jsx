import {
    Clock,
    BookOpen,
    Target,
    TrendingUp,
    PlayCircle,
    ArrowRight,
    Sparkles,
    CalendarDays,
    Route,
    Bot,
} from "lucide-react";

import "./Dashboard.css";

function Dashboard({ user, dashboard, onNavigate, onVideoSelect }) {
    if (!dashboard) {
        return <div className="dashboard-loading">Loading your dashboard...</div>;
    }

    const profile = dashboard.profile || {};
    const recommendationData = dashboard.recommendations || {};
    const recommendations = recommendationData.recommendations || [];

    const learningPathData = dashboard.learning_path || {};
    const learningStages = learningPathData.learning_path || [];

    const progressData = dashboard.progress?.overall_progress || {};
    const adaptiveData = dashboard.adaptive_learning || {};

    const userName =
        user?.displayName?.split(" ")[0] || "Learner";

    const completedTasks = progressData.completed_tasks || 0;
    const totalTasks = progressData.total_tasks || 0;
    const completion = progressData.completion_percentage || 0;
    const learningMinutes = progressData.total_learning_minutes || 0;

    const stats = [
        {
            label: "Learning Stages",
            value: learningPathData.total_stages || 0,
            detail: "Your personalized roadmap",
            icon: Route,
        },
        {
            label: "Completed Tasks",
            value: completedTasks,
            detail: `${totalTasks} total tracked tasks`,
            icon: Target,
        },
        {
            label: "Learning Time",
            value: `${learningMinutes} min`,
            detail: `${progressData.total_learning_hours || 0} hours recorded`,
            icon: Clock,
        },
        {
            label: "Overall Progress",
            value: `${completion}%`,
            detail: "Based on completed tasks",
            icon: TrendingUp,
        },
    ];

    const formatViews = (views) => {
        if (!views) return "Views unavailable";
        return `${views} views`;
    };

    return (
        <div className="dashboard-page">

            {/* Welcome Section */}
            <section className="dashboard-welcome">
                <div>
                    <span className="welcome-label">
                        <Sparkles size={15} /> YOUR LEARNING SPACE
                    </span>

                    <h1>
                        Welcome back, {userName}!
                    </h1>

                    <p>
                        Continue your learning journey and discover
                        ideas worth spreading.
                    </p>

                    <div className="learning-goal">
                        <Target size={17} />
                        <span>
                            Goal: {profile.learning_goal || "Build your learning profile"}
                        </span>
                    </div>
                </div>

                <div className="welcome-illustration">
                    <BrainIcon />
                </div>
            </section>

            {/* Statistics */}
            <section className="dashboard-stats">
                {stats.map((stat) => {
                    const Icon = stat.icon;

                    return (
                        <div className="stat-card" key={stat.label}>
                            <div className="stat-icon">
                                <Icon size={21} />
                            </div>

                            <div>
                                <p>{stat.label}</p>
                                <h2>{stat.value}</h2>
                                <span>{stat.detail}</span>
                            </div>
                        </div>
                    );
                })}
            </section>

            {/* Main Content */}
            <div className="dashboard-main-grid">

                {/* Recommendations */}
                <section className="dashboard-section recommendations-section">
                    <div className="section-heading">
                        <div>
                            <span className="section-eyebrow">PERSONALIZED FOR YOU</span>
                            <h2>Recommended TED Talks</h2>
                            <p>Ideas selected using your learning profile.</p>
                        </div>

                        <button
                            className="text-action"
                            onClick={() => onNavigate("home")}
                        >
                            View all <ArrowRight size={16} />
                        </button>
                    </div>

                    <div className="recommendation-list">
                        {recommendations.slice(0, 4).map((talk, index) => (
                            <article className="recommendation-card" key={`${talk.title}-${index}`}>
                                <div className="talk-number">
                                    {String(index + 1).padStart(2, "0")}
                                </div>

                                <div className="talk-details">
                                    <span className="talk-category">
                                        {talk.categories || "TED Talk"}
                                    </span>

                                    <h3>{talk.title}</h3>

                                    <p>By {talk.speaker_name || "Unknown speaker"}</p>

                                    <div className="talk-meta">
                                        <span>{formatViews(talk.views)}</span>
                                        <span>
                                            Ranking score: {typeof talk.personalization_score === "number" ? talk.personalization_score.toFixed(3) : "—"}
                                        </span>
                                    </div>
                                </div>

                                <a
                                    className="talk-play-button"
                                    href={talk.link}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    title="Watch TED Talk"
                                >
                                    <PlayCircle size={23} />
                                </a>
                            </article>
                        ))}

                        {recommendations.length === 0 && (
                            <p className="dashboard-empty">
                                Your personalized recommendations will appear here.
                            </p>
                        )}
                    </div>
                </section>

                {/* Learning Overview */}
                <section className="dashboard-section learning-overview">
                    <div className="section-heading">
                        <div>
                            <span className="section-eyebrow">YOUR ROADMAP</span>
                            <h2>Learning Path</h2>
                            <p>Your next learning milestones.</p>
                        </div>

                        <button
                            className="icon-action"
                            onClick={() => onNavigate("learning", "path")}
                            title="View learning path"
                        >
                            <ArrowRight size={18} />
                        </button>
                    </div>

                    <div className="roadmap-summary">
                        <div>
                            <strong>{learningPathData.total_stages || 0}</strong>
                            <span>Total stages</span>
                        </div>

                        <div>
                            <strong>{learningPathData.estimated_completion_days || 0}</strong>
                            <span>Estimated days</span>
                        </div>
                    </div>

                    <div className="stage-list">
                        {learningStages.slice(0, 4).map((stage) => (
                            <div className="stage-item" key={stage.stage}>
                                <div className="stage-number">{stage.stage}</div>

                                <div className="stage-info">
                                    <strong>{stage.topic}</strong>
                                    <span>
                                        {stage.level} · {stage.estimated_days} days
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>

                    <button
                        className="full-width-action"
                        onClick={() => onNavigate("learning", "path")}
                    >
                        Explore Learning Path <ArrowRight size={16} />
                    </button>
                </section>
            </div>

            {/* Bottom Section */}
            <div className="dashboard-bottom-grid">

                <section className="dashboard-section progress-overview">
                    <div className="section-heading">
                        <div>
                            <span className="section-eyebrow">YOUR PERFORMANCE</span>
                            <h2>Learning Progress</h2>
                        </div>
                        <Target size={22} className="heading-icon" />
                    </div>

                    <div className="progress-percentage">
                        <strong>{completion}%</strong>
                        <span>Task completion</span>
                    </div>

                    <div className="progress-track">
                        <div
                            className="progress-fill"
                            style={{ width: `${Math.min(100, completion)}%` }}
                        />
                    </div>

                    <div className="progress-footer">
                        <span>{completedTasks} completed</span>
                        <span>{totalTasks} total tasks</span>
                    </div>

                    <button
                        className="full-width-action"
                        onClick={() => onNavigate("learning", "overview")}
                    >
                        View Detailed Progress <ArrowRight size={16} />
                    </button>
                </section>

                <section className="dashboard-section quick-actions">
                    <div className="section-heading">
                        <div>
                            <span className="section-eyebrow">GET STARTED</span>
                            <h2>Quick Actions</h2>
                            <p>What would you like to do today?</p>
                        </div>
                    </div>

                    <button onClick={() => onNavigate("learning", "daily")}>
                        <CalendarDays size={20} />
                        <span>Open Daily Planner</span>
                        <ArrowRight size={17} />
                    </button>

                    <button onClick={() => onNavigate("categories")}>
                        <BookOpen size={20} />
                        <span>Discover TED Talks</span>
                        <ArrowRight size={17} />
                    </button>

                    <button onClick={() => onNavigate("assistant")}>
                        <Bot size={20} />
                        <span>Ask AI Assistant</span>
                        <ArrowRight size={17} />
                    </button>

                </section>
            </div>

            {/* Adaptive Learning Insight */}
            <section className="adaptive-insight">
                <div className="adaptive-icon">
                    <Sparkles size={23} />
                </div>

                <div>
                    <span>AI LEARNING INSIGHT</span>
                    <h3>Your learning journey is being monitored.</h3>
                    <p>
                        {adaptiveData.learning_suggestions?.[0] ||
                            "Complete learning activities to receive personalized suggestions."}
                    </p>
                </div>
            </section>

        </div>
    );
}

function BrainIcon() {
    return <Sparkles size={90} strokeWidth={1.2} />;
}

export default Dashboard;
