# -*- coding: utf-8 -*-
"""
Gera figuras INDIVIDUAIS (alta resolucao, 300 dpi) para o capitulo Resultados.
Cada painel do grafico composto vira um arquivo PNG separado e legivel.

Saida (FIG_DIR / figures/):
  fig01a_boxplot_regiao.png
  fig01b_serie_temporal.png
  fig05a_qqplot_produtividade.png
  fig05b_qqplot_precipitacao.png
  fig07a_scatter_linear.png  ... fig07d_scatter_mlp.png
  fig08a_boxplot_r2.png  fig08b_boxplot_rmse.png
  fig09a_violin_r2.png   fig09b_violin_rmse.png
  fig10a_residuos_vs_predito.png ... fig10d_scale_location.png
  fig11a_importancia_rf.png  fig11b_importancia_xgb.png  fig11c_importancia_permutation.png
  fig12a_scatter_cv_linear.png ... fig12d_scatter_cv_mlp.png
  fig13a_balanco_hidrico.png  fig13b_precipitacao_deficit.png
"""
import sys, io, warnings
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
from sklearn.model_selection import KFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import clone
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.inspection import permutation_importance
import xgboost as xgb

# ─── Caminhos ────────────────────────────────────────────────────────────────
BASE     = Path(__file__).parent.parent
DATA_DIR = BASE / "data"
FIG_DIR  = BASE / "figures"
FIG_DIR.mkdir(exist_ok=True)

FEATURES_MODELO = [
    "temp_media_anual_C", "temp_max_media_anual_C", "temp_min_media_anual_C",
    "amplitude_termica_C", "precipitacao_total_mm", "umidade_relativa_media_pct",
    "pet_anual_mm", "etr_anual_mm", "arm_final_mm", "def_hidrico_mm",
    "exc_hidrico_mm", "razao_etr_pet", "indice_aridez", "chuva_por_grau",
]
FEAT_LABELS = [
    "Temp. media (C)", "Temp. maxima (C)", "Temp. minima (C)",
    "Amplitude termica (C)", "Precipitacao (mm)", "Umidade relativa (%)",
    "PET anual (mm)", "ETR anual (mm)", "ARM final (mm)", "Deficit hidrico (mm)",
    "Excedente hidrico (mm)", "Razao ETR/PET", "Indice de aridez", "Chuva/grau",
]
TARGET = "produtividade_kg_ha"

CORES = {
    "T1_Linear":       "#2166AC",
    "T2_RandomForest": "#4DAC26",
    "T3_XGBoost":      "#D73027",
    "T4_MLP":          "#984EA3",
}
LABELS = {
    "T1_Linear":       "T1 - Regressao Linear",
    "T2_RandomForest": "T2 - Random Forest",
    "T3_XGBoost":      "T3 - XGBoost",
    "T4_MLP":          "T4 - MLP",
}

# ─── Estilo global ────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family":       "Times New Roman",
    "font.size":          13,
    "axes.titlesize":     14,
    "axes.labelsize":     13,
    "xtick.labelsize":    12,
    "ytick.labelsize":    12,
    "legend.fontsize":    12,
    "figure.dpi":        150,
    "savefig.dpi":       300,
    "savefig.bbox":      "tight",
    "savefig.facecolor": "white",
})

def salvar(nome):
    path = FIG_DIR / nome
    plt.savefig(path)
    plt.close()
    print(f"  -> {nome} salva")

# ─── Carregar dados ───────────────────────────────────────────────────────────
print("=" * 60)
print("CARREGANDO DATASET")
print("=" * 60)
df = pd.read_csv(DATA_DIR / "dataset_integrado_soja_go_2014_2024.csv",
                 encoding="utf-8-sig")
df["municipio"] = (df["municipio"]
                   .str.encode("latin-1", errors="replace")
                   .str.decode("utf-8", errors="replace"))
print(f"  {len(df)} linhas x {len(df.columns)} colunas")
print(f"  Municipios: {df['municipio'].nunique()}  Anos: {sorted(df['ano'].unique())}")

X_all = df[FEATURES_MODELO].values.astype(float)
y_all = df[TARGET].values.astype(float)

# ─── Estatisticas basicas ─────────────────────────────────────────────────────
prod_regiao = df.groupby("regiao")[TARGET].agg(["mean", "std", "count"])
prod_ano    = df.groupby("ano")[TARGET].agg(["mean", "std"])
ordem_reg   = prod_regiao["mean"].sort_values(ascending=False).index.tolist()

