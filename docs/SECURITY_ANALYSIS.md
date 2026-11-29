# SafeLink: Security Analysis

This document covers four things: the security problem SafeLink addresses, the results and performance of the models, security findings about the system itself, and the lessons learned.

## 1. Problem and threat model

**Threat:** phishing websites imitate trusted sites to steal credentials or payment details. They are cheap to create, short-lived and constantly changing, so static blocklists lag behind.

**Defender goal:** classify a site as phishing or legitimate from measurable properties, so that suspicious sites can be flagged before a user enters data.

**What the model sees:** 48 features per site. Some describe the URL (length, dots, dashes, subdomain depth, IP address instead of a domain name, `@` symbol, no HTTPS). Others describe the page (share of external hyperlinks, forms that submit to another domain or by email, iframes, mismatch between the site and the domains it links to).

**Attacker capabilities considered:** the attacker fully controls the page they host (HTML, forms, links, certificates) and can adapt it after seeing how detection works.

## 2. Results and performance

### 2.1 Test-set metrics (2,000 held-out samples, 1,000 per class)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | --- | --- | --- | --- | --- |
| Random Forest | 0.9850 | 0.9850 | 0.9850 | 0.9850 | about 0.999 |
| XGBoost (saved model) | 0.9845 | 0.9831 | 0.9860 | 0.9845 | 0.9987 |
| Decision Tree | 0.9640 | 0.9622 | 0.9660 | 0.9641 | about 0.966 |
| Logistic Regression | 0.9520 | 0.9449 | 0.9600 | 0.9524 | about 0.987 |

These are the project's committed results (`models/all_confusion_matrices.png`, `models/model_comparison.png`, `models/roc_curves_comparison.png`). Accuracy, precision, recall and F1 are computed from the committed confusion matrices. The XGBoost row was also recomputed by loading the committed `best_model.pkl` on the committed test split and matches exactly. The ROC-AUC values for the other three models are read from the plot. A new training run on another machine reproduced the XGBoost numbers exactly (F1 0.9845).

Random Forest and XGBoost are effectively tied: they make 30 and 31 errors out of 2,000, a difference of one sample, which is not meaningful. The saved `best_model.pkl` is the XGBoost model.

### 2.2 Cross-validation (5-fold, stratified, on the 8,000 training rows, F1)

| Model | Mean F1 | Std across folds |
| --- | --- | --- |
| XGBoost | 0.9847 | 0.0024 |
| Random Forest | 0.9780 | 0.0034 |
| Decision Tree | 0.9690 | 0.0051 |
| Logistic Regression | 0.9411 | 0.0037 |

Cross-validation confirms the ranking and shows that XGBoost is slightly ahead of Random Forest (about two fold-standard-deviations), which is more reliable evidence than the single test split.

### 2.3 Error analysis (confusion matrices on the test set)

| Model | True neg. | False pos. | False neg. | True pos. |
| --- | --- | --- | --- | --- |
| Random Forest | 985 | 15 | 15 | 985 |
| XGBoost | 983 | 17 | 14 | 986 |
| Decision Tree | 962 | 38 | 34 | 966 |
| Logistic Regression | 944 | 56 | 40 | 960 |

- A **false negative** (phishing predicted as legitimate) is the dangerous error: the user is told a malicious site is safe. XGBoost misses 14 of 1,000 phishing sites (1.4%).
- A **false positive** (legitimate predicted as phishing) causes friction and loss of trust. XGBoost flags 17 of 1,000 legitimate sites (1.7%).
- In a security setting, recall on the phishing class usually matters more than raw accuracy. The decision threshold could be lowered to trade more false positives for fewer misses.

### 2.4 What the model relies on

Top XGBoost feature importances: `PctExtNullSelfRedirectHyperlinksRT` (0.6405), `PctExtHyperlinks` (0.0940), `FrequentDomainNameMismatch` (0.0499), `InsecureForms` (0.0278), `SubmitInfoToEmail` (0.0255). These are read from the committed `best_model.pkl`.

