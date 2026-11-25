import Header from "./components/Header";
import Signup from "./components/Signup";
import { auth } from "./firebase";
import { onAuthStateChanged, signOut } from "firebase/auth";
import Login from "./components/Login";

console.log(
  "Firebase Connected:",
  auth.app.options.projectId
);
import { useState, useEffect } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

// =====================================
// CONVERT TED URL INTO EMBED URL
// =====================================

const getTedEmbedUrl = (link) => {
if (!link) return null;

try {
const url = new URL(link);
const match = url.pathname.match(/\/talks\/([^/]+)/);

if (!match) return null;

return `https://embed.ted.com/talks/${match[1]}`;

} catch (error) {
console.error("Invalid TED URL:", error);
return null;
}
};

const categoryImages = {
  "AI & Machine Learning":
    "https://images.unsplash.com/photo-1485827404703-89b55fcc595e?w=800",

  "Finance & Economics":
    "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=800",

  "Science & Research":
    "https://images.unsplash.com/photo-1532094349884-543bc11b234d?w=800",

  "Health & Medicine":
    "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800",

  "Psychology & Human Behavior":
    "https://images.unsplash.com/photo-1559757175-0eb30cd8c063?w=800",

  "Education & Learning":
    "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?w=800",

  "Environment & Climate":
    "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?w=800",

  "Society & Culture":
    "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=800",

  "Technology & Innovation":
    "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800",

  "Art, Creativity & Design":
    "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=800",

  "Other":
    "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=800"
};

function App() {
const [query, setQuery] = useState("");
const [talks, setTalks] = useState([]);
const [selectedTalk, setSelectedTalk] = useState(null);

const [categories, setCategories] = useState([]);
const [activeCategory, setActiveCategory] = useState(null);

const [loading, setLoading] = useState(false);
const [categoryLoading, setCategoryLoading] = useState(false);
const [error, setError] = useState("");

const [categoryOffset, setCategoryOffset] = useState(0);
const [totalCategoryTalks, setTotalCategoryTalks] = useState(0);

const [user, setUser] = useState(null);
const [showSignup, setShowSignup] = useState(false);
const handleLogout = async () => {
  try {
    await signOut(auth);
  } catch (error) {
    console.error("Logout error:", error);
    alert("Unable to logout. Please try again.");
  }
};

const [authLoading, setAuthLoading] = useState(true);

const LIMIT = 20;

// =====================================
// LOAD CATEGORIES ON HOMEPAGE
// =====================================

useEffect(() => {
const fetchCategories = async () => {
try {
const response = await fetch(`${API_URL}/categories`)

    if (!response.ok) {
      throw new Error("Unable to load categories.");
    }

    const data = await response.json();

    setCategories(data.categories || []);
  } catch (err) {
    console.error("Category loading error:", err);
    setError("Unable to load categories. Check your backend.");
  }
};

fetchCategories();

}, []);

useEffect(() => {
  const unsubscribe = onAuthStateChanged(auth, (currentUser) => {
    setUser(currentUser);
    setAuthLoading(false);
  });

  return () => unsubscribe();
}, []);

// =====================================
// SEARCH TED TALKS USING HYBRID V2
// =====================================

const handleSearch = async (e) => {
e.preventDefault();

if (!query.trim()) {
  setError("Please enter a TED Talk title or topic.");
  return;
}

setLoading(true);
setError("");

setTalks([]);
setSelectedTalk(null);
setActiveCategory(null);

try {
  const response = await fetch(
    `${API_URL}/search?query=${encodeURIComponent(query)}&n=5`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      data.detail || "Unable to get recommendations."
    );
  }

  setTalks(data.recommendations || []);

  if (!data.recommendations?.length) {
    setError("No recommendations found.");
  }

  window.scrollTo({
    top: 500,
    behavior: "smooth"
  });
} catch (err) {
  console.error("Search error:", err);
  setError(err.message || "Backend connection failed.");
} finally {
  setLoading(false);
}

};

// =====================================
// LOAD TALKS FROM SELECTED CATEGORY
// =====================================

const handleCategoryClick = async (categoryName) => {
setActiveCategory(categoryName);

setTalks([]);
setSelectedTalk(null);
setError("");

setCategoryLoading(true);
setCategoryOffset(0);

try {
  const response = await fetch(
    `${API_URL}/category/${encodeURIComponent(categoryName)}?limit=${LIMIT}&offset=0`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Unable to load category.");
  }

  setTalks(data.talks || []);
  setTotalCategoryTalks(data.total_talks || 0);

  window.scrollTo({
    top: 500,
    behavior: "smooth"
  });
} catch (err) {
  console.error("Category error:", err);
  setError(err.message || "Unable to load category talks.");
} finally {
  setCategoryLoading(false);
}

};

