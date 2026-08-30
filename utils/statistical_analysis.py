"""
Análise estatística nível mestrado (seção 4.7 da dissertação):
- Descritivas completas (com CV%)
- Normalidade: Shapiro-Wilk, Kolmogorov-Smirnov
- Homogeneidade de variâncias: Levene, Bartlett
- ANOVA one-way + Tukey HSD post-hoc
- Não-paramétrico: Kruskal-Wallis + Mann-Whitney par-a-par (Bonferroni)
- Correlação: Pearson e Spearman
- Matriz de correlação
- VIF (Variance Inflation Factor — multicolinearidade)
- Diebold-Mariano (comparação de modelos de previsão)

Referências: Dissertação Projeto_Gabriel — UEG Eng. Agrícola 2025/2026
"""
import numpy as np
import pandas as pd
from scipy import stats
from itertools import combinations
import warnings
warnings.filterwarnings("ignore")


# ── Estatísticas descritivas ───────────────────────────────────────────────

def estatisticas_descritivas(serie: pd.Series, nome: str = "") -> dict:
    s = serie.dropna()
    cv = round(s.std() / s.mean() * 100, 2) if s.mean() != 0 else None
    return {
        "variável":      nome,
        "n":             int(s.count()),
        "média":         round(float(s.mean()), 3),
        "mediana":       round(float(s.median()), 3),
        "desvio_padrão": round(float(s.std()), 3),
        "CV (%)":        cv,
        "mín":           round(float(s.min()), 3),
        "máx":           round(float(s.max()), 3),
        "Q1":            round(float(s.quantile(0.25)), 3),
        "Q3":            round(float(s.quantile(0.75)), 3),
        "IQR":           round(float(s.quantile(0.75) - s.quantile(0.25)), 3),
        "assimetria":    round(float(s.skew()), 3),
        "curtose":       round(float(s.kurt()), 3),
    }


# ── Normalidade ────────────────────────────────────────────────────────────

def teste_normalidade_shapiro(serie: pd.Series, alpha: float = 0.05) -> dict:
    v = serie.dropna().values
    if len(v) < 3:
        return {"erro": "Amostras insuficientes (mínimo 3)"}
    if len(v) > 5000:
        v = np.random.choice(v, 5000, replace=False)
    stat, p = stats.shapiro(v)
    return {
        "teste":           "Shapiro-Wilk",
        "estatística W":   round(float(stat), 4),
        "p-valor":         round(float(p), 4),
        "normal (α=5%)":   bool(p > alpha),
        "conclusão":       "Normal — não rejeita H₀" if p > alpha else "Não-normal — rejeita H₀",
    }


def teste_normalidade_ks(serie: pd.Series, alpha: float = 0.05) -> dict:
    """Kolmogorov-Smirnov vs. distribuição normal com parâmetros estimados."""
    v = serie.dropna().values
    if len(v) < 3:
        return {"erro": "Amostras insuficientes (mínimo 3)"}
    mu, sigma = v.mean(), v.std()
    if sigma == 0:
        return {"erro": "Desvio padrão zero"}
    stat, p = stats.kstest(v, "norm", args=(mu, sigma))
    return {
        "teste":         "Kolmogorov-Smirnov",
        "estatística D": round(float(stat), 4),
        "p-valor":       round(float(p), 4),
        "normal (α=5%)": bool(p > alpha),
        "conclusão":     "Normal — não rejeita H₀" if p > alpha else "Não-normal — rejeita H₀",
    }


# ── Homogeneidade de variâncias ────────────────────────────────────────────

def teste_homogeneidade_levene(*grupos, alpha: float = 0.05) -> dict:
    """Levene — robusto à não-normalidade (recomendado pela dissertação)."""
    g = [np.asarray(x).ravel() for x in grupos if len(x) >= 2]
    if len(g) < 2:
        return {"erro": "Mínimo 2 grupos com ≥2 observações"}
    stat, p = stats.levene(*g)
    return {
        "teste":            "Levene",
        "estatística W":    round(float(stat), 4),
        "p-valor":          round(float(p), 4),
        "homogêneo (α=5%)": bool(p > alpha),
        "conclusão":        "Variâncias homogêneas — não rejeita H₀" if p > alpha
                            else "Variâncias heterogêneas — rejeita H₀",
    }