Observations:

- The strongest signals are **page-content features** (links to external domains, forms that do not submit safely), not URL shape. This matches how phishing kits behave: they copy a real page and route data elsewhere.
- One feature holds 64% of the importance, but in a separate test removing it left performance unchanged (accuracy 0.9845 and F1 0.9845 without it, the same as with it). The remaining features carry the same information, so the model is redundant rather than dependent on a single signal. Importance scores alone would have suggested a single point of failure.

## 3. Findings

### 3.1 Data quality

| Check | Result |
| --- | --- |
| Exact duplicate rows (ignoring `id`) | 419 of 10,000 (4.2%); 415 are phishing rows |
| Duplicates removed by the pipeline | 0, because `remove_duplicates` runs while the unique `id` column is still present |
| Test rows whose exact feature vector also appears in training | 113 of 2,000 (5.7%) |
| Re-evaluation after deduplicating first (9,581 rows) | Random Forest: accuracy 0.9838, F1 0.9832. XGBoost: accuracy 0.9870, F1 0.9864 |

The duplicates mean a small part of the test set was effectively seen during training. Re-running the evaluation on deduplicated data gives the same performance, so the headline results are not an artefact of leakage. The concentration of duplicates among phishing rows is consistent with phishing kits being reused (a hypothesis, not tested here). After deduplication the classes are no longer perfectly balanced (4,996 legitimate, 4,585 phishing).

### 3.2 Evaluation methodology

- The best model is chosen using the test set and then reported on the same test set. This is mildly optimistic. A separate validation split (`VALIDATION_SIZE` already exists in `config.py` but is unused) or cross-validation for selection would avoid this.
- Cross-validation code exists but is not part of the training run.
- The committed comparison plot shows Random Forest marginally ahead (F1 0.9850 vs 0.9845), while the saved `best_model.pkl` is an `XGBClassifier` with 48 input features, and a fresh training run selects XGBoost as best. The two models differ by one test sample, so the "best model" label is not stable. The original README gave "Random Forest 98%, XGBoost about 97%", which understates XGBoost. The documented numbers here come from the committed plots and model.

### 3.3 Functional defects found while testing

| Finding | Evidence | Impact |
| --- | --- | --- |
| Raw-URL prediction does not work | `batch_predict.py` extracts 24 URL features + 9 engineered = 33, but the model was trained on 48. Every URL fails with a feature-name mismatch error | The system cannot score a URL typed by a user |
| `test_refactor.py` fails | It imports `normalize_url` and calls `extract_all_features`, neither of which exists | Misleading verification script |
| Flask app missing | `app/flask_app.py` is referenced by `run_pipeline.py`, `quick_start.py` and `test_imports.py` but is not in the repository | No web API |
| `quick_start.py` flow is misleading | It generates synthetic data, then preprocesses the real dataset; its prediction step fails for the reason above | Use `data_preprocessing.py` then `model_training.py` instead |

## 4. Security analysis of the system itself