// =====================================
// LOAD MORE CATEGORY TALKS
// =====================================

const handleLoadMore = async () => {
if (!activeCategory) return;

const nextOffset = categoryOffset + LIMIT;

setCategoryLoading(true);
setError("");

try {
  const response = await fetch(
    `${API_URL}/category/${encodeURIComponent(activeCategory)}?limit=${LIMIT}&offset=${nextOffset}`
  );

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Unable to load more talks.");
  }

  setTalks((previousTalks) => [
    ...previousTalks,
    ...(data.talks || [])
  ]);

  setCategoryOffset(nextOffset);
} catch (err) {
  console.error("Load more error:", err);
  setError(err.message || "Unable to load more talks.");
} finally {
  setCategoryLoading(false);
}

};

// =====================================
// FORMAT VIEWS
// =====================================

const formatViews = (views) => {
const count = Number(
String(views || "0").replace(/,/g, "")
);

return Number.isFinite(count)
  ? count.toLocaleString()
  : "N/A";

};

// =====================================
// RETURN TO HOMEPAGE
// =====================================

const handleHome = () => {
setActiveCategory(null);
setTalks([]);
setSelectedTalk(null);
setError("");
setQuery("");

window.scrollTo({
  top: 0,
  behavior: "smooth"
});

};

// =====================================
// RENDER WEBSITE
// =====================================
if (authLoading) {
  return <div>Loading TED AI...</div>;
}

