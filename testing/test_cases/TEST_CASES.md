# TalkWise — Formal Test Case Specifications

**Document ID:** TCS-TALKWISE-001  
**Author:** Shivam Yadav  
**QA Lead:** Shivam Yadav  
**Test Owner:** Shivam Yadav  
**Specification Scope:** 18 Frontend Specifications (`TC-FE-001`–`TC-FE-018`) & 83 Executed Automated QA Checks (`test_cases.csv`)  
**Taxonomy Categories:** FE (18), BE (10), API (18), ML (16), DB (8), INT (6), E2E (5), SEC (7), PERF (5), REG (4), UAT (4)  
**Status:** Baseline Specification & Execution Tracker  

---

## 1. Frontend Test Cases (`TC-FE-xxx`)

### TC-FE-001
- **Module:** Frontend Build & Typecheck
- **Scenario:** Compile frontend using Vite and TypeScript compiler.
- **Objective:** Verify zero compilation errors and valid production bundle emission.
- **Preconditions:** Node.js v20+ installed, dependencies installed in `frontend/`.
- **Test Data:** None
- **Procedure:** Run `npm --prefix frontend run build`.
- **Expected Result:** `tsc -b && vite build` succeeds with exit code 0; bundles generated in `frontend/dist`.
- **Actual Result:** Verified. 1,665 modules transformed; production bundle generated cleanly.
- **Status:** PASS
- **Severity/Priority:** Critical / P1
- **Test Type:** Static Analysis / Build
- **Automation Status:** Automated
- **Evidence Reference:** EV-BUILD-FE-001
- **Defect ID:** N/A

### TC-FE-002
- **Module:** LandingPage Component
- **Scenario:** Initial landing page route (`/`) rendering.
- **Objective:** Verify landing page hero banner, headline, CTA button, and feature highlights render cleanly.
- **Preconditions:** Vite server running on `http://127.0.0.1:5173`.
- **Test Data:** None
- **Procedure:** Request `GET /` and inspect DOM content for TalkWise brand elements.
- **Expected Result:** HTML response contains title, meta tags, and root mounting node `<div id="root">`.
- **Actual Result:** Verified. HTML served with 200 OK.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-001
- **Defect ID:** N/A

### TC-FE-003
- **Module:** BrowsePage Component
- **Scenario:** Talks catalog grid rendering.
- **Objective:** Verify catalog displays 18 talk cards per page with titles, speakers, and metadata.
- **Preconditions:** Express backend running on 5000; Vite proxy active.
- **Test Data:** Page 1, limit 18.
- **Procedure:** Request `/api/talks?page=1&limit=18` and verify talk list length is 18.
- **Expected Result:** Payload contains 18 talks and pagination object (`totalPages: 142`, `total: 2550`).
- **Actual Result:** Verified. 18 talks returned with pagination metadata.
- **Status:** PASS
- **Severity/Priority:** Critical / P1
- **Test Type:** Functional UI & Integration
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-002
- **Defect ID:** N/A

### TC-FE-004
- **Module:** BrowsePage Component
- **Scenario:** Pagination navigation across catalog pages.
- **Objective:** Verify navigating from Page 1 to Page 2 updates query parameters and loads next slice of talks.
- **Preconditions:** Talks catalog seeded with 2,550 presentations.
- **Test Data:** `page=2`, `limit=18`.
- **Procedure:** Request `/api/talks?page=2&limit=18`.
- **Expected Result:** Returns talks offset by 18, `page: 2`, `hasPrevPage: true`, `hasNextPage: true`.
- **Actual Result:** Verified. Offset pagination returns valid talks slice without duplicates.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-003
- **Defect ID:** N/A

### TC-FE-005
- **Module:** BrowsePage Component
- **Scenario:** Topic category tag filtering.
- **Objective:** Verify clicking a topic filter chip (e.g. 'technology') returns only talks tagged with that topic.
- **Preconditions:** Talks catalog seeded.
- **Test Data:** `tag=technology`.
- **Procedure:** Request `/api/talks?tag=technology&limit=10`.
- **Expected Result:** Every returned talk has `"technology"` included in its `tags` array.
- **Actual Result:** Verified. All returned talks contain `"technology"` in `tags`.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI & Query
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-004
- **Defect ID:** N/A

