# Bicing Intelligence — Problem Definition

## 1. Motivation and scope

Bicing Intelligence aims to predict short-term bike and docking availability across Barcelona's Bicing stations. The intended application is to help users make informed decisions about where to pick up or return a bicycle, using predictions rather than current availability alone.

This is my first end-to-end machine learning project. The initial scope deliberately prioritizes a manageable, reproducible workflow, sound experimental methodology and an understanding of model behaviour over advanced architectures. The eventual goal is to expose the predictions through a web application backed by a prediction service; deployment and operational optimization are outside this initial modeling scope.

## 2. Problem formulation

The project is formulated as **supervised short-term forecasting with tabular features derived from time-series data**. It combines regression with two probabilistic binary classification tasks. These tasks share a data preparation and feature engineering pipeline but have separate targets and estimators.

Let $s$ denote a station, $t$ the prediction time, $h$ the forecast horizon, $B_{s,t}$ the number of available bikes, $D_{s,t}$ the number of available docks, and $X_{s,t}$ the features available at prediction time.

### 2.1 Regression — bike availability

Predict the absolute number of available bikes at a future instant:

$$
y^{\mathrm{reg}}_{s,t,h}=B_{s,t+h},\qquad
\widehat{B}_{s,t+h}=f_h(X_{s,t}).
$$

The numerical prediction provides an interpretable estimate of future availability. Predictions should be checked against physical station constraints and any clipping policy should be defined before final evaluation. An estimate may be fractional; rounding is a presentation decision rather than a requirement for training.

### 2.2 Binary classification — bike unavailability

Estimate the probability that no bicycle will be available at the target instant:

$$
y^{\mathrm{empty}}_{s,t,h}=\mathbf{1}\{B_{s,t+h}=0\},\qquad
p^{\mathrm{empty}}_{s,t,h}=P(B_{s,t+h}=0\mid X_{s,t}).
$$

### 2.3 Binary classification — dock unavailability

Estimate the probability that no free docking space will be available at the target instant:

$$
y^{\mathrm{full}}_{s,t,h}=\mathbf{1}\{D_{s,t+h}=0\},\qquad
p^{\mathrm{full}}_{s,t,h}=P(D_{s,t+h}=0\mid X_{s,t}).
$$

Dock availability should be obtained from the observed dock count rather than inferred as nominal capacity minus available bikes, unless dataset semantics establish that this identity holds. Closed, disabled or otherwise non-operational stations should be distinguished from genuine availability shortages wherever the data permits. The two classification events are defined independently; their probabilities need not sum to one.

These are point-in-time forecasts, not predictions of whether a shortage will occur at any point during the forecast interval. A probabilistic classifier can directly optimize for an operational event that a regression model trained on numerical error may not predict well.

An alternative formulation is probabilistic forecasting of the bike-count distribution; it is documented as optional future work in Section 10.

## 3. Forecast horizons and strategy

The selected horizons are **15, 30 and 60 minutes**. They represent immediate, short-term and more anticipatory journey planning.

A direct multi-horizon forecasting strategy will be used: a separate estimator is fitted for each task and horizon, rather than recursively feeding predictions back into a model. This avoids recursive error accumulation and allows performance to be assessed separately at each horizon.

| Task | 15 min | 30 min | 60 min |
| --- | --- | --- | --- |
| Bike-count regression | Model | Model | Model |
| Bike unavailability | Model | Model | Model |
| Dock unavailability | Model | Model | Model |

There are nine task–horizon combinations per candidate model family, but the code and training workflow will be shared. Regression at a single horizon can be used as an implementation milestone before extending the pipeline to all combinations.

## 4. Modeling architecture

A **global modeling approach** will be used. Each estimator learns from observations across all eligible stations rather than fitting a separate estimator for every station. Station-specific information is included in the features.

This approach enables shared learning across stations, reduces maintenance overhead and supports a consistent deployment strategy. It does not imply that the model will generalize to previously unseen stations; the initial evaluation focuses on future observations from the existing network.

Local models and clustering-based group models are alternative architectures, reserved for optional future development.

## 5. Data and feature engineering

The modeling workflow builds on the historical and real-time Bicing data ingestion, quality checks and station identifier reconciliation developed in the preceding project stages. Dataset compatibility, station mapping, sampling resolution, timestamp semantics and coverage must be verified before combining sources.

