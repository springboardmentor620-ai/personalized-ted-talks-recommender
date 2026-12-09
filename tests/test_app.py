"""
Comprehensive Application Test Suite for the TED Talks Discovery App.
Covers Data Integrity, ML Inference & Search, UI Functional Flows, Edge Cases,
HTML/XSS Safety, and Latency Benchmarks.
"""

import os
import ast
import time
import pickle
import unittest
import pandas as pd
from scipy import sparse
from streamlit.testing.v1 import AppTest

APP_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app.py"))


class TestDataAndArtifactsIntegrity(unittest.TestCase):
    """Suite 1: Validates preprocessed dataset schema, URLs, thumbnails, and saved ML models."""

    def test_required_files_exist(self):
        required_paths = [
            "app.py",
            "data/processed/app_catalog.csv",
            "models/tfidf_matrix.npz",
            "models/user_item_matrix.npz",
            ".streamlit/config.toml",
            "requirements.txt",
        ]
        for path in required_paths:
            self.assertTrue(os.path.exists(path), f"Missing required deployment file: {path}")

    def test_dataset_schema_and_clean_urls(self):
        df = pd.read_csv("data/processed/app_catalog.csv")
        self.assertEqual(len(df), 2550)
        for col in ["title", "main_speaker", "description", "tags", "url", "views", "duration_minutes", "ratings", "thumbnail_url", "transcript_excerpt"]:
            self.assertIn(col, df.columns)
        sample_urls = df["url"].astype(str)
        self.assertTrue(all(u.startswith("https://www.ted.com/talks/") and "\n" not in u for u in sample_urls.head(50)))

    def test_thumbnail_coverage_exceeds_90_percent(self):
        df = pd.read_csv("data/processed/app_catalog.csv")
        matched = df["thumbnail_url"].fillna("").astype(str).str.startswith("https://").sum()
        coverage = matched / float(len(df))
        self.assertGreater(coverage, 0.90, f"Expected >90% thumbnail coverage, got {coverage:.2%}")

    def test_model_matrices_dimensions_match_catalog(self):
        tfidf = sparse.load_npz("models/tfidf_matrix.npz")
        user_item = sparse.load_npz("models/user_item_matrix.npz")

        self.assertEqual(tfidf.shape[0], 2550)
        self.assertEqual(user_item.shape[1], 2550)