def teste_homogeneidade_bartlett(*grupos, alpha: float = 0.05) -> dict:
    """Bartlett — mais potente, mas sensível à não-normalidade."""
    g = [np.asarray(x).ravel() for x in grupos if len(x) >= 2]
    if len(g) < 2:
        return {"erro": "Mínimo 2 grupos com ≥2 observações"}
    stat, p = stats.bartlett(*g)
    return {
        "teste":            "Bartlett",
        "estatística χ²":   round(float(stat), 4),
        "p-valor":          round(float(p), 4),
        "homogêneo (α=5%)": bool(p > alpha),
        "conclusão":        "Variâncias homogêneas — não rejeita H₀" if p > alpha
                            else "Variâncias heterogêneas — rejeita H₀",
    }


# ── ANOVA + Tukey HSD ──────────────────────────────────────────────────────

def anova_entre_modelos(residuos_dict: dict, alpha: float = 0.05) -> dict:
    """
    ANOVA one-way sobre os erros absolutos dos modelos.
    Inclui Tukey HSD automaticamente se houver diferença significativa.
    """
    grupos = {k: np.asarray(v).ravel() for k, v in residuos_dict.items()}
    if len(grupos) < 2:
        return {"erro": "Mínimo 2 grupos"}

    f, p = stats.f_oneway(*grupos.values())

    result = {
        "teste":                "ANOVA one-way",
        "F-estatística":        round(float(f), 4),
        "p-valor":              round(float(p), 4),
        "significativo (α=5%)": bool(p < alpha),
        "conclusão":            ("Diferença significativa entre modelos — rejeita H₀"
                                 if p < alpha else
                                 "Sem diferença significativa — não rejeita H₀"),
        "tukey_hsd":            None,
    }

    # Tukey HSD post-hoc sempre que ANOVA detecta diferença
    if p < alpha and len(grupos) >= 2:
        result["tukey_hsd"] = tukey_hsd(grupos, alpha=alpha)

    return result


def tukey_hsd(grupos: dict, alpha: float = 0.05) -> list:
    """
    Tukey HSD via statsmodels.pairwise_tukeyhsd.
    Retorna lista de comparações par-a-par.
    """
    try:
        from statsmodels.stats.multicomp import pairwise_tukeyhsd

        nomes = list(grupos.keys())
        dados  = np.concatenate([grupos[n] for n in nomes])
        labels = np.concatenate([[n] * len(grupos[n]) for n in nomes])

        res = pairwise_tukeyhsd(dados, labels, alpha=alpha)
        tabela = []
        for row in res.summary().data[1:]:   # pula cabeçalho
            tabela.append({
                "comparação":          f"{row[0]} vs {row[1]}",
                "diferença_média":     round(float(row[2]), 4),
                "p-valor (ajustado)":  round(float(row[3]), 4),
                "IC inferior":         round(float(row[4]), 4),
                "IC superior":         round(float(row[5]), 4),
                "significativo (α=5%)": bool(row[6]),
            })
        return tabela
    except Exception:
        return _tukey_manual(grupos, alpha)


def _tukey_manual(grupos: dict, alpha: float = 0.05) -> list:
    """Fallback: Tukey HSD manual via distribuição q de Studentized Range."""
    nomes  = list(grupos.keys())
    dados  = [grupos[n] for n in nomes]
    ns     = [len(d) for d in dados]
    n_tot  = sum(ns)
    k      = len(nomes)
    df_w   = n_tot - k

    ss_w   = sum(np.sum((d - d.mean()) ** 2) for d in dados)
    mse    = ss_w / df_w if df_w > 0 else 1e-10

    result = []
    for (i, ni_), (j, nj_) in combinations(enumerate(nomes), 2):
        diff = abs(dados[i].mean() - dados[j].mean())
        se   = np.sqrt(mse * (1/ns[i] + 1/ns[j]) / 2)
        q    = diff / se if se > 0 else 0
        try:
            p = float(stats.studentized_range.sf(q, k, df_w))
        except Exception:
            p = 1.0
        result.append({
            "comparação":          f"{ni_} vs {nj_}",
            "diferença_média":     round(diff, 4),
            "q-estatística":       round(q, 4),
            "p-valor":             round(p, 4),
            "significativo (α=5%)": bool(p < alpha),
        })
    return result


# ── Kruskal-Wallis + Mann-Whitney ──────────────────────────────────────────