# ── FIG 1a: Boxplot de produtividade por regiao ───────────────────────────────
print("\n[FIG 1a] Boxplot regioes")
fig, ax = plt.subplots(figsize=(9, 6))
data_bp = [df[df["regiao"] == r][TARGET].values
           for r in ordem_reg if r in df["regiao"].values]
bp = ax.boxplot(data_bp,
                labels=ordem_reg,
                patch_artist=True, notch=False,
                medianprops=dict(color="black", linewidth=2))
colors_bp = ["#2166AC", "#4DAC26", "#D73027", "#984EA3", "#FF7F00"]
for patch, color in zip(bp["boxes"], colors_bp):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax.set_xlabel("Regiao Produtora")
ax.set_ylabel("Produtividade (kg ha$^{-1}$)")
ax.set_title("Produtividade de Soja por Regiao Produtora (2014-2024)")
ax.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig01a_boxplot_regiao.png")

# ── FIG 1b: Serie temporal da produtividade media ─────────────────────────────
print("[FIG 1b] Serie temporal")
fig, ax = plt.subplots(figsize=(9, 6))
anos_s = prod_ano.index.values
ax.plot(anos_s, prod_ano["mean"], "o-",
        color="#2166AC", linewidth=2, markersize=7, label="Media")
ax.fill_between(anos_s,
                prod_ano["mean"] - prod_ano["std"],
                prod_ano["mean"] + prod_ano["std"],
                alpha=0.2, color="#2166AC", label="+/-DP")
