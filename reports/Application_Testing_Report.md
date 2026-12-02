# Application Testing Report

## Personalized TED Talks Recommendation System Using Machine Learning

**Project repository:**
https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender\
**Testing date:** 2 December 2026\
**Application:** Streamlit\
**Test environment:** Windows PowerShell, Python 3.14.4, project virtual
environment (`.venv`)

## 1. Objective

This report documents testing performed for the Personalized TED Talks
Recommendation System. It distinguishes previously recorded project
validation results, user-performed manual application checks, and checks
confirmed in the clean virtual environment on 2 December 2026.

## 2. Test Environment and Dependency Verification

A project-specific virtual environment was created and activated:

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

The pinned dependencies were installed using:

``` powershell
python -m pip install -r requirements.txt
```

Installation completed successfully. The required packages were:

  Package          Version
  -------------- ---------
  NumPy              2.5.5
  Pandas             3.1.1
  Scikit-learn       1.9.1
  SciPy             1.18.1
  Matplotlib        3.11.2
  Seaborn           0.13.2
  Joblib             1.6.0
  Streamlit         1.67.0

Dependency consistency was checked with `python -m pip check`.

**Observed result:** `No broken requirements found.`

## 3. Dataset and Preprocessing Validation

Previously recorded project validation results:

  Validation item                       Recorded result
  ------------------------------------- -----------------
  TED talks                             1,203
  Original fields                       14
  Missing values in original fields     None reported
  Duplicate talk IDs/titles             None reported
  User records                          12,605
  Favorite interactions                 134,533
  Matched user-talk interactions        129,633
  Duplicate interaction pairs removed   4,900
  User-item matrix shape                12,605 × 1,203
  User-item matrix sparsity             99.15%

The cleaned talk dataset used by the application contains 1,203 talks.
These figures are recorded project results, not newly recomputed during
the 2 December environment check.

## 4. Model and Recommendation Evaluation

The project evaluated three model configurations using Precision@10,
Recall@10, NDCG@10 and MAP@10.

  Metric           Content-based   Collaborative   Hybrid
  -------------- --------------- --------------- --------
  Precision@10            0.0164          0.0242   0.0236
  Recall@10               0.0845          0.1011   0.1149
  NDCG@10                 0.0543          0.0686   0.0771
  MAP@10                  0.0365          0.0449   0.0527

Hybrid recorded the highest Recall@10, NDCG@10 and MAP@10. Collaborative
filtering recorded the highest Precision@10. Hybrid was selected as the
initial final candidate based on its overall ranking performance across
these metrics.

The project also recorded successful execution of
`notebooks/26_verify_milestone3.py`.

## 5. Application Features Covered

The Streamlit application provides: - **Home:** Application landing
page. - **Explore Talks:** Search using talk metadata and
transcript-based matching. - **Recommendations:** Access to
recommendation methods. - **About:** Project description and
recommendation technique information.

The four implemented recommendation methods are: 1. Content-Based
Filtering 2. Interest-Based Recommendations 3. Collaborative Filtering
4. Hybrid Recommendation

Recommendation cards display talk information and a TED Talk watch link.
Explanations are provided where implemented.

## 6. Manual Application Test Cases

The following checks were performed by the user and reported as
completed during the project testing process. These are manual checks,
not automated unit tests.

  -------------------------------------------------------------------------------------
  Test ID        Test scenario      Expected result   Reported           Status
                                                      observation        
  -------------- ------------------ ----------------- ------------------ --------------
  APP-01         Launch Streamlit   App opens in      App opened at      Pass
                 app                browser           `localhost:8501`   
                                                      in clean `.venv`   

  APP-02         Open Home          Home page loads   User confirmed     Pass
                                                      page was working   

  APP-03         Open Explore Talks Search interface  User confirmed     Pass
                                    loads             page was working   

  APP-04         Search             Matching talks    Results were       Pass
                 `technology`       appear            previously         
                                                      observed           

  APP-05         Search `Brian Cox` Relevant matching 25 results         Pass
                                    talks appear      previously         
                                                      observed           

  APP-06         Search             Matching talks    645 results        Pass
                 `climate change`   appear            previously         
                                                      observed           

  APP-07         Search `xyzabc123` No matching talks 0 results          Pass
                                    appear            previously         
                                                      observed           

  APP-08         Content-based      Results appear    Results displayed; Pass
                 recommendations    for selected talk selected-talk      
                                                      exclusion checked  

  APP-09         Interest-based     Results reflect   Results displayed  Pass
                 recommendations    selected          for selected       
                                    interests         interest           

  APP-10         Collaborative      Results appear    Results displayed  Pass
                 recommendations    for selected      for selected       
                                    profile           historical profile 

  APP-11         Hybrid             Combined          Results displayed; Pass
                 recommendations    recommendations   content-weight     
                                    appear            control exercised  

  APP-12         Navigation         Pages can be      User confirmed all Pass
                                    opened            four pages were    
                                                      working            

  APP-13         TED Talk links     Links open        Links checked      Pass
                                    corresponding     during manual      
                                    talks             testing            
  -------------------------------------------------------------------------------------

**Evidence note:** These statuses reflect user-reported manual testing
and previously shared screenshots/results. They do not represent
independent automated execution. Search counts and individual
observations are retained from the earlier manual test session.

## 7. Clean-Environment Smoke Test

On 2 December 2026, the application was launched after installing pinned
dependencies into `.venv`:

``` powershell
python -m streamlit run app.py
```

Observed: - Streamlit opened the application at `localhost:8501`. - The
About page rendered with TED TALKS branding and project description. -
The user subsequently confirmed that Home, Explore Talks and
Recommendations were also working in the new environment. -
`pip install -r requirements.txt` completed successfully. - `pip check`
returned `No broken requirements found.`

**Result:** Clean-environment installation and basic application launch
passed according to the terminal output and user confirmation.

## 8. Known Limitations and Items to Recheck

1.  **Search score display:** Earlier testing showed a metadata search
    result such as `Brian Cox` with a score of `0.0000`. Confirm that
    the score is clearly labelled and does not imply transcript
    similarity when it is not applicable.
2.  **Search refresh behaviour:** An earlier manual test reported that
    the first click could show the previous query's results, with the
    new results appearing on a subsequent click. A revised application
    file was prepared. Recheck this behaviour in the current version
    before deployment.
3.  **Deployment environment:** The clean environment was tested on
    Windows with Python 3.14.4. Verify compatibility with the target
    hosting environment's Python version.
4.  **Model and data assets:** Confirm that all required processed data
    and model files are available to the deployed application. Avoid
    including unnecessary raw or backup datasets in the deployment
    repository.
5.  **Automated testing:** The checks documented here are mainly project
    validation scripts and manual UI checks. A dedicated automated test
    suite is not documented in this report.

## 9. Overall Result

Recorded dataset and model-evaluation milestones provide evidence for
the project's data preparation and recommendation performance. Manual
application testing covered search, the four recommendation methods,
navigation and TED Talk links. On 2 December 2026, pinned dependencies
installed successfully in a clean virtual environment, `pip check`
reported no broken requirements, and the Streamlit application launched
successfully.

The project can proceed to deployment preparation, subject to reviewing
the limitations and confirming the final current code and required
assets.