class TestApplicationEndToEndAndEdgeCases(unittest.TestCase):
    """Suites 2-5: Functional UI, Multi-Video Search, Filters, Security, Edge Cases, and Latency."""

    @classmethod
    def setUpClass(cls):
        """Bootstraps the Streamlit AppTest harness once to test cached runtime performance."""
        t0 = time.perf_counter()
        cls.at = AppTest.from_file(APP_PATH, default_timeout=25)
        cls.at.run()
        cls.cold_start_sec = time.perf_counter() - t0

    def _get_talk_grids(self, app_test):
        import re
        from collections import OrderedDict
        grouped = OrderedDict()
        for h in app_test.get("html"):
            if '<article class="talk-card"' in h.body or 'class="card-footer-inline"' in h.body:
                m = re.search(r'data-grid="([^"]+)"', h.body)
                key = m.group(1) if m else "default"
                grouped.setdefault(key, []).append(h.body)
        return ["".join(chunks) for chunks in grouped.values()]

    def test_01_initial_render_and_no_exceptions(self):
        self.assertFalse(self.at.exception, f"App raised exception on load: {self.at.exception}")
        grids = self._get_talk_grids(self.at)
        self.assertGreaterEqual(len(grids), 2, "Expected Discover & Topic Collection grids")
        # Default discover grid renders 6 recommendation cards
        self.assertEqual(grids[0].count('<article class="talk-card"'), 6)
        self.assertEqual(grids[0].count('class="card-watch-link"'), 6)

    def test_02_html_escaping_and_zero_markdown_codeblock_leak(self):
        for md in self.at.markdown:
            self.assertNotIn("<article", md.value)
            self.assertNotIn('<section class="talk-grid"', md.value)
        grids = self._get_talk_grids(self.at)
        for grid_html in grids:
            self.assertNotIn("<script", grid_html.lower())

    def test_03_speaker_search_returns_multiple_videos(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        at.text_input(key="search_bar_input").set_value("Ken Robinson").run()
        self.assertFalse(at.exception)
        dropdown = at.selectbox(key="search_results_dropdown")
        self.assertGreaterEqual(len(dropdown.options), 4)
        grids = self._get_talk_grids(at)
        self.assertEqual(grids[0].count('<article class="talk-card"'), 6)

    def test_04_semantic_phrase_search_fallback(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        at.text_input(key="search_bar_input").set_value("how to overcome fear and build confidence").run()
        self.assertFalse(at.exception)
        dropdown = at.selectbox(key="search_results_dropdown")
        self.assertGreaterEqual(len(dropdown.options), 10)

    def test_05_empty_and_nonsense_search_edge_case(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        at.text_input(key="search_bar_input").set_value("xyzqwertyuiop_nonexistent_999").run()
        self.assertFalse(at.exception)
        info_msgs = [i.value for i in at.info]
        self.assertTrue(any("No talks matched" in msg for msg in info_msgs))

    def test_06_quick_picks_and_surprise_me_shuffle(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        at.button(key="quick_2").click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["selected_talk"], "The power of vulnerability")

        for btn in at.button:
            if btn.label == "Surprise Me":
                btn.click().run()
                break
        self.assertFalse(at.exception)

    def test_07_watchlist_folders_save_create_and_remove(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        initial_talk = at.session_state["selected_talk"]
        # Save talk to active folder ("Watch Later")
        at.button(key="toggle_watchlist_btn").click().run()
        self.assertFalse(at.exception)
        self.assertIn(initial_talk, at.session_state["watchlist_folders"]["Watch Later"])

        # Create a new custom folder ("AI Study")
        at.text_input(key="new_folder_input").set_value("AI Study").run()
        for btn in at.button:
            if btn.label == "+ Create Folder":
                btn.click().run()
                break
        self.assertFalse(at.exception)
        self.assertIn("AI Study", at.session_state["watchlist_folders"])

        # Switch back to saving/removing in target folder
        at.button(key="toggle_watchlist_btn").click().run()
        self.assertIn(initial_talk, at.session_state["watchlist_folders"]["AI Study"])

        # Verify one-click "+ Add to Watch Later" inside the three-dot (⋮) menu directly on a video card
        at.button(key="dots_wl_home_recs_0").click().run()
        self.assertFalse(at.exception)
        self.assertGreaterEqual(len(at.session_state["watchlist_folders"]["Watch Later"]), 2)

        # Verify direct search+add inside Watchlist Folders tab
        direct_pick = at.selectbox(key="wl_direct_add_talk").value
        at.button(key="wl_direct_add_btn").click().run()
        self.assertFalse(at.exception)
        self.assertIn(direct_pick, at.session_state["watchlist_folders"]["AI Study"])

    def test_08_sidebar_strategy_filters_and_result_count(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        # Change result count slider from 6 to 12
        results_slider = [s for s in at.sidebar.slider if s.label == "Results shown"][0]
        results_slider.set_value(12).run()
        self.assertFalse(at.exception)
        grids = self._get_talk_grids(at)
        self.assertEqual(grids[0].count('<article class="talk-card"'), 12)

        # Switch strategy to Content-Based (TF-IDF) and Collaborative Filtering (SVD)
        at.sidebar.radio[0].set_value("Content-Based (TF-IDF)").run()
        self.assertFalse(at.exception)
        at.sidebar.radio[0].set_value("Collaborative Filtering (SVD)").run()
        self.assertFalse(at.exception)

        # Apply Mood & Duration filters
        mood_box = [sb for sb in at.sidebar.selectbox if sb.label == "Audience mood"][0]
        mood_box.select("Funny").run()
        self.assertFalse(at.exception)
        dur_box = [sb for sb in at.sidebar.selectbox if sb.label == "Talk duration"][0]
        dur_box.select("Quick (< 10 min)").run()
        self.assertFalse(at.exception)

    def test_09_topic_collections_presets_and_home_categories(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        at.button(key="preset_1").click().run()
        self.assertFalse(at.exception)
        self.assertIn("science", at.session_state["topic_selection"])

        # Click Home bottom category button ("Design & Creativity")
        at.button(key="cat_home_2").click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["active_home_category"], "Design & Creativity")

    def test_10_cached_rerun_latency_under_threshold(self):
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        t0 = time.perf_counter()
        at.button(key="quick_1").click().run()
        elapsed = time.perf_counter() - t0
        self.assertFalse(at.exception)
        self.assertLess(elapsed, 3.0, f"Expected cached rerun < 3.0s, took {elapsed:.3f}s")

    def test_11_guest_user_signup_login_and_signout(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            old_env = os.environ.get("TED_USER_STORE_PATH")
            os.environ["TED_USER_STORE_PATH"] = os.path.join(tmpdir, "users.json")
            try:
                at = AppTest.from_file(APP_PATH, default_timeout=25).run()
                self.assertFalse(at.exception)
                self.assertTrue(at.session_state["current_user"]["is_guest"])
                self.assertEqual(at.session_state["current_user"]["display_name"], "Guest")
                self.assertFalse(at.session_state["show_auth_page"])

                # Click sidebar "Login / Sign Up" button to open dedicated auth page
                at.sidebar.button(key="sidebar_open_auth_btn").click().run()
                self.assertFalse(at.exception)
                self.assertTrue(at.session_state["show_auth_page"])

                # Sign up a new user on the dedicated auth page
                at.text_input(key="reg_name_input").set_value("Shaheed Test")
                at.text_input(key="reg_user_input").set_value("shaheed_qa")
                at.text_input(key="reg_pass_input").set_value("secret99")
                signup_btn = [b for b in at.button if b.label == "Create Account"][0]
                signup_btn.click().run()
                self.assertFalse(at.exception)
                self.assertFalse(at.session_state["show_auth_page"])
                self.assertFalse(at.session_state["current_user"]["is_guest"])
                self.assertEqual(at.session_state["current_user"]["username"], "shaheed_qa")

                # Save a talk under signed-in member
                member_talk = at.session_state["selected_talk"]
                at.button(key="toggle_watchlist_btn").click().run()
                self.assertIn(member_talk, at.session_state["watchlist_folders"]["Watch Later"])

                # Sign out back to Guest and verify Guest list stays clean
                at.sidebar.button(key="sidebar_signout_btn").click().run()
                self.assertFalse(at.exception)
                self.assertTrue(at.session_state["current_user"]["is_guest"])
                self.assertNotIn(member_talk, at.session_state["watchlist_folders"]["Watch Later"])

                # Reopen Login / Sign Up page, test invalid password then valid login
                at.sidebar.button(key="sidebar_open_auth_btn").click().run()
                self.assertTrue(at.session_state["show_auth_page"])

                at.text_input(key="login_user_input").set_value("shaheed_qa")
                at.text_input(key="login_pass_input").set_value("wrongpw")
                signin_btn = [b for b in at.button if b.label == "Sign In"][0]
                signin_btn.click().run()
                self.assertTrue(at.session_state["show_auth_page"])
                self.assertTrue(at.session_state["current_user"]["is_guest"])

                at.text_input(key="login_user_input").set_value("shaheed_qa")
                at.text_input(key="login_pass_input").set_value("secret99")
                signin_btn = [b for b in at.button if b.label == "Sign In"][0]
                signin_btn.click().run()
                self.assertFalse(at.exception)
                self.assertFalse(at.session_state["show_auth_page"])
                self.assertFalse(at.session_state["current_user"]["is_guest"])
                self.assertIn(member_talk, at.session_state["watchlist_folders"]["Watch Later"])
            finally:
                if old_env is None:
                    os.environ.pop("TED_USER_STORE_PATH", None)
                else:
                    os.environ["TED_USER_STORE_PATH"] = old_env

    def test_12_ai_assistant_builtin_summary_and_recommendations(self):
        old_flag = os.environ.get("TED_DISABLE_EXTERNAL_AI")
        os.environ["TED_DISABLE_EXTERNAL_AI"] = "1"
        try:
            at = AppTest.from_file(APP_PATH, default_timeout=25).run()
            self.assertFalse(at.exception)

            # Quick summary button of active talk (works with zero API key)
            at.button(key="ai_quick_sum").click().run()
            self.assertFalse(at.exception)
            msgs = at.session_state["assistant_messages"]
            self.assertGreaterEqual(len(msgs), 2)
            self.assertEqual(msgs[-1]["mode"], "Built-in ML")
            self.assertIn("Core Thesis", msgs[-1]["content"])

            # Quick random question button
            at.button(key="ai_random_btn").click().run()
            self.assertFalse(at.exception)
            self.assertGreaterEqual(len(at.session_state["assistant_messages"]), 4)

            # Custom duration-bounded mood prompt via assistant form
            at.text_input(key="ai_user_prompt_input").set_value("Suggest 3 inspiring talks under 10 minutes")
            ask_btn = [b for b in at.button if b.label == "Ask"][0]
            ask_btn.click().run()
            self.assertFalse(at.exception)
            latest = at.session_state["assistant_messages"][-1]
            self.assertTrue(len(latest["talks"]) >= 1)
            self.assertLessEqual(float(latest["talks"][0]["duration_minutes"]), 10.0)

            # Greeting handling should reply conversationally without returning fake catalog hits
            at.text_input(key="ai_user_prompt_input").set_value("hi")
            ask_btn = [b for b in at.button if b.label == "Ask"][0]
            ask_btn.click().run()
            self.assertFalse(at.exception)
            self.assertEqual(at.session_state["assistant_messages"][-1]["talks"], [])

            # Verify bottom-right floating AI Assistant open -> random question -> close flow
            self.assertFalse(at.session_state["show_ai_popup"])
            at.button(key="ai_fab_open_btn").click().run()
            self.assertTrue(at.session_state["show_ai_popup"])
            at.button(key="pop_ai_rand").click().run()
            self.assertFalse(at.exception)
            self.assertGreaterEqual(len(at.session_state["assistant_messages"]), 10)
            at.button(key="pop_ai_close").click().run()
            self.assertFalse(at.session_state["show_ai_popup"])
        finally:
            if old_flag is None:
                os.environ.pop("TED_DISABLE_EXTERNAL_AI", None)
            else:
                os.environ["TED_DISABLE_EXTERNAL_AI"] = old_flag


if __name__ == "__main__":
    unittest.main(verbosity=2)
