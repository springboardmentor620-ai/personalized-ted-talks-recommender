# Deployment Guide

## Personalized TED Talks Recommendation System

This guide explains how to set up the project locally, verify its saved
data and model assets, run the Streamlit application, and prepare a
Streamlit Community Cloud deployment.

> **Deployment status:** The application has been run locally. Public
> Streamlit Community Cloud deployment is not yet confirmed. The GitHub
> repository belongs to the `springboardmentor620-ai` organization, and
> the deployment attempt was blocked because the connected GitHub
> account did not have the required repository administration
> permission. An organization owner or administrator must grant the
> required access or perform the deployment.

------------------------------------------------------------------------

## 1. Project repository

-   Repository:
    `https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender`
-   Student branch: `student/Priya`
-   Main application: `app.py`
-   Dependency file: `requirements.txt`
-   Streamlit configuration: `.streamlit/config.toml`

Use the `student/Priya` branch when working with the student's submitted
implementation. Do not push student changes directly to `main` unless
the project mentor explicitly requests it.

## 2. Prerequisites

Install the following:

-   Git
-   Python
-   Visual Studio Code or another code editor
-   A web browser

The project was run in a local Windows environment using Python 3.14.4
and the dependencies pinned in `requirements.txt`. For another
environment, use a Python version supported by all pinned packages and
by the selected Streamlit hosting platform. If installation fails
because a package does not support the selected Python version, resolve
the compatibility issue deliberately and update the dependency file only
after testing.

## 3. Clone the repository

Open PowerShell or a terminal and run:

``` powershell
git clone --branch student/Priya https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender.git
cd personalized-ted-talks-recommender
```

If the repository is private, GitHub must grant your account access
before cloning.

## 4. Create and activate a virtual environment

On Windows PowerShell:

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the following command for the
current terminal session:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

## 5. Install dependencies

With the virtual environment activated, run:

``` powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

`pip check` should report whether installed packages have dependency
conflicts. If installation or dependency checks fail, record the error
and resolve it before deployment.

## 6. Verify required project assets

The application depends on the saved processed data and model assets in
the repository. Before running the app, confirm that the repository
contains the files expected by the current application code.

Important tracked assets include:

### Processed data

-   `data/processed/complete_talk_mapping.csv`
-   `data/processed/tag_tfidf_matrix.npz`
-   `data/processed/talk_index_mapping.csv`
-   `data/processed/ted_similarity_matrix.npz`
-   `data/processed/ted_talks_app.csv`
-   `data/processed/test_matrix.npz`
-   `data/processed/train_matrix.npz`
-   `data/processed/transcript_tfidf_matrix.npz`
-   `data/processed/unmatched_favorites.csv`
-   `data/processed/user_index_mapping.csv`
-   `data/processed/user_item_matrix.npz`
-   `data/processed/user_talk_interactions.csv`

### Saved models

-   `models/collaborative_svd_model.pkl`
-   `models/hybrid_config.pkl`
-   `models/item_factors.npy`
-   `models/tag_tfidf_vectorizer.pkl`
-   `models/transcript_tfidf_vectorizer.pkl`
-   `models/user_factors.npy`

The exact paths used at runtime are determined by `app.py`. If the
application reports a missing-file error, check that the file exists at
the path expected by the code and that it is included in the checked-out
branch.

Do not remove, rename, regenerate, or replace saved matrices, mappings,
vectorizers, or model files as a deployment workaround. They must remain
compatible with one another.

## 7. Run the application locally

From the repository root, with the virtual environment active, run:

``` powershell
python -m streamlit run app.py
```

Streamlit will display a local address in the terminal and usually open
the application in a browser. If it does not open automatically, copy
the local URL shown in the terminal into your browser.

To stop the application, return to the terminal and press `Ctrl+C`.

## 8. Local verification checklist

Before publishing, verify the application in the same environment in
which it will be demonstrated.

-   [ ] The application starts without a Python traceback.
-   [ ] The Home page loads.
-   [ ] Navigation between Home, Explore Talks, Recommendations, and
    About works.
-   [ ] Search can be tested with a talk title, speaker name, tag, and
    transcript keyword.
-   [ ] A search with no matching result is handled clearly.
-   [ ] Content-based recommendations return results.
-   [ ] Interest/tag-based recommendations return results.
-   [ ] Collaborative recommendations return results for a supported
    user profile.
-   [ ] Hybrid recommendations return results.
-   [ ] The selected or already-liked talk is excluded where the
    interface provides that option.
-   [ ] Changing the recommendation count changes the number of results
    appropriately.
-   [ ] Results do not contain duplicate talks.
-   [ ] Talk titles, speaker names, and TED links are correct.
-   [ ] Recommendation scores and ordering are presented consistently
    with the application logic.
-   [ ] Missing or invalid inputs produce a clear message rather than an
    application crash.
-   [ ] The layout is usable on both desktop and mobile-sized screens.

Record the actual result, any issue, and a screenshot for each test. Do
not mark a test as passed unless it has been performed.

## 9. Streamlit Community Cloud deployment

A public deployment requires the GitHub repository to be accessible to
the GitHub account connected to Streamlit Community Cloud.

1.  Sign in to Streamlit Community Cloud using the GitHub account that
    has access to the project repository.
2.  Confirm that the `springboardmentor620-ai` organization and this
    repository are available to the connected account and authorized
    application.
3.  Select **Create app** in Streamlit Community Cloud.
4.  Choose the repository
    `springboardmentor620-ai/personalized-ted-talks-recommender`.
5.  Select the branch `student/Priya`.
6.  Set the main file path to `app.py`.
7.  Review the advanced settings and select a Python version compatible
    with the packages in `requirements.txt`.
8.  Deploy the app.
9.  After deployment, open the generated public URL and repeat the local
    verification checklist, especially data loading, model loading,
    search, all four recommendation methods, and navigation.

The exact labels in the hosting interface may change.

### Current repository permission blocker

During the deployment attempt, Streamlit reported that the connected
GitHub account did not have admin permissions on the organization
repository. The account's authorized organization access did not include
`springboardmentor620-ai`.

This is a GitHub organization permission issue, not proof of an
application-code failure. Ask the repository owner or organization
administrator to either:

-   grant the connected GitHub account the required repository access
    and authorize the Streamlit GitHub app for the organization, or
-   create and manage the Streamlit Community Cloud deployment from an
    account that already has the required access.

Do not make the repository public or change its ownership/visibility
merely to bypass this issue. Follow the mentor's and organization
owner's access instructions.

## 10. Common troubleshooting

  ----------------------------------------------------------------------------------
  Problem                             What to check
  ----------------------------------- ----------------------------------------------
  `ModuleNotFoundError`               Confirm the virtual environment is active and
                                      install dependencies using
                                      `python -m pip install -r requirements.txt`.

  Dependency conflict                 Run `python -m pip check`; compare the
                                      environment's Python version with package
                                      support.

  Missing CSV, matrix, or model file  Confirm the expected file exists in the
                                      checked-out branch and the path in `app.py` is
                                      correct.

  App works locally but fails after   Inspect the hosting logs for missing assets,
  deployment                          unsupported package/Python versions, and path
                                      or case-sensitivity issues.

  Streamlit cannot access the         Ask the organization/repository administrator
  repository                          to grant the required GitHub and Streamlit app
                                      permissions.

  App starts but recommendations fail Check that the data, mappings, matrices,
                                      vectorizers, and saved model files are all
                                      from the compatible project version.
  ----------------------------------------------------------------------------------

## 11. Deployment record

Complete this section only after deployment has actually occurred.

-   Hosting platform:
-   Deployed branch:
-   Main file:
-   Public application URL:
-   Deployment date:
-   Python runtime:
-   Verification performed:
-   Known deployment issues:

**Current record:** Local Streamlit execution has been performed. Public
deployment remains pending because of the organization repository
permission blocker described above.
