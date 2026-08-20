# -*- coding: utf-8 -*-
"""
Script completo: gera TODAS as estatísticas e figuras para o capítulo
Resultados e Discussão da dissertação.

Saída:
  figures/  – todas as figuras em PNG (300 dpi)
  results/  – arquivos JSON/CSV com os números consolidados
"""
import sys, os, io, json, warnings
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from pathlib import Path
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import KFold, cross_validate
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.inspection import permutation_importance
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import xgboost as xgb

# ──────────────────────────────────────────────────────────────────────────────
BASE = Path(__file__).parent.parent
DATA_DIR  = BASE / "data"
FIG_DIR   = BASE / "figures"
RES_DIR   = BASE / "results"
FIG_DIR.mkdir(exist_ok=True)
RES_DIR.mkdir(exist_ok=True)

FEATURES_MODELO = [
    "temp_media_anual_C", "temp_max_media_anual_C", "temp_min_media_anual_C",
    "amplitude_termica_C", "precipitacao_total_mm", "umidade_relativa_media_pct",
    "pet_anual_mm", "etr_anual_mm", "arm_final_mm", "def_hidrico_mm",
    "exc_hidrico_mm", "razao_etr_pet", "indice_aridez", "chuva_por_grau",
]
TARGET = "produtividade_kg_ha"

CORES = {
    "T1_Linear":       "#2166AC",
    "T2_RandomForest": "#4DAC26",
    "T3_XGBoost":      "#D73027",
    "T4_MLP":          "#984EA3",
}
LABELS = {
    "T1_Linear":       "T1 – Regressão Linear",
    "T2_RandomForest": "T2 – Random Forest",
    "T3_XGBoost":      "T3 – XGBoost",
    "T4_MLP":          "T4 – MLP",
}

plt.rcParams.update({
    "font.family":     "Times New Roman",
    "font.size":        11,
    "axes.titlesize":   12,
    "axes.labelsize":   11,
    "xtick.labelsize":  10,
    "ytick.labelsize":  10,
    "legend.fontsize":  10,
    "figure.dpi":      150,
    "savefig.dpi":     300,
    "savefig.bbox":    "tight",
    "savefig.facecolor": "white",
})

# ──────────────────────────────────────────────────────────────────────────────
print("=" * 70)
print("CARREGANDO DATASET")
print("=" * 70)

df = pd.read_csv(DATA_DIR / "dataset_integrado_soja_go_2014_2024.csv", encoding="utf-8-sig")
# normalizar encoding de municipios
df["municipio"] = df["municipio"].str.encode("latin-1", errors="replace").str.decode("utf-8", errors="replace")
print(f"  {len(df)} linhas x {len(df.columns)} colunas")
print(f"  Municipios: {df['municipio'].nunique()}")
print(f"  Anos:       {sorted(df['ano'].unique())}")
print(f"  Features OK: {all(f in df.columns for f in FEATURES_MODELO)}")

X_all = df[FEATURES_MODELO].values.astype(float)
y_all = df[TARGET].values.astype(float)

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 1 – ESTATÍSTICA DESCRITIVA")
print("=" * 70)

desc = df[[TARGET] + FEATURES_MODELO].describe().T
desc["CV%"] = (desc["std"] / desc["mean"] * 100).round(1)
desc_out = desc[["count","mean","std","min","25%","50%","75%","max","CV%"]].round(3)
desc_out.to_csv(RES_DIR / "descritiva.csv")
print(desc_out.to_string())

# Região já existe no dataset
prod_regiao = df.groupby("regiao")[TARGET].agg(["mean","std","count"]).round(1)
prod_regiao.to_csv(RES_DIR / "prod_regiao.csv")
print("\nProdutividade por Regiao:\n", prod_regiao)

prod_ano = df.groupby("ano")[TARGET].agg(["mean","std"]).round(1)
prod_ano.to_csv(RES_DIR / "prod_ano.csv")
print("\nProdutividade por Ano:\n", prod_ano)

# ── FIG 1: Boxplot produtividade por região ──────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ordem_reg = prod_regiao["mean"].sort_values(ascending=False).index.tolist()
data_bp = [df[df["regiao"]==r][TARGET].values for r in ordem_reg if r in df["regiao"].values]
bp = axes[0].boxplot(data_bp, labels=ordem_reg, patch_artist=True, notch=False,
                     medianprops=dict(color="black", linewidth=2))
colors_bp = ["#2166AC","#4DAC26","#D73027","#984EA3","#FF7F00"]
for patch, color in zip(bp['boxes'], colors_bp):
    patch.set_facecolor(color); patch.set_alpha(0.7)
axes[0].set_xlabel("Região")
axes[0].set_ylabel("Produtividade (kg ha$^{-1}$)")
axes[0].set_title("(a) Produtividade por Região (2014–2024)")
axes[0].grid(axis="y", linestyle="--", alpha=0.5)

# Série temporal
anos_s = prod_ano.index.values
axes[1].plot(anos_s, prod_ano["mean"], "o-", color="#2166AC", linewidth=2, markersize=6, label="Média")
axes[1].fill_between(anos_s,
                      prod_ano["mean"] - prod_ano["std"],
                      prod_ano["mean"] + prod_ano["std"],
                      alpha=0.2, color="#2166AC", label="±DP")