| # | Issue | Risk | Recommendation |
| --- | --- | --- | --- |
| 1 | **Unsafe deserialization.** Models and scalers are loaded with `joblib.load` (pickle). A tampered `.pkl` can execute arbitrary code when loaded | High if model files come from an untrusted source | Only load files you produced. Store a SHA-256 hash of each `.pkl` and verify it before loading. Consider ONNX or `skops` for sharing models |
| 2 | **Flask debug configuration.** `config.py` sets `FLASK_HOST = '0.0.0.0'` and `FLASK_DEBUG = True`. If a Flask app is added with these values, the debugger is reachable from the network, which allows remote code execution | High if deployed as is | Use `debug=False` and bind to `127.0.0.1` for development. Use a production server and a reverse proxy for deployment |
| 3 | **Outdated pinned dependencies** (2023 versions of Flask, Streamlit, requests, etc.) | Medium: known vulnerabilities accumulate over time | Run `pip-audit`, update pins, record the Python version used |
| 4 | **Input handling.** `validate_url` is a regex check and the current feature extractor only parses the URL string | Low today, because no page is fetched, so there is no SSRF or malware exposure | If page-content features are ever computed live, fetch inside a sandbox with timeouts, size limits and blocking of internal IP ranges |
| 5 | **Shell execution.** `run_pipeline.py` and `quick_start.py` call `subprocess.run(..., shell=True)` | Low: commands are fixed strings | Keep it that way. Never build these commands from user input |
| 6 | **Dashboard HTML.** The dashboard enables `unsafe_allow_html` for styling | Low while only static strings are rendered | Never pass user-supplied text to it |
| 7 | **Logging of URLs.** URLs can contain tokens or personal data and logging is at INFO level | Low to medium if a service is added | Do not log full URLs in a deployed service, or strip query strings |

## 5. Adversarial and operational limits

- **Evasion:** because attackers control the page, they can tune the features the model trusts (use HTTPS, avoid insecure forms, keep external links low) to slip under the decision boundary. The redundancy found in 2.4 helps, but it is not a defence.
- **Poisoning:** if the model is retrained on newly collected data, an attacker who can submit labelled samples could shift it. Retraining data needs provenance and review.
- **Concept drift:** the dataset is a static snapshot, while phishing techniques change continuously. Performance on tomorrow's attacks will be lower than 98%, so the model needs periodic retraining and monitoring.
- **Dataset realism:** a balanced 50/50 dataset is not what real traffic looks like, where phishing is rare. At low prevalence, even 1.6% false positives produce many more false alarms than true detections. Precision in deployment will be much lower than in this evaluation.
- **Single split:** all numbers come from one 80/20 split with one random seed.

## 6. Lessons learned

1. **High accuracy is not the end of the analysis.** 98% looked strong, but it took checks for duplicates, leakage, ablation and error types to know what it actually meant.
2. **Feature importance can mislead.** One feature carried 62% of the importance, yet removing it changed nothing, because other features encode the same signal.
3. **Training features must match inference features.** The biggest functional flaw is that a model trained on pre-computed dataset features cannot score a raw URL. Design the feature extractor and the training data together.
4. **Deduplicate on the right columns.** An identifier column hid every duplicate from the cleaning step.
5. **Do not select and report on the same data.** Use cross-validation or a validation split for choosing the model, and keep the test set for the final number.
6. **Reproducibility needs recorded versions.** Results and saved `.pkl` files depend on library versions, so pin and document them.
7. **Verify the entry points.** Scripts that reference missing files or functions (`flask_app.py`, `normalize_url`) undermine trust in an otherwise working pipeline.
8. **Treat model files as code.** Pickle-based formats make model integrity a security concern.

## 7. Recommended next steps (priority order)

1. Train and ship a URL-only model so raw URLs can be scored, and fix `batch_predict.py` to match it.
2. Deduplicate after dropping `id`, and use cross-validation for model selection.
3. Add recall-oriented threshold tuning and report precision at realistic phishing prevalence.
4. Remove or fix the broken references (`flask_app.py`, `test_refactor.py`, `quick_start.py` flow).
5. Verify model file integrity with hashes and update the dependency pins after an audit.

## 8. Reproducibility note

Test-set results (2.1, 2.3) and feature importances (2.4) come from the project's committed models and plots, on `data/phishing_dataset.csv` (random seed 42, stratified 80/20 split). The cross-validation (2.2), duplicate/leakage checks (3.1) and the feature ablation (2.4) were run separately on the same data and split, using Python 3.13, scikit-learn 1.9.1, XGBoost 3.4.1 and pandas 3.0.5, so tiny differences (a few tenths of a percent) can appear on other library versions.