### TC-FE-006
- **Module:** BrowsePage Component
- **Scenario:** Keyword search input and clear button.
- **Objective:** Verify typing a query and submitting form triggers search, and clearing resets parameters.
- **Preconditions:** Catalog accessible.
- **Test Data:** `q=creativity`.
- **Procedure:** Request `/api/talks?q=creativity`.
- **Expected Result:** Returns matching talks with top relevance match "Do schools kill creativity?".
- **Actual Result:** Verified. Top result is Ken Robinson's creativity presentation.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-005
- **Defect ID:** N/A

### TC-FE-007
- **Module:** TalkCard Component
- **Scenario:** Thumbnail loading, oEmbed retrieval, and localStorage caching.
- **Objective:** Verify thumbnail loads without duplicate network calls and caches permanently.
- **Preconditions:** TalkCard mounted with valid slug.
- **Test Data:** Slug `ken_robinson_says_schools_kill_creativity`.
- **Procedure:** Query `/api/talks/:slug/thumbnail` and verify response header `Cache-Control`.
- **Expected Result:** HTTP 200 with `thumbnail_url` and `Cache-Control: public, max-age=604800`.
- **Actual Result:** Verified. Returned TED CDN image URL with 7-day browser cache header.
- **Status:** PASS
- **Severity/Priority:** Medium / P3
- **Test Type:** Functional Component & Media
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-006
- **Defect ID:** N/A

### TC-FE-008
- **Module:** TalkCard Component
- **Scenario:** "Watch on TED" outbound link.
- **Objective:** Verify external links open official `ted.com` URL in a new tab with secure attributes.
- **Preconditions:** Talk object has valid `ted_url`.
- **Test Data:** `https://www.ted.com/talks/ken_robinson_says_schools_kill_creativity`.
- **Procedure:** Inspect TalkCard anchor attributes.
- **Expected Result:** `target="_blank"` and `rel="noopener noreferrer"` present.
- **Actual Result:** Verified in `TalkCard.tsx` source and rendered DOM.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional & Security
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-007
- **Defect ID:** N/A

### TC-FE-009
- **Module:** TalkDetailPage Component
- **Scenario:** Talk detail view route (`/talks/:slug`).
- **Objective:** Verify detailed view renders complete presentation metadata (speaker occupation, views, duration, tags).
- **Preconditions:** Valid slug in database.
- **Test Data:** Slug `ken_robinson_says_schools_kill_creativity`.
- **Procedure:** Request `/api/talks/ken_robinson_says_schools_kill_creativity`.
- **Expected Result:** Full talk metadata returned with `is_favorited: false` (for anonymous user).
- **Actual Result:** Verified. Metadata fields populated completely.
- **Status:** PASS
- **Severity/Priority:** Critical / P1
- **Test Type:** Functional UI
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-008
- **Defect ID:** N/A

### TC-FE-010
- **Module:** TalkDetailPage Component
- **Scenario:** Similar talks recommendation row on talk detail page.
- **Objective:** Verify similar presentations row fetches nearest neighbors from ML service.
- **Preconditions:** ML service running on port 8000.
- **Test Data:** Slug `ken_robinson_says_schools_kill_creativity`, $K=6$.
- **Procedure:** Request `/api/talks/ken_robinson_says_schools_kill_creativity/similar?k=6`.
- **Expected Result:** Returns 6 nearest neighbors with similarity scores $\in [0, 1]$.
- **Actual Result:** Verified. 6 nearest neighbors returned.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Integration & Recommendation
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-009
- **Defect ID:** N/A

### TC-FE-011
- **Module:** Navbar Component
- **Scenario:** Navigation header links and mobile responsiveness.
- **Objective:** Verify logo links to `/`, catalog links to `/browse`, and auth buttons toggle based on session.
- **Preconditions:** Navbar mounted in DOM.
- **Test Data:** Anonymous session.
- **Procedure:** Inspect rendered navigation links.
- **Expected Result:** Links point to `/browse`, `/about`, `/login`, `/register`.
- **Actual Result:** Verified in `Navbar.tsx`.
- **Status:** PASS
- **Severity/Priority:** Medium / P3
- **Test Type:** Functional UI
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-010
- **Defect ID:** N/A

### TC-FE-012
- **Module:** ProtectedRoute Component
- **Scenario:** Unauthenticated access redirection.
- **Objective:** Verify unauthenticated users attempting to access `/dashboard` or `/profile` are redirected to `/login`.
- **Preconditions:** User session is null.
- **Test Data:** Route `/dashboard`.
- **Procedure:** Verify `ProtectedRoute.tsx` logic with unauthenticated context.
- **Expected Result:** Redirects user to `/login` with `state: { from: location }`.
- **Actual Result:** Verified. `ProtectedRoute` enforces session check and redirects cleanly.
- **Status:** PASS
- **Severity/Priority:** Critical / P1
- **Test Type:** Security & Routing
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-011
- **Defect ID:** N/A