axes[1].set_xlabel("Ano")
axes[1].set_ylabel("Produtividade (kg ha$^{-1}$)")
axes[1].set_title("(b) Série Temporal da Produtividade Média")
axes[1].legend()
axes[1].grid(linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig01_descritiva_produtividade.png")
plt.close()
print("  -> fig01 salva")

# ── FIG 2: Histograma + KDE da variável resposta ────────────────────────────
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.hist(y_all, bins=30, density=True, color="#2166AC", alpha=0.6, edgecolor="white", label="Observado")
kde_x = np.linspace(y_all.min(), y_all.max(), 200)
kde = stats.gaussian_kde(y_all)
ax.plot(kde_x, kde(kde_x), "r-", linewidth=2, label="KDE")
mu, sigma = y_all.mean(), y_all.std()
ax.axvline(mu, color="k", linestyle="--", linewidth=1.5, label=f"Média={mu:.0f}")
ax.set_xlabel("Produtividade (kg ha$^{-1}$)")
ax.set_ylabel("Densidade")
ax.set_title(f"Distribuição da Produtividade de Soja — GO (n={len(y_all)})")
ax.legend()
ax.grid(linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(FIG_DIR / "fig02_histograma_produtividade.png")
plt.close()
print("  -> fig02 salva")

# ── FIG 3: Série temporal por região ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
color_list = ["#2166AC","#4DAC26","#D73027","#984EA3","#FF7F00"]
for i, reg in enumerate([r for r in ordem_reg if r in df["regiao"].values]):
    sub = df[df["regiao"]==reg].groupby("ano")[TARGET].mean()
    ax.plot(sub.index, sub.values, "o-", color=color_list[i],
            linewidth=1.8, markersize=5, label=reg)
ax.set_xlabel("Ano")
ax.set_ylabel("Produtividade Média (kg ha$^{-1}$)")
ax.set_title("Evolução da Produtividade por Região Produtora — Goiás")
ax.legend(loc="upper left", fontsize=9)
ax.grid(linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(FIG_DIR / "fig03_serie_regiao.png")
plt.close()
print("  -> fig03 salva")

# ── FIG 4: Heatmap de correlação ────────────────────────────────────────────
cols_corr = FEATURES_MODELO + [TARGET]
corr = df[cols_corr].corr(method="pearson").round(3)
corr.to_csv(RES_DIR / "correlacao_pearson.csv")

labels_short = [
    "T_med","T_max","T_min","Amp_T","Prec","URel",
    "PET","ETR","ARM","DEF","EXC","ETR/PET","IA","ChuvGrau","Prod"
]
fig, ax = plt.subplots(figsize=(11, 9))
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
            center=0, vmin=-1, vmax=1, linewidths=0.3,
            xticklabels=labels_short, yticklabels=labels_short,
            cbar_kws={"shrink": 0.8}, ax=ax, annot_kws={"size": 7})
ax.set_title("Matriz de Correlação de Pearson — Variáveis Climáticas e Produtividade")
plt.tight_layout()
plt.savefig(FIG_DIR / "fig04_correlacao_heatmap.png")
plt.close()
print("  -> fig04 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 2 – NORMALIDADE E HOMOGENEIDADE")
print("=" * 70)

norm_res = {}
for col in [TARGET] + FEATURES_MODELO:
    s = df[col].dropna().values
    ks_stat, ks_p = stats.kstest(s, "norm", args=(s.mean(), s.std()))
    sw_stat, sw_p = stats.shapiro(s[:min(5000, len(s))])
    norm_res[col] = {"KS_stat": round(ks_stat,4), "KS_p": round(ks_p,4),
                     "SW_stat": round(sw_stat,4), "SW_p": round(sw_p,4)}
    normal = "NORMAL" if ks_p > 0.05 else "nao-normal"
    print(f"  {col:35s}: KS p={ks_p:.4f}  SW p={sw_p:.4f}  [{normal}]")

pd.DataFrame(norm_res).T.to_csv(RES_DIR / "normalidade.csv")

# Levene homogeneidade por região
reglist = [g[TARGET].dropna().values for _, g in df.groupby("regiao") if len(g[TARGET].dropna()) > 1]
lev_stat, lev_p = stats.levene(*reglist)
print(f"\n  Levene (regioes): stat={lev_stat:.3f}, p={lev_p:.4f} -> {'Homogeneo' if lev_p>0.05 else 'Nao-homogeneo'}")

# ── FIG 5: Q-Q plot produtividade ────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
(osm, osr), (slope, intercept, r) = stats.probplot(y_all, dist="norm")
axes[0].plot(osm, osr, "o", color="#2166AC", alpha=0.5, markersize=4)
axes[0].plot(osm, slope*np.array(osm)+intercept, "r-", linewidth=2)
axes[0].set_xlabel("Quantis Teóricos (Normal)")
axes[0].set_ylabel("Quantis Observados")
axes[0].set_title(f"(a) Q-Q Normal — Produtividade (R={r:.4f})")
axes[0].grid(linestyle="--", alpha=0.5)

prec = df["precipitacao_total_mm"].values
(osm2, osr2), (slope2, intercept2, r2_qq) = stats.probplot(prec, dist="norm")
axes[1].plot(osm2, osr2, "o", color="#4DAC26", alpha=0.5, markersize=4)
axes[1].plot(osm2, slope2*np.array(osm2)+intercept2, "r-", linewidth=2)
axes[1].set_xlabel("Quantis Teóricos (Normal)")
axes[1].set_ylabel("Quantis Observados")
axes[1].set_title(f"(b) Q-Q Normal — Precipitação (R={r2_qq:.4f})")
axes[1].grid(linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig05_qqplot.png")
plt.close()
print("  -> fig05 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 3 – VIF (Multicolinearidade)")
print("=" * 70)

from numpy.linalg import lstsq

def calc_vif(X, feature_names):
    results = []
    for i, fname in enumerate(feature_names):
        y_i = X[:, i]
        X_r = np.delete(X, i, axis=1)
        coef, _, _, _ = lstsq(np.column_stack([np.ones(len(X_r)), X_r]), y_i, rcond=None)
        y_hat = np.column_stack([np.ones(len(X_r)), X_r]) @ coef
        ss_res = np.sum((y_i - y_hat)**2)
        ss_tot = np.sum((y_i - y_i.mean())**2)
        r2 = 1 - ss_res/ss_tot if ss_tot > 0 else 0
        vif = min(1/(1-r2), 999) if r2 < 1 else 999
        results.append({"Feature": fname, "R2": round(r2,4), "VIF": round(vif,2)})
    return pd.DataFrame(results).sort_values("VIF", ascending=False)

from sklearn.preprocessing import StandardScaler as SS
Xs = SS().fit_transform(X_all)
vif_df = calc_vif(Xs, FEATURES_MODELO)
vif_df.to_csv(RES_DIR / "vif.csv", index=False)
print(vif_df.to_string(index=False))

# ── FIG 6: VIF barplot ───────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(9, 5.5))
colors_vif = ["#D73027" if v >= 10 else "#4DAC26" for v in vif_df["VIF"]]
bars = ax.barh(vif_df["Feature"][::-1], vif_df["VIF"][::-1], color=colors_vif[::-1], edgecolor="white")
ax.axvline(10, color="black", linestyle="--", linewidth=1.5, label="Limiar VIF=10")
ax.axvline(5,  color="gray",  linestyle=":",  linewidth=1.2, label="Limiar VIF=5")
for bar, val in zip(bars, vif_df["VIF"][::-1]):
    disp = f"{min(val, 999):.1f}" if val < 999 else ">999"
    ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
            disp, va="center", ha="left", fontsize=9)
ax.set_xlabel("Fator de Inflação da Variância (VIF)")
ax.set_title("Análise de Multicolinearidade — VIF das Variáveis Preditoras")
ax.legend(loc="lower right")
ax.set_xlim(0, min(vif_df["VIF"].max(), 999) * 1.18)
plt.tight_layout()
plt.savefig(FIG_DIR / "fig06_vif.png")
plt.close()
print("  -> fig06 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 4 – AJUSTE DOS MODELOS (TREINO/TESTE)")
print("=" * 70)

from sklearn.model_selection import train_test_split

np.random.seed(42)
X_tr, X_te, y_tr, y_te = train_test_split(X_all, y_all, test_size=0.20, random_state=42)
print(f"  Treino: {len(X_tr)}  Teste: {len(X_te)}")

models_def = {
    "T1_Linear":       Pipeline([("sc", StandardScaler()), ("m", LinearRegression())]),
    "T2_RandomForest": Pipeline([("sc", StandardScaler()), ("m", RandomForestRegressor(n_estimators=300, max_features="sqrt", min_samples_leaf=2, random_state=42, n_jobs=-1))]),
    "T3_XGBoost":      Pipeline([("sc", StandardScaler()), ("m", xgb.XGBRegressor(n_estimators=300, learning_rate=0.05, max_depth=4, subsample=0.8, colsample_bytree=0.8, random_state=42, verbosity=0))]),
    "T4_MLP":          Pipeline([("sc", StandardScaler()), ("m", MLPRegressor(hidden_layer_sizes=(128,64,32), activation="relu", max_iter=1000, random_state=42, early_stopping=True, n_iter_no_change=20))]),
}

train_test_res = {}
fitted_models = {}

for name, pipe in models_def.items():
    pipe.fit(X_tr, y_tr)
    fitted_models[name] = pipe
    yhat_tr = pipe.predict(X_tr)
    yhat_te = pipe.predict(X_te)
    r2_tr  = r2_score(y_tr, yhat_tr)
    r2_te  = r2_score(y_te, yhat_te)
    rmse_te = np.sqrt(mean_squared_error(y_te, yhat_te))
    mae_te  = mean_absolute_error(y_te, yhat_te)
    mape_te = np.mean(np.abs((y_te - yhat_te) / y_te)) * 100
    nse_te  = 1 - np.sum((y_te - yhat_te)**2) / np.sum((y_te - y_te.mean())**2)
    bias_te = np.mean(yhat_te - y_te)
    train_test_res[name] = {"R2_train": round(r2_tr,4), "R2_test": round(r2_te,4),
                             "RMSE_test": round(rmse_te,2), "MAE_test": round(mae_te,2),
                             "MAPE_test": round(mape_te,2), "NSE": round(nse_te,4),
                             "Bias": round(bias_te,2)}
    print(f"  {LABELS[name]:30s}: R2_tr={r2_tr:.4f}  R2_te={r2_te:.4f}  RMSE={rmse_te:.1f}  MAE={mae_te:.1f}  MAPE={mape_te:.2f}%  NSE={nse_te:.4f}")

pd.DataFrame(train_test_res).T.to_csv(RES_DIR / "treino_teste.csv")

# ── FIG 7: Scatter observado vs predito (4 painéis) ─────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(12, 11))
axes = axes.flatten()

for idx, (name, pipe) in enumerate(fitted_models.items()):
    yhat = pipe.predict(X_te)
    ax = axes[idx]
    r2  = r2_score(y_te, yhat)
    rmse = np.sqrt(mean_squared_error(y_te, yhat))
    # linha 1:1
    lims = [min(y_te.min(), yhat.min()) - 100, max(y_te.max(), yhat.max()) + 100]
    ax.plot(lims, lims, "k--", linewidth=1.2, label="1:1")
    # regressão ajustada
    coef = np.polyfit(y_te, yhat, 1)
    xfit = np.linspace(lims[0], lims[1], 100)
    ax.plot(xfit, np.polyval(coef, xfit), "r-", linewidth=1.5,
            label=f"y = {coef[0]:.3f}x + {coef[1]:.0f}")
    ax.scatter(y_te, yhat, color=CORES[name], alpha=0.55, s=25, edgecolors="none")
    ax.set_xlim(lims); ax.set_ylim(lims)
    ax.set_xlabel("Observado (kg ha$^{-1}$)")
    ax.set_ylabel("Predito (kg ha$^{-1}$)")
    ax.set_title(f"({chr(97+idx)}) {LABELS[name]}\nR²={r2:.3f}  RMSE={rmse:.1f} kg ha$^{{-1}}$")
    ax.legend(fontsize=9)
    ax.grid(linestyle="--", alpha=0.4)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig07_scatter_obs_pred.png")
plt.close()
print("  -> fig07 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 5 – VALIDACAO CRUZADA (10-FOLD DIC)")
print("=" * 70)

kf = KFold(n_splits=10, shuffle=True, random_state=42)
cv_results = {}
fold_preds = {n: {"y_true": [], "y_pred": []} for n in models_def}

for name, pipe_def in models_def.items():
    r2s, rmses, maes = [], [], []
    for tr_idx, te_idx in kf.split(X_all):
        Xtr, Xte = X_all[tr_idx], X_all[te_idx]
        ytr, yte = y_all[tr_idx], y_all[te_idx]
        from sklearn.base import clone
        p = clone(pipe_def)
        p.fit(Xtr, ytr)
        yhat = p.predict(Xte)
        r2s.append(r2_score(yte, yhat))
        rmses.append(np.sqrt(mean_squared_error(yte, yhat)))
        maes.append(mean_absolute_error(yte, yhat))
        fold_preds[name]["y_true"].extend(yte.tolist())
        fold_preds[name]["y_pred"].extend(yhat.tolist())
    cv_results[name] = {"R2_mean": round(np.mean(r2s),4), "R2_std": round(np.std(r2s),4),
                        "RMSE_mean": round(np.mean(rmses),2), "RMSE_std": round(np.std(rmses),2),
                        "MAE_mean": round(np.mean(maes),2),
                        "r2_folds": r2s, "rmse_folds": rmses, "mae_folds": maes}
    print(f"  {LABELS[name]:30s}: R2={np.mean(r2s):.4f}+-{np.std(r2s):.4f}  RMSE={np.mean(rmses):.1f}+-{np.std(rmses):.1f}")

pd.DataFrame({k: {kk: vv for kk, vv in v.items() if kk not in ["r2_folds","rmse_folds","mae_folds"]}
              for k, v in cv_results.items()}).T.to_csv(RES_DIR / "cv_summary.csv")

# ── FIG 8: Boxplot CV (R² e RMSE) ───────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

r2_data   = [cv_results[n]["r2_folds"]   for n in models_def]
rmse_data = [cv_results[n]["rmse_folds"] for n in models_def]
model_labels = [LABELS[n].replace(" – "," ") for n in models_def]

for ax, data, ylabel, title in [
    (axes[0], r2_data,   "R²",                "(a) Coeficiente de Determinação (R²)"),
    (axes[1], rmse_data, "RMSE (kg ha$^{-1}$)", "(b) Erro Quadrático Médio Raiz (RMSE)"),
]:
    bp = ax.boxplot(data, labels=[f"T{i+1}" for i in range(4)],
                    patch_artist=True, notch=False,
                    medianprops=dict(color="black", linewidth=2))
    for patch, color in zip(bp['boxes'], CORES.values()):
        patch.set_facecolor(color); patch.set_alpha(0.7)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    patches = [mpatches.Patch(color=c, label=LABELS[n]) for n, c in CORES.items()]
    ax.legend(handles=patches, loc="upper right", fontsize=8)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig08_boxplot_cv.png")
plt.close()
print("  -> fig08 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 6 – ANOVA / DIC + TUKEY HSD")
print("=" * 70)

# ANOVA sobre as 10 dobras de R² e RMSE
r2_groups   = [cv_results[n]["r2_folds"]   for n in models_def]
rmse_groups = [cv_results[n]["rmse_folds"] for n in models_def]

F_r2,   p_r2   = stats.f_oneway(*r2_groups)
F_rmse, p_rmse = stats.f_oneway(*rmse_groups)

print(f"  ANOVA R²:   F={F_r2:.4f}  p={p_r2:.4f}")
print(f"  ANOVA RMSE: F={F_rmse:.4f}  p={p_rmse:.4f}")

# Kruskal-Wallis (não-paramétrico)
H_r2,   pH_r2   = stats.kruskal(*r2_groups)
H_rmse, pH_rmse = stats.kruskal(*rmse_groups)
print(f"  Kruskal R²:   H={H_r2:.4f}  p={pH_r2:.4f}")
print(f"  Kruskal RMSE: H={H_rmse:.4f}  p={pH_rmse:.4f}")

# Tukey HSD para RMSE
all_vals = []
all_grps = []
for n in models_def:
    all_vals.extend(cv_results[n]["rmse_folds"])
    all_grps.extend([n]*10)

tukey_rmse = pairwise_tukeyhsd(all_vals, all_grps, alpha=0.05)
print("\n  Tukey HSD RMSE:\n", tukey_rmse.summary())

# Tukey para R²
all_vals2 = []
for n in models_def:
    all_vals2.extend(cv_results[n]["r2_folds"])
tukey_r2 = pairwise_tukeyhsd(all_vals2, all_grps, alpha=0.05)

anova_res = {
    "F_R2": round(F_r2,4), "p_R2": round(p_r2,4),
    "F_RMSE": round(F_rmse,4), "p_RMSE": round(p_rmse,4),
    "H_R2": round(H_r2,4), "pH_R2": round(pH_r2,4),
    "H_RMSE": round(H_rmse,4), "pH_RMSE": round(pH_rmse,4),
}
with open(RES_DIR / "anova_kruskal.json", "w") as f:
    json.dump(anova_res, f, indent=2)

# ── FIG 9: Violin + Tukey HSD ───────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

for ax, data, ylabel, title_str in [
    (axes[0], r2_data,   "R²",                "(a) Distribuição R² por Modelo"),
    (axes[1], rmse_data, "RMSE (kg ha$^{-1}$)", "(b) Distribuição RMSE por Modelo"),
]:
    parts = ax.violinplot(data, positions=range(1,5), showmedians=True, showextrema=True)
    for i, (pc, color) in enumerate(zip(parts['bodies'], CORES.values())):
        pc.set_facecolor(color); pc.set_alpha(0.7)
    ax.set_xticks(range(1, 5))
    ax.set_xticklabels([f"T{i+1}" for i in range(4)])
    ax.set_ylabel(ylabel)
    ax.set_title(title_str)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    p_val = p_r2 if ylabel == "R²" else p_rmse
    ax.text(0.97, 0.03, f"ANOVA p = {p_val:.3f}\n(n.s.)" if p_val > 0.05 else f"ANOVA p = {p_val:.4f}*",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="lightyellow", alpha=0.8))

plt.tight_layout()
plt.savefig(FIG_DIR / "fig09_violin_anova.png")
plt.close()
print("  -> fig09 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 7 – DIEBOLD-MARIANO TEST")
print("=" * 70)

def diebold_mariano(e1, e2, h=1):
    """DM com variância HAC de Newey-West."""
    e1, e2 = np.asarray(e1), np.asarray(e2)
    d = e1**2 - e2**2
    n = len(d)
    d_bar = d.mean()
    # Variância HAC (Newey-West, lag=h-1)
    gamma0 = np.var(d, ddof=1)
    acov = gamma0
    for lag in range(1, h):
        w = 1 - lag / h
        acov += 2 * w * (np.cov(d[lag:], d[:-lag])[0, 1] if len(d[lag:]) > 1 else 0)
    sigma2 = acov / n
    dm = d_bar / np.sqrt(max(sigma2, 1e-12))
    p  = 2 * (1 - stats.norm.cdf(abs(dm)))
    return round(dm, 4), round(p, 4)

names_list = list(models_def.keys())
dm_results = {}
for i in range(len(names_list)):
    for j in range(i+1, len(names_list)):
        n1, n2 = names_list[i], names_list[j]
        yt = np.array(fold_preds[n1]["y_true"])
        e1 = np.array(fold_preds[n1]["y_pred"]) - yt
        e2 = np.array(fold_preds[n2]["y_pred"]) - yt
        dm_stat, dm_p = diebold_mariano(e1, e2)
        sig = "*" if dm_p < 0.05 else "n.s."
        dm_results[f"{n1}_vs_{n2}"] = {"DM": dm_stat, "p": dm_p, "sig": sig}
        print(f"  {n1[:14]} vs {n2[:14]}: DM={dm_stat:6.3f}  p={dm_p:.4f}  {sig}")

with open(RES_DIR / "diebold_mariano.json", "w") as f:
    json.dump(dm_results, f, indent=2)

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 8 – ANALISE DE RESIDUOS (Modelo Linear)")
print("=" * 70)

linear_pipe = fitted_models["T1_Linear"]
yhat_linear = linear_pipe.predict(X_te)
residuos = y_te - yhat_linear

sw_res, sw_p_res = stats.shapiro(residuos)
print(f"  Shapiro-Wilk residuos: W={sw_res:.4f}  p={sw_p_res:.4f}")

# Breusch-Pagan (manual: regress residuos^2 em X_te)
from numpy.linalg import lstsq as np_lstsq
X_te_sc = StandardScaler().fit_transform(X_te)
X_bp = np.column_stack([np.ones(len(X_te_sc)), X_te_sc])
e2 = residuos**2
coef_bp, _, _, _ = np_lstsq(X_bp, e2, rcond=None)
e2hat = X_bp @ coef_bp
ss_reg = np.sum((e2hat - e2.mean())**2)
ss_tot = np.sum((e2 - e2.mean())**2)
r2_bp = ss_reg / ss_tot if ss_tot > 0 else 0
lm_bp = len(residuos) * r2_bp
p_bp  = 1 - stats.chi2.cdf(lm_bp, df=X_te_sc.shape[1])
print(f"  Breusch-Pagan: LM={lm_bp:.4f}  p={p_bp:.4f}  -> {'Heterocedastico' if p_bp < 0.05 else 'Homocedastico'}")

# DW
dw = np.sum(np.diff(residuos)**2) / np.sum(residuos**2)
print(f"  Durbin-Watson: DW={dw:.4f}  (2.0 = sem autocorr)")

res_info = {"SW_W": round(sw_res,4), "SW_p": round(sw_p_res,4),
            "BP_LM": round(lm_bp,4), "BP_p": round(p_bp,4),
            "DW": round(dw,4)}
with open(RES_DIR / "residuos_linear.json", "w") as f:
    json.dump(res_info, f, indent=2)

# ── FIG 10: Análise de resíduos (4 painéis) ──────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(11, 9))

# (a) Resíduo vs predito
axes[0,0].scatter(yhat_linear, residuos, color="#2166AC", alpha=0.5, s=25)
axes[0,0].axhline(0, color="red", linewidth=1.5, linestyle="--")
axes[0,0].set_xlabel("Valores Preditos (kg ha$^{-1}$)")
axes[0,0].set_ylabel("Resíduo (kg ha$^{-1}$)")
axes[0,0].set_title("(a) Resíduos vs Predito — Regressão Linear")
axes[0,0].grid(linestyle="--", alpha=0.4)

# (b) Q-Q resíduos
(osm_r, osr_r), (sl_r, ic_r, rr) = stats.probplot(residuos, dist="norm")
axes[0,1].plot(osm_r, osr_r, "o", color="#2166AC", alpha=0.6, markersize=4)
axes[0,1].plot(osm_r, sl_r*np.array(osm_r)+ic_r, "r-", linewidth=2)
axes[0,1].set_xlabel("Quantis Teóricos")
axes[0,1].set_ylabel("Quantis dos Resíduos")
axes[0,1].set_title(f"(b) Q-Q Normal dos Resíduos (R={rr:.4f})")
axes[0,1].grid(linestyle="--", alpha=0.4)

# (c) Histograma resíduos
axes[1,0].hist(residuos, bins=20, density=True, color="#2166AC", alpha=0.6, edgecolor="white")
xr = np.linspace(residuos.min(), residuos.max(), 200)
axes[1,0].plot(xr, stats.norm.pdf(xr, residuos.mean(), residuos.std()), "r-", linewidth=2)
axes[1,0].set_xlabel("Resíduo (kg ha$^{-1}$)")
axes[1,0].set_ylabel("Densidade")
axes[1,0].set_title(f"(c) Distribuição dos Resíduos\n(SW p={sw_p_res:.4f})")
axes[1,0].grid(linestyle="--", alpha=0.4)

# (d) Scale-Location (sqrt|e| vs predito)
axes[1,1].scatter(yhat_linear, np.sqrt(np.abs(residuos)), color="#2166AC", alpha=0.5, s=25)
lowess_x = np.sort(yhat_linear)
axes[1,1].set_xlabel("Valores Preditos (kg ha$^{-1}$)")
axes[1,1].set_ylabel("$\\sqrt{|Resíduo|}$")
axes[1,1].set_title(f"(d) Scale-Location (BP p={p_bp:.4f})")
axes[1,1].grid(linestyle="--", alpha=0.4)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig10_residuos.png")
plt.close()
print("  -> fig10 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 9 – IMPORTANCIA DAS VARIAVEIS")
print("=" * 70)

# RF feature importance (Gini impurity)
rf_model = fitted_models["T2_RandomForest"].named_steps["m"]
imp_rf = pd.DataFrame({"Feature": FEATURES_MODELO,
                        "Importance": rf_model.feature_importances_}).sort_values("Importance", ascending=False)

# XGBoost feature importance (gain)
xgb_model = fitted_models["T3_XGBoost"].named_steps["m"]
imp_xgb_raw = xgb_model.get_booster().get_score(importance_type="gain")
imp_xgb = pd.DataFrame({"Feature": list(imp_xgb_raw.keys()),
                          "Importance": list(imp_xgb_raw.values())})
# Features do XGBoost são f0, f1, ... → converter para nomes reais
imp_xgb["Feature"] = [FEATURES_MODELO[int(f[1:])] if f[1:].isdigit() else f
                       for f in imp_xgb["Feature"]]
imp_xgb = imp_xgb.sort_values("Importance", ascending=False)

print("  RF Top-5:")
print(imp_rf.head(5).to_string(index=False))
print("  XGB Top-5:")
print(imp_xgb.head(5).to_string(index=False))

imp_rf.to_csv(RES_DIR / "importancia_rf.csv", index=False)
imp_xgb.to_csv(RES_DIR / "importancia_xgb.csv", index=False)

# Permutation importance (RF sobre teste)
X_te_sc2 = StandardScaler().fit_transform(X_te)
perm_imp = permutation_importance(rf_model, X_te_sc2, y_te, n_repeats=20, random_state=42, n_jobs=-1)
imp_perm = pd.DataFrame({"Feature": FEATURES_MODELO,
                          "Importance_mean": perm_imp.importances_mean,
                          "Importance_std": perm_imp.importances_std}
                        ).sort_values("Importance_mean", ascending=False)
imp_perm.to_csv(RES_DIR / "importancia_permutation.csv", index=False)
print("  Permutation Top-5:")
print(imp_perm.head(5).to_string(index=False))

# ── FIG 11: Importância (3 painéis) ─────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 6))

# RF Gini
n_show = 10
top_rf = imp_rf.head(n_show)
axes[0].barh(top_rf["Feature"][::-1], top_rf["Importance"][::-1],
             color="#4DAC26", edgecolor="white", alpha=0.85)
axes[0].set_xlabel("Importância (Gini Impurity)")
axes[0].set_title("(a) Random Forest\n(Redução de Impureza)")
axes[0].grid(axis="x", linestyle="--", alpha=0.5)

# XGB gain
top_xgb = imp_xgb.head(n_show)
# Normalizar
max_g = top_xgb["Importance"].max()
axes[1].barh(top_xgb["Feature"][::-1], (top_xgb["Importance"]/max_g)[::-1],
             color="#D73027", edgecolor="white", alpha=0.85)
axes[1].set_xlabel("Importância Relativa (Gain)")
axes[1].set_title("(b) XGBoost\n(Information Gain)")
axes[1].grid(axis="x", linestyle="--", alpha=0.5)

# Permutation
top_perm = imp_perm.head(n_show)
axes[2].barh(top_perm["Feature"][::-1], top_perm["Importance_mean"][::-1],
             xerr=top_perm["Importance_std"][::-1],
             color="#984EA3", edgecolor="white", alpha=0.85,
             error_kw=dict(capsize=4, elinewidth=1.5))
axes[2].set_xlabel("Diminuição no R² (Permutação)")
axes[2].set_title("(c) Importância por Permutação\n(RF, teste)")
axes[2].grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig11_importancia.png")
plt.close()
print("  -> fig11 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("SECAO 10 – FIGURAS ADICIONAIS")
print("=" * 70)

# ── FIG 12: Scatter obs vs pred — validação cruzada (todos os folds) ─────────
fig, axes = plt.subplots(2, 2, figsize=(12, 11))
axes = axes.flatten()

for idx, name in enumerate(models_def):
    yt = np.array(fold_preds[name]["y_true"])
    yp = np.array(fold_preds[name]["y_pred"])
    r2 = r2_score(yt, yp)
    rmse_cv = np.sqrt(mean_squared_error(yt, yp))
    ax = axes[idx]
    lims = [min(yt.min(), yp.min())-100, max(yt.max(), yp.max())+100]
    ax.plot(lims, lims, "k--", linewidth=1.2)
    coef_cv = np.polyfit(yt, yp, 1)
    xfit = np.linspace(lims[0], lims[1], 100)
    ax.plot(xfit, np.polyval(coef_cv, xfit), "r-", linewidth=1.5,
            label=f"y={coef_cv[0]:.3f}x+{coef_cv[1]:.0f}")
    ax.scatter(yt, yp, color=CORES[name], alpha=0.35, s=12, edgecolors="none")
    ax.set_xlim(lims); ax.set_ylim(lims)
    ax.set_xlabel("Observado (kg ha$^{-1}$)")
    ax.set_ylabel("Predito (kg ha$^{-1}$)")
    ax.set_title(f"({chr(97+idx)}) {LABELS[name]}\nR²={r2:.3f}  RMSE={rmse_cv:.1f} kg ha$^{{-1}}$\n10-fold CV (n={len(yt)})")
    ax.legend(fontsize=9)
    ax.grid(linestyle="--", alpha=0.4)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig12_scatter_cv.png")
plt.close()
print("  -> fig12 salva")

# ── FIG 13: Balanço hídrico climatológico ────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

bh_vars = ["precipitacao_total_mm", "pet_anual_mm", "etr_anual_mm",
           "def_hidrico_mm", "exc_hidrico_mm"]
bh_colors = ["#2166AC","#D73027","#4DAC26","#FF7F00","#984EA3"]
bh_labels = ["Precipitação","PET (HS)","ETR","Déficit","Excedente"]

bh_ano = df.groupby("ano")[bh_vars].mean()
for v, c, lb in zip(bh_vars, bh_colors, bh_labels):
    axes[0].plot(bh_ano.index, bh_ano[v], "o-", color=c, linewidth=2, markersize=5, label=lb)
axes[0].set_xlabel("Ano")
axes[0].set_ylabel("mm")
axes[0].set_title("(a) Componentes do Balanço Hídrico Anual Médio")
axes[0].legend(loc="upper right", fontsize=9)
axes[0].grid(linestyle="--", alpha=0.5)

# Scatter precipitação × déficit colorido por produtividade
sc = axes[1].scatter(df["precipitacao_total_mm"], df["def_hidrico_mm"],
                      c=df[TARGET], cmap="RdYlGn", alpha=0.5, s=18, edgecolors="none")
plt.colorbar(sc, ax=axes[1], label="Produtividade (kg ha$^{-1}$)")
axes[1].set_xlabel("Precipitação Total (mm)")
axes[1].set_ylabel("Déficit Hídrico (mm)")
axes[1].set_title("(b) Precipitação × Déficit Hídrico\n(cor = produtividade)")
axes[1].grid(linestyle="--", alpha=0.4)

plt.tight_layout()
plt.savefig(FIG_DIR / "fig13_balanco_hidrico.png")
plt.close()
print("  -> fig13 salva")

# ── FIG 14: Evolução da PET e temperatura ────────────────────────────────────
fig, ax1 = plt.subplots(figsize=(10, 5))
pet_ano  = df.groupby("ano")["pet_anual_mm"].mean()
temp_ano = df.groupby("ano")["temp_media_anual_C"].mean()

ax1.bar(pet_ano.index - 0.2, pet_ano.values, width=0.4, color="#D73027", alpha=0.7, label="PET (mm)")
ax1.set_xlabel("Ano")
ax1.set_ylabel("PET Anual Média (mm)", color="#D73027")
ax1.tick_params(axis="y", labelcolor="#D73027")

ax2 = ax1.twinx()
ax2.plot(temp_ano.index, temp_ano.values, "o-", color="#2166AC", linewidth=2, markersize=6, label="Temp. Média (°C)")
ax2.set_ylabel("Temperatura Média (°C)", color="#2166AC")
ax2.tick_params(axis="y", labelcolor="#2166AC")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")
ax1.set_title("Evapotranspiração Potencial (Hargreaves-Samani) e Temperatura Média — Goiás")
ax1.grid(axis="y", linestyle="--", alpha=0.3)
plt.tight_layout()
plt.savefig(FIG_DIR / "fig14_pet_temperatura.png")
plt.close()
print("  -> fig14 salva")

# ── FIG 15: Mapa de calor municípios × anos ──────────────────────────────────
pivot = df.pivot_table(index="municipio", columns="ano", values=TARGET, aggfunc="mean")
pivot = pivot.sort_values(pivot.columns[-1], ascending=False)  # ordenar por último ano

fig, ax = plt.subplots(figsize=(14, 9))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd", linewidths=0.3,
            cbar_kws={"label": "Produtividade (kg ha$^{-1}$)"},
            annot_kws={"size": 7}, ax=ax)
ax.set_xlabel("Ano")
ax.set_ylabel("Município")
ax.set_title("Produtividade de Soja por Município e Ano — Goiás (kg ha$^{-1}$)")
plt.tight_layout()
plt.savefig(FIG_DIR / "fig15_heatmap_municipios.png")
plt.close()
print("  -> fig15 salva")

# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("CONSOLIDANDO RESULTADOS")
print("=" * 70)

all_results = {
    "n_total": int(len(df)),
    "n_municipios": int(df["municipio"].nunique()),
    "anos": sorted([int(x) for x in df["ano"].unique()]),
    "prod_mean": round(float(y_all.mean()), 1),
    "prod_std":  round(float(y_all.std()), 1),
    "prod_cv":   round(float(y_all.std()/y_all.mean()*100), 1),
    "prod_min":  int(y_all.min()),
    "prod_max":  int(y_all.max()),
    "normalidade_prod_KS_p": round(float(stats.kstest(y_all,"norm",args=(y_all.mean(),y_all.std()))[1]), 4),
    "levene_regioes_p": round(float(lev_p), 4),
    "anova_r2_F": round(float(F_r2), 4),
    "anova_r2_p": round(float(p_r2), 4),
    "anova_rmse_F": round(float(F_rmse), 4),
    "anova_rmse_p": round(float(p_rmse), 4),
    "kw_r2_H": round(float(H_r2), 4),
    "kw_r2_p": round(float(pH_r2), 4),
    "kw_rmse_H": round(float(H_rmse), 4),
    "kw_rmse_p": round(float(pH_rmse), 4),
    "residuos_linear": res_info,
    "train_test": train_test_res,
    "cv_summary": {k: {kk: vv for kk, vv in v.items() if kk not in ["r2_folds","rmse_folds","mae_folds"]}
                   for k, v in cv_results.items()},
    "diebold_mariano": dm_results,
    "vif_top5": vif_df.head(5)[["Feature","VIF"]].to_dict("records"),
    "importancia_rf_top5": imp_rf.head(5).to_dict("records"),
    "importancia_xgb_top5": imp_xgb.head(5).to_dict("records"),
    "importancia_perm_top5": imp_perm.head(5)[["Feature","Importance_mean","Importance_std"]].to_dict("records"),
}

with open(RES_DIR / "resultados_consolidados.json", "w", encoding="utf-8") as f:
    json.dump(all_results, f, indent=2, ensure_ascii=False)

print("\n  CONCLUIDO!")
print(f"  Figuras: {len(list(FIG_DIR.glob('*.png')))} arquivos em {FIG_DIR}")
print(f"  Resultados: {len(list(RES_DIR.glob('*')))} arquivos em {RES_DIR}")
print("\n  >>>  NUMEROS CHAVE  <<<")
print(f"  n={all_results['n_total']}  municipios={all_results['n_municipios']}  anos={all_results['anos']}")
print(f"  Produtividade: {all_results['prod_mean']} +- {all_results['prod_std']} kg/ha  CV={all_results['prod_cv']}%")
for m, v in all_results["train_test"].items():
    print(f"  {m}: R2_te={v['R2_test']}  RMSE={v['RMSE_test']}  MAE={v['MAE_test']}  MAPE={v['MAPE_test']}%")