def kruskal_wallis(residuos_dict: dict, alpha: float = 0.05) -> dict:
    """
    Kruskal-Wallis (alternativa não-paramétrica à ANOVA).
    Seguido de Mann-Whitney par-a-par com correção de Bonferroni se significativo.
    """
    grupos = {k: np.asarray(v).ravel() for k, v in residuos_dict.items()}
    if len(grupos) < 2:
        return {"erro": "Mínimo 2 grupos"}

    stat, p = stats.kruskal(*grupos.values())
    result = {
        "teste":                "Kruskal-Wallis",
        "H-estatística":        round(float(stat), 4),
        "p-valor":              round(float(p), 4),
        "significativo (α=5%)": bool(p < alpha),
        "conclusão":            ("Diferença significativa entre modelos — rejeita H₀"
                                 if p < alpha else
                                 "Sem diferença significativa — não rejeita H₀"),
        "mann_whitney":         None,
    }

    if p < alpha:
        result["mann_whitney"] = mann_whitney_pairwise(grupos, alpha=alpha)

    return result


def mann_whitney_pairwise(grupos: dict, alpha: float = 0.05) -> list:
    """Mann-Whitney U par-a-par com correção de Bonferroni."""
    nomes  = list(grupos.keys())
    n_comp = len(nomes) * (len(nomes) - 1) // 2
    result = []

    for ni, nj in combinations(nomes, 2):
        stat, p = stats.mannwhitneyu(grupos[ni], grupos[nj], alternative="two-sided")
        p_bonf  = min(float(p) * n_comp, 1.0)
        result.append({
            "comparação":                f"{ni} vs {nj}",
            "U-estatística":             round(float(stat), 4),
            "p-valor":                   round(float(p), 4),
            "p-valor (Bonferroni)":      round(p_bonf, 4),
            "significativo (α=5%)":      bool(p_bonf < alpha),
        })
    return result


# ── Diebold-Mariano ────────────────────────────────────────────────────────

def diebold_mariano(e1: np.ndarray, e2: np.ndarray,
                    h: int = 1, alpha: float = 0.05) -> dict:
    """
    Teste de Diebold-Mariano (1995) para comparação de precisão preditiva.

    H₀: os dois modelos têm desempenho equivalente (E[d_t] = 0).
    d_t = L(e1_t) - L(e2_t)  com L(·) = erro quadrático.

    e1, e2 : erros de previsão (y_true - y_pred) do mesmo conjunto de teste.
    h      : horizonte de previsão (1 = one-step-ahead).
    """
    e1, e2 = np.asarray(e1, float), np.asarray(e2, float)
    d    = e1 ** 2 - e2 ** 2
    n    = len(d)
    d_bar = d.mean()

    # Variância HAC (Newey-West) para corrigir autocorrelação até lag h-1
    gamma0 = np.var(d, ddof=1)
    if h > 1:
        gammas = [
            np.mean((d[lag:] - d_bar) * (d[:-lag] - d_bar))
            for lag in range(1, h) if lag < n
        ]
        var_d = gamma0 + 2 * sum(gammas)
    else:
        var_d = gamma0

    var_d   = max(var_d, 1e-12)
    dm_stat = d_bar / np.sqrt(var_d / n)
    p_valor = float(2 * stats.t.sf(abs(dm_stat), df=n - 1))

    return {
        "teste":                "Diebold-Mariano",
        "DM-estatística":       round(float(dm_stat), 4),
        "p-valor":              round(p_valor, 4),
        "significativo (α=5%)": bool(p_valor < alpha),
        "conclusão":            ("Desempenhos significativamente diferentes — rejeita H₀"
                                 if p_valor < alpha else
                                 "Desempenhos equivalentes — não rejeita H₀"),
        "nota":                 ("DM > 0 → modelo 1 tem maior perda (pior); "
                                 "DM < 0 → modelo 1 tem menor perda (melhor)"),
    }


def diebold_mariano_todos_pares(resultados: dict, y_test: np.ndarray) -> list:
    """Aplica DM para todos os pares de modelos. Retorna lista de comparações."""
    nomes = list(resultados.keys())
    comparacoes = []
    for m1, m2 in combinations(nomes, 2):
        e1 = y_test - resultados[m1]["y_pred"]
        e2 = y_test - resultados[m2]["y_pred"]
        dm = diebold_mariano(e1, e2)
        dm["modelos"] = f"{m1} vs {m2}"
        comparacoes.append(dm)
    return comparacoes


# ── Diagnóstico de resíduos (regressão linear) ─────────────────────────────

def durbin_watson(residuos: np.ndarray) -> dict:
    """
    Estatística de Durbin-Watson para autocorrelação serial de 1ª ordem.
    DW ≈ 2: sem autocorrelação | DW < 2: autocorrelação positiva | DW > 2: negativa.
    """
    res = np.asarray(residuos, dtype=float)
    dw = float(np.sum(np.diff(res) ** 2) / np.sum(res ** 2))
    return {
        "teste":      "Durbin-Watson",
        "estatística DW": round(dw, 4),
        "conclusão":  "Sem autocorrelação (DW ≈ 2)" if 1.5 <= dw <= 2.5
                      else ("Autocorrelação positiva" if dw < 1.5 else "Autocorrelação negativa"),
    }