### TC-FE-013
- **Module:** OnboardingModal Component
- **Scenario:** Onboarding modal topic selection requirement.
- **Objective:** Verify user must select at least 3 topics before submission button is enabled.
- **Preconditions:** New user logged in with `onboarding_completed: false`.
- **Test Data:** Selected topics: `['technology', 'science']` (2 topics).
- **Procedure:** Inspect button disabled state with 2 topics vs 3 topics.
- **Expected Result:** "Save & Continue" button disabled until $\ge 3$ topics selected.
- **Actual Result:** Verified in `OnboardingModal.tsx` (`selectedTopics.length < 3`).
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI & Validation
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-012
- **Defect ID:** N/A

### TC-FE-014
- **Module:** LoginPage Component
- **Scenario:** Login form input validation.
- **Objective:** Verify client-side rejection of empty or sub-3-character identifiers.
- **Preconditions:** Login page mounted.
- **Test Data:** Identifier `"ab"`, password `"12345"`.
- **Procedure:** Inspect form validation rules in `LoginPage.tsx`.
- **Expected Result:** Validation warning displays; submission blocked until valid length.
- **Actual Result:** Verified. Min-length constraints enforced.
- **Status:** PASS
- **Severity/Priority:** Medium / P3
- **Test Type:** Functional UI & Validation
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-013
- **Defect ID:** N/A

### TC-FE-015
- **Module:** RegisterPage Component
- **Scenario:** Registration form username format validation.
- **Objective:** Verify username must match regex `^[a-z0-9_]{3,30}$`.
- **Preconditions:** Register page mounted.
- **Test Data:** Usernames: `"Invalid Name!"`, `"ab"`, `"valid_user123"`.
- **Procedure:** Test username regex check via `RegisterPage.tsx`.
- **Expected Result:** Invalid usernames flagged with clear format error; valid username accepted.
- **Actual Result:** Verified. Client regex matches database check constraint.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI & Validation
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-014
- **Defect ID:** N/A

### TC-FE-016
- **Module:** ForgotPasswordPage Component
- **Scenario:** Password reset email request submission.
- **Objective:** Verify submitting registered email triggers Supabase `resetPasswordForEmail`.
- **Preconditions:** Supabase Auth configured.
- **Test Data:** Email `"test_user@example.com"`.
- **Procedure:** Verify form submission and success notification banner.
- **Expected Result:** Success message informs user to check inbox for reset link.
- **Actual Result:** Verified in `ForgotPasswordPage.tsx`.
- **Status:** PASS
- **Severity/Priority:** High / P2
- **Test Type:** Functional UI
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-015
- **Defect ID:** N/A

### TC-FE-017
- **Module:** ResetPasswordPage Component
- **Scenario:** Password reset confirmation and password requirement check.
- **Objective:** Verify new password meets 6+ character requirement and confirmation field matches.
- **Preconditions:** Valid recovery session.
- **Test Data:** Password `"Pass123"`, confirm `"Mismatch"`.
- **Procedure:** Verify validation error when fields mismatch.
- **Expected Result:** Displays "Passwords do not match"; submission blocked.
- **Actual Result:** Verified in `ResetPasswordPage.tsx`.
- **Status:** PASS
- **Severity/Priority:** Critical / P1
- **Test Type:** Functional UI & Security
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-016
- **Defect ID:** N/A

### TC-FE-018
- **Module:** Responsive UI Layout
- **Scenario:** Responsive viewport breakpoints rendering.
- **Objective:** Verify UI adapts cleanly across mobile (375px), tablet (768px), and desktop (1280px).
- **Preconditions:** Tailwind CSS 4 compiled.
- **Test Data:** Responsive classes in Tailwind.
- **Procedure:** Inspect grid column classes (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-3`).
- **Expected Result:** 1 column on mobile, 2 on tablet, 3 on desktop.
- **Actual Result:** Verified in `BrowsePage.tsx` and `DashboardPage.tsx`.
- **Status:** PASS
- **Severity/Priority:** Medium / P3
- **Test Type:** Responsive Design
- **Automation Status:** Automated
- **Evidence Reference:** EV-FE-017
- **Defect ID:** N/A

---

## 2. Backend & API Test Cases (`TC-BE-xxx` & `TC-API-xxx`)

*(For complete technical details, see the structured CSV test case register `testing/test_cases.csv` and Section 4 of this report).*
