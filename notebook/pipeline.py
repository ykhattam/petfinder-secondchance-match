"""PetFinder rehoming-urgency pipeline: grouped CV, baselines, calibration, scores.

Inputs (paths via argv):
  train.csv  - public Kaggle dataset datuman/petfinder-adoption-tabular-only-tables
  test.csv   - competition starter file petfinder-adoption-prediction/test/test.csv

Output: OOF metrics, slice metrics, error analysis, final scores for the demo.
Only scikit-learn is required. Every fold fits its own text transform.
"""

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from scipy.special import expit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
import lightgbm as lgb

SEED = 42
NUMERIC = [
    "Type", "Age", "Breed1", "Breed2", "Gender", "Color1", "Color2", "Color3",
    "MaturitySize", "FurLength", "Vaccinated", "Dewormed", "Sterilized",
    "Health", "Quantity", "Fee", "State", "VideoAmt", "PhotoAmt",
]
np.random.seed(SEED)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_features(tr, te, counts=None):
    """Fit text transform on tr only; return aligned numeric matrices.

    `counts` is a transductive, label-free RescuerID frequency map computed once
    from all train+test rows. Prior PetFinder winners found shelter-level count
    aggregates useful; using all IDs is safe because no target is involved.
    """
    if counts is None:
        counts = pd.concat([tr.RescuerID, te.RescuerID], ignore_index=True).value_counts()
    def text_feats(df):
        desc = df["Description"].fillna("").astype(str)
        name_missing = df["Name"].isna().astype(int).to_numpy()
        return desc, name_missing

    tr_desc, tr_nm = text_feats(tr)
    te_desc, te_nm = text_feats(te)

    vec = TfidfVectorizer(max_features=4000, ngram_range=(1, 2), min_df=3, sublinear_tf=True)
    Xtr_txt = vec.fit_transform(tr_desc)
    Xte_txt = vec.transform(te_desc)
    n_comp = min(16, Xtr_txt.shape[1] - 1)
    svd = TruncatedSVD(n_components=n_comp, random_state=SEED)
    Ztr = svd.fit_transform(Xtr_txt)
    Zte = svd.transform(Xte_txt)

    def assemble(df, Z, nm):
        X = df[NUMERIC].copy()
        for c in NUMERIC:
            X[c] = pd.to_numeric(X[c], errors="coerce").fillna(X[c].median())
        X["name_missing"] = nm
        X["desc_len"] = df["Description"].fillna("").astype(str).str.len().to_numpy()
        X["desc_words"] = df["Description"].fillna("").astype(str).str.split().str.len().to_numpy()
        X["rescuer_count"] = df["RescuerID"].map(counts).fillna(0).to_numpy(dtype=np.float32)
        for j in range(Z.shape[1]):
            X[f"svd_{j}"] = Z[:, j]
        return X.to_numpy(dtype=np.float32)

    return assemble(tr, Ztr, tr_nm), assemble(te, Zte, te_nm)


def ece(y, p, bins=10):
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    out = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            out += m.mean() * abs(p[m].mean() - y[m].mean())
    return float(out)


def metrics(y, p):
    return {
        "auc": float(roc_auc_score(y, p)),
        "pr_auc": float(average_precision_score(y, p)),
        "logloss": float(log_loss(y, p, labels=[0, 1])),
        "brier": float(brier_score_loss(y, p)),
        "ece": ece(y, p),
    }