Each modeling observation represents a station at a prediction timestamp. Targets are aligned to the actual elapsed forecast horizon, not simply to a fixed number of rows when sampling is irregular. Missing future observations must not be interpreted as zero availability. A consistent alignment and missing-data policy will be established from the observed data quality.

### 5.1 Initial feature scope

| Feature group | Candidate features |
| --- | --- |
| Temporal | Hour of day, day of week, weekend indicator, cyclic encodings of hour and weekday; holidays if reliable calendar data is available. |
| Current availability | Current available bikes and docks, occupancy ratio where well defined. |
| Lagged availability | Previous bike and dock counts, for example 5, 15, 30 and 60 minutes before prediction. |
| Rolling statistics | Recent mean, standard deviation, minimum, maximum and changes in availability over trailing windows. |
| Station characteristics | Station identifier, capacity, latitude and longitude, and altitude if available. |

Exact lag durations, rolling windows and feature availability will be established after inspecting the effective resolution and coverage of the datasets. Station identifiers must be treated as categorical information, not as meaningful numerical magnitudes. Encoding and preprocessing may differ between model families.

### 5.2 Leakage prevention and data quality

- Use only information available at or before prediction time, accounting for reporting and collection delays where relevant.
- Compute lags and rolling statistics separately for each station, using past observations only.
- Align labels using timestamps and a documented tolerance or resampling policy; discard unavailable or ambiguous labels rather than manufacturing them.
- Fit imputers, encoders, scalers and other learned preprocessing steps on training data only, within each validation fold.
- Do not use future station metadata, future observations or test-set statistics when constructing features or historical baselines.
- Check availability counts, operational flags, duplicates, gaps, station mapping and class prevalence before training.

Weather and neighbouring-station information are explicitly outside the initial feature scope.

## 6. Baselines and candidate models

The initial experiments will use scikit-learn as the main modeling library. Model families are selected to provide a meaningful comparison between simple, linear and nonlinear approaches without introducing unnecessary dependencies.

| Family | Regression | Binary classification |
| --- | --- | --- |
| Persistence baseline | Current bike count | Current event status (0 or 1) |
| Historical baseline | Historical mean bike count | Historical event frequency |
| Linear models | LinearRegression | LogisticRegression |
| Bagging | RandomForestRegressor | RandomForestClassifier |
| Gradient boosting | HistGradientBoostingRegressor | HistGradientBoostingClassifier |

The historical baseline will use past observations for comparable station and target-time calendar conditions, with a documented fallback for sparse groups. It will be fitted using training data only. The persistence classifier is a hard 0/1 reference rather than a calibrated probability forecast.

The comparison is intended to explore the incremental value of supervised learning over naive forecasting, linear versus nonlinear relationships, bagging versus boosting, overfitting, regularization and the trade-off between predictive performance and computational cost.

Begin with reasonable default configurations and a limited hyperparameter search for promising candidates. Use identical temporal evaluation periods and comparable eligible observations across models. Record preprocessing, configuration, random seeds where applicable and training time. Investigate event imbalance before deciding whether class weighting or other interventions are needed; any such intervention must be evaluated without altering the natural event frequency in validation or test data.

## 7. Validation strategy

The project will use **walk-forward validation with an expanding training window** and a separate chronological test set.

| Stage | Training period | Evaluation period |
| --- | --- | --- |
| Fold 1 | Earliest observations | Next time block |
| Fold 2 | Expanded historical window | Following time block |
| Fold 3 | Further expanded window | Following time block |
| Final evaluation | Eligible pre-test observations | Untouched final test period |

The table is illustrative: the exact number of folds and period lengths depend on data coverage and event prevalence. All stations will share the same timestamp boundaries. Random row-level splitting is inappropriate because nearby observations are temporally dependent.

Training observations whose target timestamps reach into the validation or test period will be excluded at each boundary. A common gap based on the maximum horizon may be used for simplicity. Model selection, preprocessing decisions, hyperparameter tuning and classification threshold selection must use training and validation data only. Once the configuration is frozen, selected models will be refitted on eligible pre-test data and evaluated on the independent test set.

At the start of this project, I have limited practical experience with temporal validation. Implementing this strategy is an explicit learning objective, particularly in relation to leakage prevention, temporal dependence and reliable out-of-sample evaluation.

## 8. Evaluation metrics

### 8.1 Regression

| Metric | Purpose |
| --- | --- |
| MAE (primary) | Average absolute prediction error in bicycles. |
| RMSE | Highlights larger numerical errors. |
| R² | Measures performance relative to a constant-mean reference; may be negative out of sample. |