def teste_breusch_pagan(residuos: np.ndarray, X: np.ndarray, alpha: float = 0.05) -> dict:
    """
    Breusch-Pagan (1979) para heterocedasticidade: regride resíduo² em todas as
    variáveis preditoras (padronizadas) e testa LM = n·R² ~ χ²(k).
    Mais completo que uma correlação simples entre previsto e resíduo².
    """
    from sklearn.preprocessing import StandardScaler
    res = np.asarray(residuos, dtype=float)
    Xs  = StandardScaler().fit_transform(np.asarray(X, dtype=float))

    n, k = Xs.shape
    e2   = res ** 2
    Xb   = np.column_stack([np.ones(n), Xs])
    coef, *_ = np.linalg.lstsq(Xb, e2, rcond=None)
    e2_hat  = Xb @ coef
    ss_reg  = np.sum((e2_hat - e2.mean()) ** 2)
    ss_tot  = np.sum((e2 - e2.mean()) ** 2)
    r2_aux  = ss_reg / ss_tot if ss_tot > 0 else 0.0
    lm      = n * r2_aux
    p_valor = float(1 - stats.chi2.cdf(lm, df=k))

    return {
        "teste":                "Breusch-Pagan",
        "estatística LM":       round(float(lm), 4),
        "gl":                   int(k),
        "p-valor":              round(p_valor, 4),
        "homocedástico (α=5%)": bool(p_valor > alpha),
        "conclusão":            "Homocedástico — não rejeita H₀" if p_valor > alpha
                                else "Heterocedástico — rejeita H₀",
    }


# ── VIF — Multicolinearidade ───────────────────────────────────────────────

def calcular_vif(df: pd.DataFrame, features: list) -> list:
    """
    Variance Inflation Factor (VIF) para multicolinearidade.
    VIF < 5: sem problema | 5-10: moderado | > 10: severo (dissertação usa >10).
    """
    from sklearn.linear_model import LinearRegression

    Xdf = df[features].dropna()
    X   = Xdf.values
    vifs = []

    for i, feat in enumerate(features):
        Xi = np.delete(X, i, axis=1)
        yi = X[:, i]
        if Xi.shape[1] == 0 or len(yi) < 3:
            vifs.append({"feature": feat, "VIF": None, "interpretação": "N/A"})
            continue
        try:
            r2  = LinearRegression().fit(Xi, yi).score(Xi, yi)
            vif = 1 / (1 - r2) if r2 < 0.9999 else 9999.0
        except Exception:
            vif = None
        if vif is not None:
            interp = ("Sem multicolinearidade (<5)"   if vif < 5 else
                      "Moderada (5–10)"                if vif < 10 else
                      "Severa — remover variável (>10)")
        else:
            interp = "N/A"
        vifs.append({
            "feature":       feat,
            "VIF":           round(float(vif), 2) if vif is not None else None,
            "interpretação": interp,
        })

    return sorted(vifs, key=lambda x: x["VIF"] or 0, reverse=True)


# ── Correlação ────────────────────────────────────────────────────────────

def correlacao_pearson_spearman(df: pd.DataFrame, x: str, y: str) -> dict:
    d = df[[x, y]].dropna()
    if len(d) < 3:
        return {"erro": "Dados insuficientes (mínimo 3)"}
    rp, pp = stats.pearsonr(d[x], d[y])
    rs, ps = stats.spearmanr(d[x], d[y])

    def interp(r: float) -> str:
        a = abs(r)
        if a >= 0.9: return "Muito forte"
        if a >= 0.7: return "Forte"
        if a >= 0.5: return "Moderada"
        if a >= 0.3: return "Fraca"
        return "Muito fraca"

    return {
        "variáveis":          f"{x} × {y}",
        "n":                  int(len(d)),
        "Pearson r":          round(float(rp), 4),
        "Pearson p-valor":    round(float(pp), 4),
        "Pearson interp.":    interp(rp),
        "Spearman ρ":         round(float(rs), 4),
        "Spearman p-valor":   round(float(ps), 4),
        "Spearman interp.":   interp(rs),
    }


def matriz_correlacao(df: pd.DataFrame, metodo: str = "pearson") -> pd.DataFrame:
    return df.select_dtypes(include=[np.number]).corr(method=metodo).round(3)
