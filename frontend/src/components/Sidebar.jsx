import {
    Brain,
    LayoutDashboard,
    Compass,
    Sparkles,
    Route,
    CalendarDays,
    ChartNoAxesCombined,
    Bot,
    Heart,
    ChevronLeft,
} from "lucide-react";

import "./Sidebar.css";

const navigation = [
    {
        section: "OVERVIEW",
        items: [
            { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
            { id: "discover", label: "Discover Talks", icon: Compass },
            { id: "recommendations", label: "For You", icon: Sparkles },
        ],
    },
    {
        section: "MY LEARNING",
        items: [
            { id: "learning-path", label: "Learning Path", icon: Route },
            { id: "daily-planner", label: "Daily Planner", icon: CalendarDays },
            { id: "progress", label: "My Progress", icon: ChartNoAxesCombined },
            { id: "interests", label: "My Interests", icon: Heart },
        ],
    },
    {
        section: "AI TOOLS",
        items: [
            { id: "ai-assistant", label: "AI Assistant", icon: Bot },
        ],
    },
];

function Sidebar({ activePage, onNavigate, collapsed = false, onToggle }) {
    return (
        <aside className={`sidebar ${collapsed ? "sidebar-collapsed" : ""}`}>
            <div className="sidebar-brand">
                <div className="sidebar-logo">
                    <Brain size={25} />
                </div>

                {!collapsed && (
                    <div className="sidebar-brand-text">
                        <h2>TED AI</h2>
                        <span>PERSONAL LEARNING</span>
                    </div>
                )}

                {onToggle && (
                    <button
                        className="sidebar-toggle"
                        onClick={onToggle}
                        title="Toggle sidebar"
                    >
                        <ChevronLeft size={18} />
                    </button>
                )}
            </div>

            <nav className="sidebar-navigation">
                {navigation.map((group) => (
                    <div className="nav-group" key={group.section}>
                        {!collapsed && (
                            <p className="nav-section-title">{group.section}</p>
                        )}

                        {group.items.map((item) => {
                            const Icon = item.icon;

                            return (
                                <button
                                    key={item.id}
                                    className={`nav-item ${
                                        activePage === item.id ? "active" : ""
                                    }`}
                                    onClick={() => onNavigate(item.id)}
                                    title={collapsed ? item.label : ""}
                                >
                                    <Icon size={20} strokeWidth={1.8} />
                                    {!collapsed && <span>{item.label}</span>}
                                </button>
                            );
                        })}
                    </div>
                ))}
            </nav>

            {!collapsed && (
                <div className="sidebar-bottom">
                    <div className="sidebar-tip">
                        <Sparkles size={20} />
                        <h4>Keep Learning</h4>
                        <p>Small steps every day lead to big achievements.</p>
                    </div>

                    <p className="sidebar-version">TED AI · Learning Platform</p>
                </div>
            )}
        </aside>
    );
}

export default Sidebar;