### 8.2 Binary classification

| Metric | Purpose |
| --- | --- |
| Average Precision (primary ranking metric) | Summarizes precision-recall performance, particularly useful for rare events. |
| Brier score (primary probability metric) | Measures squared error of predicted event probabilities. |
| Precision | Fraction of predicted positive events that actually occur. |
| Recall | Fraction of actual positive events detected. |
| F1-score | Harmonic mean of precision and recall at a chosen decision threshold. |

Average Precision is not identical to trapezoidal area under the precision-recall curve. Brier score reflects overall probabilistic forecast quality, not calibration alone. Precision, recall and F1 depend on a decision threshold, which will be selected on validation data and kept fixed for final testing. Class prevalence and confusion matrices will provide context for interpreting the metrics. Metrics that are undefined or uninformative for groups with insufficient events will be flagged rather than silently interpreted.

### 8.3 Error analysis

Evaluate results overall and separately by forecast horizon, station, time of day, day of week and availability level. Inspect particularly poor predictions, report sample sizes and event prevalence, and compare each model with its relevant baselines on the same observations.

For bike shortages, an additional useful comparison is whether a classification model detects zero-bike events better than a simple threshold applied to the regression predictions. Such threshold-based regression decisions are not themselves calibrated event probabilities.

## 9. Success criteria and implementation priorities

The initial success criterion is a consistent improvement over relevant persistence and historical baselines on unseen temporal data. No arbitrary percentage improvement is specified before the experiments. Improvements should be reported by task and horizon, not assumed to hold for every station or condition. Failure to beat a baseline is a valid experimental result and must be documented.

The project should also produce a reusable, tested feature pipeline, reproducible training and evaluation scripts, and a clear record of modeling decisions and limitations. The planned implementation order is:

1. Validate data compatibility and construct the timestamp-aligned modeling dataset.
2. Implement core features, temporal splits and baselines.
3. Train and evaluate regression models, starting with one horizon as a milestone.
4. Extend regression to all three horizons and implement both classification tasks.
5. Compare model families, tune promising candidates and analyse errors using temporal validation.
6. Freeze the selected configurations and run the independent final test.

The eventual web application should consume numerical availability predictions and estimated bike/dock shortage probabilities. This initial project does not claim to predict latent travel demand, individual trips, or optimal bike redistribution. Observed availability reflects net changes from rentals, returns, redistribution and other operational effects.

## 10. Further Optional Development

The following are alternative formulations or extensions, **not commitments within the initial scope**. Their implementation will depend on available time, data quality and the results of the core experiments.

- **Probabilistic forecasting:** estimate a conditional distribution or quantiles of future bike counts, rather than only a point estimate, for uncertainty-aware predictions. This could be explored using quantile regression or other distributional forecasting approaches. It is distinct from the existing classifiers, which estimate probabilities of specific events.
- **Alternative modeling architectures:** train independent local models per station, or cluster stations with similar historical behaviour and train group-specific models. Compare these with the global approach under the same temporal protocol, fitting any clustering on training data only.
- **Additional boosting frameworks:** compare XGBoost, LightGBM and CatBoost against scikit-learn's histogram-based gradient boosting, considering accuracy, training cost and maintainability.
- **Additional features:** incorporate meteorological observations or forecasts available at prediction time and neighbouring-station availability. An ablation study could quantify the contribution of these and other feature groups.
- **Alternative targets:** forecast normalized occupancy or changes in bike availability, or define near-empty and near-full events using justified thresholds.
- **Extended evaluation:** explore generalization to unseen stations, model interpretability through SHAP, probability calibration and simulation of the potential user impact of predictions. Any calibration must use data separate from the final test set.

## 11. Technical references

- [Open Data BCN — Bicing station status dataset](https://opendata-ajuntament.barcelona.cat/data/es/dataset/estat-estacions-bicing)
- [Scikit-learn — TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)
- [Scikit-learn — Lagged features for time series forecasting](https://scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html)
- [Scikit-learn — Ensemble methods](https://scikit-learn.org/stable/modules/ensemble.html)
- [Scikit-learn — Model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [Scikit-learn — Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)

These references are starting points for implementation. The exact data alignment, feature configuration, validation periods, class prevalence, decision thresholds and achievable performance remain to be established experimentally. This document defines a modeling plan, not completed experimental results.