if (!user) {
  return showSignup ? (
    <Signup onSwitchToLogin={() => setShowSignup(false)} />
  ) : (
    <Login onSwitchToSignup={() => setShowSignup(true)} />
  );
}
return (
<div className="app">
<Header
  user={user}
  onLogout={handleLogout}
/>

  {/* HERO SECTION */}

  <section className="hero">

    <p className="subtitle">
      DISCOVER • LEARN • EXPLORE
    </p>

    <h1>
      Discover Ideas
      <br />
      Worth <span>Sharing.</span>
    </h1>

    <p className="hero-description">
      Discover your next favourite TED Talk using intelligent
      AI-powered recommendations.
    </p>

    {/* SEARCH BAR */}

    <form className="search-box" onSubmit={handleSearch}>

      <input
        type="text"
        placeholder="Search by title, topic, or natural-language question..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />

      <button type="submit" disabled={loading}>
        {loading ? "Searching..." : "Find Talks"}
      </button>

    </form>

    {error && (
      <p className="error">
        {error}
      </p>
    )}

  </section>

  {/* CATEGORY HOMEPAGE */}

  {!activeCategory && talks.length === 0 && (

    <section className="categories-section">

      <div className="section-heading">

        <div>
          <p className="subtitle">
            EXPLORE BY INTEREST
          </p>

          <h2>
            Explore TED Talk Categories
          </h2>
        </div>

        <span>
          {categories.length} Categories
        </span>

      </div>

      {categories.length === 0 ? (

        <p className="loading-message">
          Loading categories...
        </p>

      ) : (

        <div className="category-grid">

          {categories.map((category, index) => (

          <div
            className={`category-card ${
              category.name === "Other" ? "other-category" : ""
            }`}
            key={category.name}
            style={{
              backgroundImage: `
              linear-gradient(
              90deg,
             rgba(5, 10, 20, 0.92),
             rgba(5, 10, 20, 0.45)
             ),
             url("${categoryImages[category.name]}")
             `,
             backgroundSize: "cover",
             backgroundPosition: "center"
            }}
            onClick={() => handleCategoryClick(category.name)}
          >

              <div className="category-number">
                {String(index + 1).padStart(2, "0")}
              </div>

              <h3>
                {category.name}
              </h3>

              <p>
                {category.total_talks} TED Talks
              </p>

              <span className="category-arrow">
                Explore →
              </span>

            </div>

          ))}

        </div>

      )}

    </section>

  )}

  {/* TED VIDEO PLAYER */}

  {selectedTalk && (

    <section className="video-section">

      <p className="subtitle">
        NOW PLAYING
      </p>

      <h2>
        {selectedTalk.title}
      </h2>

      <p className="speaker">
        By {selectedTalk.speaker_name || "Unknown Speaker"}
      </p>

      {getTedEmbedUrl(selectedTalk.Link) ? (

        <div className="video-container">

          <iframe
            src={getTedEmbedUrl(selectedTalk.Link)}
            title={selectedTalk.title}
            allow="autoplay; fullscreen; picture-in-picture"
            allowFullScreen
            loading="lazy"
          />

        </div>

      ) : (

        <div className="video-error">
          <p>
            TED video link is missing or invalid.
          </p>
        </div>

      )}

      {/* ORIGINAL TED LINK */}

      {selectedTalk.Link && (

        <a
          href={selectedTalk.Link}
          target="_blank"
          rel="noopener noreferrer"
          className="ted-link"
        >
          Watch on Original TED Website ↗
        </a>

      )}

      {/* SPEAKER INFORMATION */}

      <div className="talk-details">

        <h3>
          About the Speaker
        </h3>

        <p>
          {selectedTalk.about_speaker ||
            "No speaker information available."}
        </p>

        <h3>
          About This Talk
        </h3>

        <p>
          {selectedTalk.about_talk ||
            "No talk description available."}
        </p>

        <h3>
          Topics
        </h3>

        <p>
          {selectedTalk.tags || "No tags available."}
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

  {/* RECOMMENDATIONS / CATEGORY TALKS */}

  {talks.length > 0 && (

    <section className="recommendations">

      <div className="section-heading">

        <div>

          <p className="subtitle">
            {activeCategory
              ? "EXPLORE CATEGORY"
              : "POWERED BY HYBRID V2"}
          </p>

          <h2>
            {activeCategory
              ? activeCategory
              : "Recommended Talks"}
          </h2>

        </div>

        <span>
          {activeCategory
            ? `${talks.length} / ${totalCategoryTalks} Talks`
            : `${talks.length} Talks Found`}
        </span>

      </div>

      {activeCategory && (

        <button
          className="back-button"
          onClick={handleHome}
        >
          ← Back to Categories
        </button>

      )}

      {/* TALK CARDS */}

      <div className="talk-grid">

        {talks.map((talk, index) => (

          <div
            className="talk-card"
            key={`${talk.title}-${index}`}
          >

            <div className="card-top">

              <span className="talk-number">
                {String(index + 1).padStart(2, "0")}
              </span>

              {!activeCategory && (
                <span className="similarity">
                  {(Number(talk.similarity_score || 0) * 100).toFixed(1)}%
                  Match
                </span>
              )}

            </div>

            <h3>
              {talk.title}
            </h3>

            {/* MINI TED VIDEO PLAYER */}

            {getTedEmbedUrl(talk.Link) && (

              <div className="mini-video-container">

                <iframe
                  src={getTedEmbedUrl(talk.Link)}
                  title={talk.title}
                  allow="autoplay; fullscreen; picture-in-picture"
                  allowFullScreen
                  loading="lazy"
                />

              </div>

            )}

            <p className="speaker">
              By {talk.speaker_name || "Unknown Speaker"}
            </p>

            <p className="description">

              {talk.about_talk
                ? talk.about_talk.length > 180
                  ? talk.about_talk.substring(0, 180) + "..."
                  : talk.about_talk
                : talk.about_speaker
                  ? talk.about_speaker.length > 180
                    ? talk.about_speaker.substring(0, 180) + "..."
                    : talk.about_speaker
                  : "Talk information unavailable."}

            </p>

            <div className="talk-info">

              <span>
                👁 {formatViews(talk.views)} views
              </span>

              <span>
                {activeCategory
                  ? "TED Talk"
                  : "🎯 Hybrid V2"}
              </span>

            </div>

            <div className="talk-tags">
              {talk.tags || ""}
            </div>

            {/* WATCH VIDEO BUTTON */}

            <button
              className="watch-button"
              onClick={() => {

                setSelectedTalk(talk);

                window.scrollTo({
                  top: 0,
                  behavior: "smooth"
                });

              }}
            >
              ▶ Watch Talk
            </button>

          </div>

        ))}

      </div>

      {/* LOAD MORE */}

      {activeCategory && talks.length < totalCategoryTalks && (

        <div className="load-more-container">

          <button
            className="load-more-button"
            onClick={handleLoadMore}
            disabled={categoryLoading}
          >
            {categoryLoading ? "Loading..." : "Load More Talks"}
          </button>

        </div>

      )}

    </section>

  )}

  {/* LOADING MESSAGE */}

  {categoryLoading && talks.length === 0 && (

    <p className="loading-message">
      Loading TED Talks...
    </p>

  )}

  {/* FOOTER */}

  <footer>

    <h3>
      TEDTalks Recommender
    </h3>

    <p>
      Powered by Hybrid V2 Recommendation Model
    </p>

    <p>
      React • FastAPI • TF-IDF • Word2Vec • BERT
    </p>

  </footer>

</div>

);
}

export default App;