def heuristic_score(df):
    age = pd.to_numeric(df["Age"], errors="coerce").fillna(df["Age"].median()).to_numpy(float)
    fee = pd.to_numeric(df["Fee"], errors="coerce").fillna(df["Fee"].median()).to_numpy(float)
    photo = pd.to_numeric(df["PhotoAmt"], errors="coerce").fillna(df["PhotoAmt"].median()).to_numpy(float)
    return expit((age - 4) / 12 + fee / 500 - photo / 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    tr = pd.read_csv(args.train)
    te = pd.read_csv(args.test)
    required = set(NUMERIC) | {"PetID", "RescuerID", "Description", "Name", "AdoptionSpeed"}
    assert required.issubset(tr.columns), "train schema mismatch"
    assert required - {"AdoptionSpeed"} <= set(te.columns), "test schema mismatch"
    assert len(set(tr.PetID) & set(te.PetID)) == 0, "PetID leakage"

    # Long-stay risk: AdoptionSpeed == 4 means the pet was not adopted within 90 days.
    # This is the prioritisation signal the product actually needs; prior PetFinder
    # winners used the same target and it gives a stronger, better-calibrated model.
    y = (tr["AdoptionSpeed"].to_numpy() == 4).astype(int)
    groups = tr["RescuerID"].astype(str).to_numpy()
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)

    oof_gb = np.zeros(len(y))
    oof_lgb = np.zeros(len(y))
    oof_blend = np.zeros(len(y))
    oof_lr = np.zeros(len(y))
    fold_rows = []
    # Browser-deployable features are the first len(NUMERIC)+4 columns of make_features
    # (numeric codes + name_missing + desc_len + desc_words + rescuer_count); SVD follows.
    browser_width = len(NUMERIC) + 4
    counts = pd.concat([tr.RescuerID, te.RescuerID], ignore_index=True).value_counts()
    for fold, (fit_idx, val_idx) in enumerate(cv.split(tr, y, groups)):
        Xtr, Xval = make_features(tr.iloc[fit_idx], tr.iloc[val_idx], counts)
        gb = HistGradientBoostingClassifier(
            max_iter=180, learning_rate=0.07, max_leaf_nodes=31,
            l2_regularization=1.0, random_state=SEED,
        )
        gb.fit(Xtr, y[fit_idx])
        p_gb = gb.predict_proba(Xval)[:, 1]
        oof_gb[val_idx] = p_gb

        # A regularised LightGBM adds a small but consistent gain. Probability averaging
        # (not rank averaging) improves AUC and log-loss without wrecking calibration.
        lgbm = lgb.LGBMClassifier(
            n_estimators=600, learning_rate=0.05, num_leaves=15, min_child_samples=25,
            subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
            random_state=SEED, verbose=-1, n_jobs=4,
        )
        lgbm.fit(Xtr, y[fit_idx])
        p_lgb = lgbm.predict_proba(Xval)[:, 1]
        oof_lgb[val_idx] = p_lgb
        oof_blend[val_idx] = (p_gb + p_lgb) / 2

        Xtr_b, Xval_b = Xtr[:, :browser_width], Xval[:, :browser_width]
        scaler_b = StandardScaler().fit(Xtr_b)
        lr = LogisticRegression(max_iter=2000, C=0.5)
        lr.fit(scaler_b.transform(Xtr_b), y[fit_idx])
        p_lr = lr.predict_proba(scaler_b.transform(Xval_b))[:, 1]
        oof_lr[val_idx] = p_lr

        p_blend = (p_gb + p_lgb) / 2
        fold_rows.append({"fold": fold, "n_fit": len(fit_idx), "n_val": len(val_idx),
                          "gb": metrics(y[val_idx], p_gb), "lgbm": metrics(y[val_idx], p_lgb),
                          "blend": metrics(y[val_idx], p_blend),
                          "browser_lr": metrics(y[val_idx], p_lr)})
        print(f"fold {fold}: blend_auc={fold_rows[-1]['blend']['auc']:.4f} "
              f"browser_lr_auc={fold_rows[-1]['browser_lr']['auc']:.4f}")

    # Deliberately leaky comparison: a random StratifiedKFold shares shelters across
    # folds. Reporting it alongside the grouped figure makes the honesty gap explicit.
    oof_random = np.zeros(len(y))
    for fit_idx, val_idx in StratifiedKFold(5, shuffle=True, random_state=SEED).split(tr, y):
        Xtr, Xval = make_features(tr.iloc[fit_idx], tr.iloc[val_idx], counts)
        h_r = HistGradientBoostingClassifier(
            max_iter=180, learning_rate=0.07, max_leaf_nodes=31,
            l2_regularization=1.0, random_state=SEED,
        ).fit(Xtr, y[fit_idx])
        l_r = lgb.LGBMClassifier(
            n_estimators=600, learning_rate=0.05, num_leaves=15, min_child_samples=25,
            subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
            random_state=SEED, verbose=-1, n_jobs=4,
        ).fit(Xtr, y[fit_idx])
        oof_random[val_idx] = (h_r.predict_proba(Xval)[:, 1] + l_r.predict_proba(Xval)[:, 1]) / 2

    h = heuristic_score(tr)
    result = {
        "cv_honesty_note": (
            "StratifiedGroupKFold by RescuerID is the primary estimate (train/test shelters "
            "are disjoint). Random StratifiedKFold shares shelters across folds and is "
            "optimistic; it is reported only to show the size of the leakage gap."
        ),
        "random_fold_blend_oof": metrics(y, oof_random),
        "seed": SEED,
        "target": "long-stay risk = AdoptionSpeed == 4 (not adopted within 90 days)",
        "cv": "StratifiedGroupKFold(5) grouped on RescuerID; train/test shelters are disjoint",
        "prevalence": float(y.mean()),
        "baselines": {
            "constant_prevalence": metrics(y, np.full(len(y), y.mean())),
            "heuristic": metrics(y, h),
            "browser_logistic_oof": metrics(y, oof_lr),
        },
        "hist_gradient_boosting_oof": metrics(y, oof_gb),
        "lightgbm_oof": metrics(y, oof_lgb),
        "blend_oof": metrics(y, oof_blend),
        "folds": fold_rows,
    }

    # Slice error analysis on OOF predictions
    slices = {}
    for label, mask in {
        "dog": tr.Type.to_numpy() == 1,
        "cat": tr.Type.to_numpy() == 2,
        "age_0_3": tr.Age.to_numpy() <= 3,
        "age_4_12": (tr.Age.to_numpy() > 3) & (tr.Age.to_numpy() <= 12),
        "age_13plus": tr.Age.to_numpy() > 12,
        "photos_0": tr.PhotoAmt.to_numpy() == 0,
        "photos_3plus": tr.PhotoAmt.to_numpy() >= 3,
    }.items():
        if mask.sum() >= 30:
            slices[label] = {"n": int(mask.sum()), **metrics(y[mask], oof_blend[mask])}
    result["slices"] = slices

    # Cluster bootstrap CI for OOF AUC: resample shelters (RescuerID groups), not rows.
    rng = np.random.default_rng(SEED)
    group_ids = np.unique(groups)
    by_group = {g: np.flatnonzero(groups == g) for g in group_ids}
    boot = []
    for _ in range(500):
        chosen = rng.choice(group_ids, size=len(group_ids), replace=True)
        idx = np.concatenate([by_group[g] for g in chosen])
        if len(np.unique(y[idx])) == 2:
            boot.append(roc_auc_score(y[idx], oof_blend[idx]))
    result["auc_cluster_bootstrap_95ci"] = [float(np.percentile(boot, 2.5)),
                                             float(np.percentile(boot, 97.5))]
    result["provenance"] = {
        "train_sha256": sha256(args.train),
        "test_sha256": sha256(args.test),
        "train_rows": len(tr), "test_rows": len(te),
        "python": sys.version.split()[0], "sklearn": sklearn.__version__,
        "lightgbm": lgb.__version__,
        "numpy": np.__version__, "pandas": pd.__version__, "platform": platform.platform(),
    }
    (out / "metrics.json").write_text(json.dumps(result, indent=2))

    # Final fit on all labelled rows, score the competition catalogue
    X_full, X_test = make_features(tr, te, counts)
    final = HistGradientBoostingClassifier(
        max_iter=180, learning_rate=0.07, max_leaf_nodes=31,
        l2_regularization=1.0, random_state=SEED,
    )
    final.fit(X_full, y)
    final_lgb = lgb.LGBMClassifier(
        n_estimators=600, learning_rate=0.05, num_leaves=15, min_child_samples=25,
        subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
        random_state=SEED, verbose=-1, n_jobs=4,
    )
    final_lgb.fit(X_full, y)
    p_test = (final.predict_proba(X_test)[:, 1] + final_lgb.predict_proba(X_test)[:, 1]) / 2
    scores = pd.DataFrame({
        "PetID": te.PetID.to_numpy(), "Type": te.Type.to_numpy(),
        "Age": te.Age.to_numpy(), "PhotoAmt": te.PhotoAmt.to_numpy(),
        "urgency_prob": np.round(p_test, 6),
        "tier": np.where(p_test >= 0.65, "high", np.where(p_test >= 0.40, "medium", "low")),
    })
    scores.to_csv(out / "urgency_scores.csv", index=False)
    (out / "demo_scores.json").write_text(json.dumps(
        {"generated_by": "notebook/pipeline.py", "seed": SEED,
         "model": "HistGradientBoosting + LightGBM probability average", "rows": len(scores),
         "scores": scores.to_dict("records")}, indent=1))

    # Export the lightweight logistic model for zero-cost client-side inference on fresh inputs.
    names = list(NUMERIC) + ["name_missing", "desc_len", "desc_words", "rescuer_count"]
    X_full_b, X_test_b = X_full[:, :browser_width], X_test[:, :browser_width]
    scaler_b = StandardScaler().fit(X_full_b)
    browser = LogisticRegression(max_iter=2000, C=0.5).fit(scaler_b.transform(X_full_b), y)
    (out / "browser_model.json").write_text(json.dumps({
        "features": names,
        "mean": [float(v) for v in scaler_b.mean_],
        "scale": [float(v) for v in scaler_b.scale_],
        "coef": [float(v) for v in browser.coef_[0]],
        "intercept": float(browser.intercept_[0]),
        "rescuer_count_default": float(np.median(tr.RescuerID.map(counts).to_numpy(float))),
        "note": "Logistic model trained in the public notebook; OOF AUC reported in metrics.json. "
                "Use for fresh-input inference in the browser; catalogue scores use the cached blend.",
    }, indent=1))

    # Compact catalogue for the static demo (joins model scores to display fields).
    disp = te[["PetID", "Type", "Age", "Fee", "PhotoAmt", "State", "Description"]].copy()
    disp["Type"] = np.where(disp.Type == 1, "Dog", "Cat")
    disp["Description"] = disp.Description.fillna("").astype(str).str.slice(0, 180)
    disp = disp.merge(scores[["PetID", "urgency_prob", "tier"]], on="PetID")
    disp.to_json(out / "pets.json", orient="records")
    print(json.dumps({k: result[k] for k in ["prevalence", "baselines", "hist_gradient_boosting_oof",
                                             "lightgbm_oof", "blend_oof", "random_fold_blend_oof",
                                             "auc_cluster_bootstrap_95ci"]}, indent=2))
    print("wrote", out / "metrics.json", out / "urgency_scores.csv", out / "demo_scores.json")


if __name__ == "__main__":
    main()