ax.set_xlabel("Ano")
ax.set_ylabel("Produtividade Media (kg ha$^{-1}$)")
ax.set_title("Evolucao da Produtividade Media Anual de Soja - Goias")
ax.legend()
ax.grid(linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig01b_serie_temporal.png")

# ── FIG 5a: Q-Q plot — produtividade ─────────────────────────────────────────
print("[FIG 5a] Q-Q produtividade")
fig, ax = plt.subplots(figsize=(8, 6.5))
(osm, osr), (slope, intercept, r) = stats.probplot(y_all, dist="norm")
ax.plot(osm, osr, "o", color="#2166AC", alpha=0.5, markersize=5)
ax.plot(osm, slope * np.array(osm) + intercept, "r-", linewidth=2.5)
ax.set_xlabel("Quantis Teoricos (Normal)")
ax.set_ylabel("Quantis Observados")
ax.set_title(f"Grafico Q-Q Normal — Produtividade de Soja\n(R = {r:.4f}; n = {len(y_all)})")
ax.grid(linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig05a_qqplot_produtividade.png")

# ── FIG 5b: Q-Q plot — precipitacao ──────────────────────────────────────────
print("[FIG 5b] Q-Q precipitacao")
prec = df["precipitacao_total_mm"].values
fig, ax = plt.subplots(figsize=(8, 6.5))
(osm2, osr2), (slope2, intercept2, r2_qq) = stats.probplot(prec, dist="norm")
ax.plot(osm2, osr2, "o", color="#4DAC26", alpha=0.5, markersize=5)
ax.plot(osm2, slope2 * np.array(osm2) + intercept2, "r-", linewidth=2.5)
ax.set_xlabel("Quantis Teoricos (Normal)")
ax.set_ylabel("Quantis Observados")
ax.set_title(f"Grafico Q-Q Normal — Precipitacao Total Anual\n(R = {r2_qq:.4f}; n = {len(prec)})")
ax.grid(linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig05b_qqplot_precipitacao.png")

# ─── Treinar modelos (80/20) ──────────────────────────────────────────────────
print("\n" + "=" * 60)
print("TREINANDO MODELOS (seed=42)")
print("=" * 60)
np.random.seed(42)
X_tr, X_te, y_tr, y_te = train_test_split(
    X_all, y_all, test_size=0.20, random_state=42)
print(f"  Treino: {len(X_tr)}  Teste: {len(X_te)}")

models_def = {
    "T1_Linear": Pipeline([
        ("sc", StandardScaler()),
        ("m", LinearRegression()),
    ]),
    "T2_RandomForest": Pipeline([
        ("sc", StandardScaler()),
        ("m", RandomForestRegressor(
            n_estimators=300, max_features="sqrt",
            min_samples_leaf=2, random_state=42, n_jobs=-1)),
    ]),
    "T3_XGBoost": Pipeline([
        ("sc", StandardScaler()),
        ("m", xgb.XGBRegressor(
            n_estimators=300, learning_rate=0.05, max_depth=4,
            subsample=0.8, colsample_bytree=0.8,
            random_state=42, verbosity=0)),
    ]),
    "T4_MLP": Pipeline([
        ("sc", StandardScaler()),
        ("m", MLPRegressor(
            hidden_layer_sizes=(128, 64, 32), activation="relu",
            max_iter=1000, random_state=42,
            early_stopping=True, n_iter_no_change=20)),
    ]),
}

fitted_models = {}
for name, pipe in models_def.items():
    print(f"  Treinando {name}...", end=" ", flush=True)
    pipe.fit(X_tr, y_tr)
    fitted_models[name] = pipe
    r2_te = r2_score(y_te, pipe.predict(X_te))
    rmse_te = np.sqrt(mean_squared_error(y_te, pipe.predict(X_te)))
    print(f"R2_te={r2_te:.4f}  RMSE={rmse_te:.1f}")

# ── FIGs 7a-d: Scatter obs vs pred (treino/teste) ────────────────────────────
print("\n[FIG 7a-d] Scatter obs vs pred (treino/teste)")
letters = ["a", "b", "c", "d"]
short_names = ["linear", "rf", "xgboost", "mlp"]

for idx, (name, pipe) in enumerate(fitted_models.items()):
    yhat = pipe.predict(X_te)
    r2   = r2_score(y_te, yhat)
    rmse = np.sqrt(mean_squared_error(y_te, yhat))

    fig, ax = plt.subplots(figsize=(8, 7))
    lims = [min(y_te.min(), yhat.min()) - 150,
            max(y_te.max(), yhat.max()) + 150]
    ax.plot(lims, lims, "k--", linewidth=1.5, label="1:1")
    coef = np.polyfit(y_te, yhat, 1)
    xfit = np.linspace(lims[0], lims[1], 100)
    ax.plot(xfit, np.polyval(coef, xfit), "r-", linewidth=2,
            label=f"y = {coef[0]:.3f}x + {coef[1]:.0f}")
    ax.scatter(y_te, yhat, color=CORES[name], alpha=0.6, s=40, edgecolors="none")
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.set_xlabel("Produtividade Observada (kg ha$^{-1}$)")
    ax.set_ylabel("Produtividade Predita (kg ha$^{-1}$)")
    ax.set_title(f"{LABELS[name]}\n"
                 f"R$^2$ = {r2:.3f}  |  RMSE = {rmse:.1f} kg ha$^{{-1}}$"
                 f"  |  n = {len(y_te)}")
    ax.legend()
    ax.grid(linestyle="--", alpha=0.4)
    plt.tight_layout()
    salvar(f"fig07{letters[idx]}_scatter_{short_names[idx]}.png")

# ─── Validacao cruzada 10-fold ────────────────────────────────────────────────
print("\n" + "=" * 60)
print("VALIDACAO CRUZADA 10-FOLD")
print("=" * 60)
kf = KFold(n_splits=10, shuffle=True, random_state=42)
cv_results = {}
fold_preds  = {n: {"y_true": [], "y_pred": []} for n in models_def}

for name, pipe_def in models_def.items():
    r2s, rmses, maes = [], [], []
    print(f"  CV {name}...", end=" ", flush=True)
    for tr_idx, te_idx in kf.split(X_all):
        Xtr, Xte = X_all[tr_idx], X_all[te_idx]
        ytr, yte = y_all[tr_idx], y_all[te_idx]
        p = clone(pipe_def)
        p.fit(Xtr, ytr)
        yhat = p.predict(Xte)
        r2s.append(r2_score(yte, yhat))
        rmses.append(np.sqrt(mean_squared_error(yte, yhat)))
        maes.append(mean_absolute_error(yte, yhat))
        fold_preds[name]["y_true"].extend(yte.tolist())
        fold_preds[name]["y_pred"].extend(yhat.tolist())
    cv_results[name] = {
        "r2_folds":   r2s,
        "rmse_folds": rmses,
        "mae_folds":  maes,
        "R2_mean":    round(np.mean(r2s), 4),
        "RMSE_mean":  round(np.mean(rmses), 2),
    }
    print(f"R2={np.mean(r2s):.4f}+-{np.std(r2s):.4f}  RMSE={np.mean(rmses):.1f}")

# ── FIG 8a: Boxplot R2 — validacao cruzada ────────────────────────────────────
print("\n[FIG 8a] Boxplot R2 CV")
r2_data   = [cv_results[n]["r2_folds"]   for n in models_def]
rmse_data = [cv_results[n]["rmse_folds"] for n in models_def]

fig, ax = plt.subplots(figsize=(8, 6))
bp = ax.boxplot(r2_data, labels=[f"T{i+1}" for i in range(4)],
                patch_artist=True, notch=False,
                medianprops=dict(color="black", linewidth=2))
for patch, color in zip(bp["boxes"], CORES.values()):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax.set_ylabel("Coeficiente de Determinacao (R$^2$)")
ax.set_xlabel("Modelo")
ax.set_title("Distribuicao do R$^2$ nas 10 Dobras de Validacao Cruzada")
ax.grid(axis="y", linestyle="--", alpha=0.5)
patches = [mpatches.Patch(color=c, label=LABELS[n])
           for n, c in CORES.items()]
ax.legend(handles=patches, loc="upper right")
plt.tight_layout()
salvar("fig08a_boxplot_r2.png")

# ── FIG 8b: Boxplot RMSE — validacao cruzada ──────────────────────────────────
print("[FIG 8b] Boxplot RMSE CV")
fig, ax = plt.subplots(figsize=(8, 6))
bp = ax.boxplot(rmse_data, labels=[f"T{i+1}" for i in range(4)],
                patch_artist=True, notch=False,
                medianprops=dict(color="black", linewidth=2))
for patch, color in zip(bp["boxes"], CORES.values()):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax.set_ylabel("RMSE (kg ha$^{-1}$)")
ax.set_xlabel("Modelo")
ax.set_title("Distribuicao do RMSE nas 10 Dobras de Validacao Cruzada")
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.legend(handles=patches, loc="upper right")
plt.tight_layout()
salvar("fig08b_boxplot_rmse.png")

# ── FIG 9a: Violin R2 ─────────────────────────────────────────────────────────
from scipy.stats import f_oneway
F_r2,   p_r2   = f_oneway(*r2_data)
F_rmse, p_rmse = f_oneway(*rmse_data)

print("[FIG 9a] Violin R2")
fig, ax = plt.subplots(figsize=(8, 6))
parts = ax.violinplot(r2_data, positions=range(1, 5),
                      showmedians=True, showextrema=True)
for i, (pc, color) in enumerate(zip(parts["bodies"], CORES.values())):
    pc.set_facecolor(color)
    pc.set_alpha(0.7)
ax.set_xticks(range(1, 5))
ax.set_xticklabels([f"T{i+1}" for i in range(4)])
ax.set_ylabel("Coeficiente de Determinacao (R$^2$)")
ax.set_xlabel("Modelo")
ax.set_title("Distribuicao do R$^2$ por Modelo — Validacao Cruzada 10-Fold")
ax.grid(axis="y", linestyle="--", alpha=0.5)
txt = f"ANOVA p = {p_r2:.3f} (n.s.)" if p_r2 > 0.05 else f"ANOVA p = {p_r2:.4f}*"
ax.text(0.97, 0.03, txt,
        transform=ax.transAxes, ha="right", va="bottom", fontsize=11,
        bbox=dict(boxstyle="round", facecolor="lightyellow", alpha=0.8))
plt.tight_layout()
salvar("fig09a_violin_r2.png")

# ── FIG 9b: Violin RMSE ───────────────────────────────────────────────────────
print("[FIG 9b] Violin RMSE")
fig, ax = plt.subplots(figsize=(8, 6))
parts = ax.violinplot(rmse_data, positions=range(1, 5),
                      showmedians=True, showextrema=True)
for i, (pc, color) in enumerate(zip(parts["bodies"], CORES.values())):
    pc.set_facecolor(color)
    pc.set_alpha(0.7)
ax.set_xticks(range(1, 5))
ax.set_xticklabels([f"T{i+1}" for i in range(4)])
ax.set_ylabel("RMSE (kg ha$^{-1}$)")
ax.set_xlabel("Modelo")
ax.set_title("Distribuicao do RMSE por Modelo — Validacao Cruzada 10-Fold")
ax.grid(axis="y", linestyle="--", alpha=0.5)
txt = f"ANOVA p = {p_rmse:.3f} (n.s.)" if p_rmse > 0.05 else f"ANOVA p = {p_rmse:.4f}*"
ax.text(0.97, 0.97, txt,
        transform=ax.transAxes, ha="right", va="top", fontsize=11,
        bbox=dict(boxstyle="round", facecolor="lightyellow", alpha=0.8))
plt.tight_layout()
salvar("fig09b_violin_rmse.png")

# ─── Residuos do modelo linear ────────────────────────────────────────────────
print("\n[FIG 10a-d] Residuos do modelo linear")
linear_pipe  = fitted_models["T1_Linear"]
yhat_linear  = linear_pipe.predict(X_te)
residuos     = y_te - yhat_linear
sw_res, sw_p_res = stats.shapiro(residuos)

from numpy.linalg import lstsq as np_lstsq
X_te_sc = StandardScaler().fit_transform(X_te)
X_bp    = np.column_stack([np.ones(len(X_te_sc)), X_te_sc])
e2      = residuos ** 2
coef_bp, _, _, _ = np_lstsq(X_bp, e2, rcond=None)
e2hat   = X_bp @ coef_bp
ss_reg  = np.sum((e2hat - e2.mean()) ** 2)
ss_tot  = np.sum((e2 - e2.mean()) ** 2)
r2_bp   = ss_reg / ss_tot if ss_tot > 0 else 0
lm_bp   = len(residuos) * r2_bp
p_bp    = 1 - stats.chi2.cdf(lm_bp, df=X_te_sc.shape[1])
dw      = np.sum(np.diff(residuos) ** 2) / np.sum(residuos ** 2)

# FIG 10a: Residuos vs Predito
fig, ax = plt.subplots(figsize=(9, 6.5))
ax.scatter(yhat_linear, residuos, color="#2166AC", alpha=0.6, s=40, edgecolors="none")
ax.axhline(0, color="red", linewidth=2, linestyle="--")
ax.set_xlabel("Valores Preditos (kg ha$^{-1}$)")
ax.set_ylabel("Residuo (kg ha$^{-1}$)")
ax.set_title("Residuos vs Valores Preditos — Regressao Linear (T1)")
ax.grid(linestyle="--", alpha=0.4)
plt.tight_layout()
salvar("fig10a_residuos_vs_predito.png")

# FIG 10b: Q-Q dos residuos
fig, ax = plt.subplots(figsize=(8, 6.5))
(osm_r, osr_r), (sl_r, ic_r, rr) = stats.probplot(residuos, dist="norm")
ax.plot(osm_r, osr_r, "o", color="#2166AC", alpha=0.6, markersize=5)
ax.plot(osm_r, sl_r * np.array(osm_r) + ic_r, "r-", linewidth=2.5)
ax.set_xlabel("Quantis Teoricos (Normal)")
ax.set_ylabel("Quantis dos Residuos")
ax.set_title(f"Grafico Q-Q Normal dos Residuos — Regressao Linear (T1)\n(R = {rr:.4f}; SW p = {sw_p_res:.4f})")
ax.grid(linestyle="--", alpha=0.4)
plt.tight_layout()
salvar("fig10b_qqplot_residuos.png")

# FIG 10c: Histograma dos residuos
fig, ax = plt.subplots(figsize=(9, 6.5))
ax.hist(residuos, bins=22, density=True, color="#2166AC", alpha=0.6,
        edgecolor="white", label="Residuos")
xr = np.linspace(residuos.min(), residuos.max(), 200)
ax.plot(xr, stats.norm.pdf(xr, residuos.mean(), residuos.std()),
        "r-", linewidth=2.5, label="Curva normal ajustada")
ax.set_xlabel("Residuo (kg ha$^{-1}$)")
ax.set_ylabel("Densidade")
ax.set_title(f"Distribuicao dos Residuos — Regressao Linear (T1)\n(Shapiro-Wilk: W = {sw_res:.4f}, p = {sw_p_res:.4f})")
ax.legend()
ax.grid(linestyle="--", alpha=0.4)
plt.tight_layout()
salvar("fig10c_histograma_residuos.png")

# FIG 10d: Scale-Location
fig, ax = plt.subplots(figsize=(9, 6.5))
ax.scatter(yhat_linear, np.sqrt(np.abs(residuos)),
           color="#2166AC", alpha=0.6, s=40, edgecolors="none")
ax.set_xlabel("Valores Preditos (kg ha$^{-1}$)")
ax.set_ylabel("$\\sqrt{|Residuo|}$")
ax.set_title(f"Scale-Location (Homocedasticidade) — Regressao Linear (T1)\n"
             f"(Breusch-Pagan: LM = {lm_bp:.3f}, p = {p_bp:.4f})")
ax.grid(linestyle="--", alpha=0.4)
plt.tight_layout()
salvar("fig10d_scale_location.png")

# ─── Importancia das variaveis ────────────────────────────────────────────────
print("\n[FIG 11a-c] Importancia das variaveis")
rf_model    = fitted_models["T2_RandomForest"].named_steps["m"]
xgb_model   = fitted_models["T3_XGBoost"].named_steps["m"]

imp_rf = pd.DataFrame({
    "Feature": FEATURES_MODELO,
    "Label":   FEAT_LABELS,
    "Importance": rf_model.feature_importances_,
}).sort_values("Importance", ascending=False)

imp_xgb_raw = xgb_model.get_booster().get_score(importance_type="gain")
imp_xgb = pd.DataFrame({
    "Feature": list(imp_xgb_raw.keys()),
    "Importance": list(imp_xgb_raw.values()),
})
imp_xgb["Feature"] = [
    FEATURES_MODELO[int(f[1:])] if f[1:].isdigit() else f
    for f in imp_xgb["Feature"]
]
feat_label_map = dict(zip(FEATURES_MODELO, FEAT_LABELS))
imp_xgb["Label"] = imp_xgb["Feature"].map(feat_label_map)
imp_xgb = imp_xgb.sort_values("Importance", ascending=False)

X_te_sc2 = StandardScaler().fit_transform(X_te)
perm_imp = permutation_importance(
    rf_model, X_te_sc2, y_te, n_repeats=20, random_state=42, n_jobs=-1)
imp_perm = pd.DataFrame({
    "Feature": FEATURES_MODELO,
    "Label":   FEAT_LABELS,
    "Importance_mean": perm_imp.importances_mean,
    "Importance_std":  perm_imp.importances_std,
}).sort_values("Importance_mean", ascending=False)

n_show = 12

# FIG 11a: RF Gini
fig, ax = plt.subplots(figsize=(10, 8))
top_rf = imp_rf.head(n_show)
ax.barh(top_rf["Label"][::-1], top_rf["Importance"][::-1],
        color="#4DAC26", edgecolor="white", alpha=0.85)
ax.set_xlabel("Importancia (Reducao de Impureza de Gini)")
ax.set_title("Importancia das Variaveis — Random Forest (MDI)")
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig11a_importancia_rf.png")

# FIG 11b: XGBoost Gain
fig, ax = plt.subplots(figsize=(10, 8))
top_xgb = imp_xgb.head(n_show)
max_g   = top_xgb["Importance"].max()
ax.barh(top_xgb["Label"][::-1], (top_xgb["Importance"] / max_g)[::-1],
        color="#D73027", edgecolor="white", alpha=0.85)
ax.set_xlabel("Importancia Relativa (Information Gain, normalizado)")
ax.set_title("Importancia das Variaveis — XGBoost (Information Gain)")
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig11b_importancia_xgb.png")

# FIG 11c: Permutation importance
fig, ax = plt.subplots(figsize=(10, 8))
top_perm = imp_perm.head(n_show)
ax.barh(top_perm["Label"][::-1], top_perm["Importance_mean"][::-1],
        xerr=top_perm["Importance_std"][::-1],
        color="#984EA3", edgecolor="white", alpha=0.85,
        error_kw=dict(capsize=5, elinewidth=2))
ax.set_xlabel("Diminuicao no R$^2$ (Importancia por Permutacao)")
ax.set_title("Importancia por Permutacao — Random Forest (conjunto de teste)")
ax.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig11c_importancia_permutation.png")

# ── FIGs 12a-d: Scatter obs vs pred — validacao cruzada (10 folds) ────────────
print("\n[FIG 12a-d] Scatter obs vs pred (CV 10-fold)")
for idx, name in enumerate(models_def):
    yt = np.array(fold_preds[name]["y_true"])
    yp = np.array(fold_preds[name]["y_pred"])
    r2 = r2_score(yt, yp)
    rmse_cv = np.sqrt(mean_squared_error(yt, yp))

    fig, ax = plt.subplots(figsize=(8, 7))
    lims = [min(yt.min(), yp.min()) - 150, max(yt.max(), yp.max()) + 150]
    ax.plot(lims, lims, "k--", linewidth=1.5, label="1:1")
    coef_cv = np.polyfit(yt, yp, 1)
    xfit = np.linspace(lims[0], lims[1], 100)
    ax.plot(xfit, np.polyval(coef_cv, xfit), "r-", linewidth=2,
            label=f"y = {coef_cv[0]:.3f}x + {coef_cv[1]:.0f}")
    ax.scatter(yt, yp, color=CORES[name], alpha=0.35, s=15, edgecolors="none")
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    ax.set_xlabel("Produtividade Observada (kg ha$^{-1}$)")
    ax.set_ylabel("Produtividade Predita (kg ha$^{-1}$)")
    ax.set_title(f"{LABELS[name]} — Validacao Cruzada 10-Fold\n"
                 f"R$^2$ = {r2:.3f}  |  RMSE = {rmse_cv:.1f} kg ha$^{{-1}}$"
                 f"  |  n = {len(yt)}")
    ax.legend()
    ax.grid(linestyle="--", alpha=0.4)
    plt.tight_layout()
    salvar(f"fig12{letters[idx]}_scatter_cv_{short_names[idx]}.png")

# ── FIG 13a: Componentes do balanco hidrico ───────────────────────────────────
print("\n[FIG 13a] Balanco hidrico")
bh_vars   = ["precipitacao_total_mm", "pet_anual_mm", "etr_anual_mm",
             "def_hidrico_mm", "exc_hidrico_mm"]
bh_colors = ["#2166AC", "#D73027", "#4DAC26", "#FF7F00", "#984EA3"]
bh_labels = ["Precipitacao", "PET (HS)", "ETR", "Deficit", "Excedente"]
bh_ano    = df.groupby("ano")[bh_vars].mean()

fig, ax = plt.subplots(figsize=(10, 6.5))
for v, c, lb in zip(bh_vars, bh_colors, bh_labels):
    ax.plot(bh_ano.index, bh_ano[v], "o-",
            color=c, linewidth=2.5, markersize=7, label=lb)
ax.set_xlabel("Ano")
ax.set_ylabel("Lamina de agua (mm)")
ax.set_title("Componentes do Balanco Hidrico Anual Medio — Goias (2014-2024)\n"
             "PET calculada pelo metodo de Hargreaves-Samani (FAO-56)")
ax.legend(loc="upper right")
ax.grid(linestyle="--", alpha=0.5)
plt.tight_layout()
salvar("fig13a_balanco_hidrico.png")

# ── FIG 13b: Precipitacao x deficit (scatter colorido por produtividade) ──────
print("[FIG 13b] Precipitacao x deficit")
fig, ax = plt.subplots(figsize=(9, 7))
sc = ax.scatter(df["precipitacao_total_mm"], df["def_hidrico_mm"],
                c=df[TARGET], cmap="RdYlGn",
                alpha=0.6, s=30, edgecolors="none")
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label("Produtividade (kg ha$^{-1}$)", fontsize=12)
ax.set_xlabel("Precipitacao Total Anual (mm)")
ax.set_ylabel("Deficit Hidrico Anual (mm)")
ax.set_title("Relacao entre Precipitacao e Deficit Hidrico\n"
             "(escala de cor = produtividade de soja, kg ha$^{-1}$)")
ax.grid(linestyle="--", alpha=0.4)
plt.tight_layout()
salvar("fig13b_precipitacao_deficit.png")

# ─── Resumo final ─────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
figs_geradas = sorted(FIG_DIR.glob("fig0?[a-d]_*.png"))
print(f"FIGURAS INDIVIDUAIS SALVAS: {len(figs_geradas)}")
for f in figs_geradas:
    sz = f.stat().st_size / 1024
    print(f"  {f.name:50s}  {sz:6.0f} KB")
print("\nCONCLUIDO!")
