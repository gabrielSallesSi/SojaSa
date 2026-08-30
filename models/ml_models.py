"""
4 modelos ML — Delineamento Inteiramente Casualizado (DIC):
T1 — Regressão Linear Múltipla (OLS, modelo de referência)
T2 — Random Forest    (GridSearchCV)
T3 — XGBoost          (RandomizedSearchCV)
T4 — Rede Neural MLP  (GridSearchCV)

Referências: Dissertação Projeto_Gabriel — UEG Eng. Agrícola 2025/2026
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import (
    KFold, cross_validate, GridSearchCV, RandomizedSearchCV,
)
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.compose import TransformedTargetRegressor
import warnings
warnings.filterwarnings("ignore")

try:
    from xgboost import XGBRegressor
    XGBOOST_OK = True
except ImportError:
    XGBOOST_OK = False


# ── Métricas ───────────────────────────────────────────────────────────────

def calcular_metricas(y_true: np.ndarray, y_pred: np.ndarray, nome: str = "") -> dict:
    mae  = mean_absolute_error(y_true, y_pred)
    mse  = mean_squared_error(y_true, y_pred)
    rmse = float(np.sqrt(mse))
    r2   = r2_score(y_true, y_pred)
    denom = np.where(np.abs(y_true) < 1e-9, 1.0, y_true)
    mape  = float(np.mean(np.abs((y_true - y_pred) / denom)) * 100)
    return {
        "modelo":       nome,
        "R²":           round(r2, 4),
        "MAE (kg/ha)":  round(mae, 2),
        "MSE":          round(mse, 2),
        "RMSE (kg/ha)": round(rmse, 2),
        "MAPE (%)":     round(mape, 2),
    }


# ── T1 — Regressão Linear Múltipla ────────────────────────────────────────

class ModeloRegressaoLinear:
    """
    T1 — OLS (LinearRegression).
    Escalonamento interno via Pipeline para evitar data-leakage no CV.
    Inclui diagnóstico de premissas (normalidade e homocedasticidade dos resíduos).
    """
    NOME = "Regressão Linear Múltipla"

    def __init__(self):
        self.pipeline = Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("sc",  StandardScaler()),
            ("m",   LinearRegression()),
        ])
        # Alias para compatibilidade com código legado que acessa .sc e .m
        self.sc = self.pipeline.named_steps["sc"]
        self.m  = self.pipeline.named_steps["m"]
        self.fn = []
        self.treinado    = False
        self.best_params = {}

    def treinar(self, X: np.ndarray, y: np.ndarray,
                feature_names=None, tuning: bool = False, cv_folds: int = 5):
        self.fn = list(feature_names) if feature_names is not None else [f"f{i}" for i in range(X.shape[1])]
        self.pipeline.fit(X, y)
        self.sc = self.pipeline.named_steps["sc"]
        self.m  = self.pipeline.named_steps["m"]
        self.treinado = True
        return self

    def prever(self, X: np.ndarray) -> np.ndarray:
        return self.pipeline.predict(X)

    def avaliar(self, X: np.ndarray, y: np.ndarray) -> dict:
        return calcular_metricas(y, self.prever(X), self.NOME)

    def importancia_features(self) -> pd.DataFrame:
        c = np.abs(self.m.coef_)
        total = c.sum()
        c_pct = c / total * 100 if total > 0 else c
        return (pd.DataFrame({"feature": self.fn, "importancia": c_pct})
                  .sort_values("importancia", ascending=False))

    def diagnostico_residuos(self, X: np.ndarray, y: np.ndarray) -> dict:
        """
        Normalidade (Shapiro-Wilk, KS), homocedasticidade (Breusch-Pagan
        multivariado: resíduo² regredido em todas as features) e
        autocorrelação (Durbin-Watson) — mesmo protocolo da dissertação
        (Tabela 11, seção 5.8).
        """
        from scipy import stats as sp
        from utils.statistical_analysis import teste_breusch_pagan, durbin_watson

        res  = y - self.prever(X)

        v_sw = res[:5000] if len(res) > 5000 else res
        w, p_sw = sp.shapiro(v_sw)

        mu, sigma = res.mean(), res.std()
        stat_ks, p_ks = sp.kstest(res, "norm", args=(mu, sigma))

        bp = teste_breusch_pagan(res, X)
        dw = durbin_watson(res)

        return {
            "shapiro_W":           round(float(w), 4),
            "shapiro_p":           round(float(p_sw), 4),
            "residuos_normais_SW": bool(p_sw > 0.05),
            "ks_D":                round(float(stat_ks), 4),
            "ks_p":                round(float(p_ks), 4),
            "residuos_normais_KS": bool(p_ks > 0.05),
            "bp_lm":               bp["estatística LM"],
            "bp_p":                bp["p-valor"],
            "homoscedastico":      bp["homocedástico (α=5%)"],
            "dw":                  dw["estatística DW"],
            "dw_conclusao":        dw["conclusão"],
        }


# ── T2 — Random Forest ────────────────────────────────────────────────────

class ModeloRandomForest:
    """
    T2 — Random Forest com GridSearchCV opcional (dissertação seção 4.4).
    """
    NOME = "Random Forest"

    def __init__(self):
        self.pipeline = Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("m",   RandomForestRegressor(
                n_estimators=300, max_features="sqrt", min_samples_leaf=2,
                random_state=42, n_jobs=1,
            )),
        ])
        self.m  = self.pipeline.named_steps["m"]
        self.fn = []
        self.treinado    = False
        self.best_params = {}

    def treinar(self, X: np.ndarray, y: np.ndarray,
                feature_names=None, tuning: bool = False, cv_folds: int = 5):
        self.fn = list(feature_names) if feature_names is not None else [f"f{i}" for i in range(X.shape[1])]

        if tuning:
            param_grid = {
                "m__n_estimators":    [100, 200, 500],
                "m__max_depth":       [None, 5, 10, 20],
                "m__min_samples_leaf":[1, 2, 4],
                "m__max_features":    ["sqrt", "log2", 0.5],
            }
            gs = GridSearchCV(
                Pipeline([
                    ("imp", SimpleImputer(strategy="median")),
                    ("m",   RandomForestRegressor(random_state=42, n_jobs=1)),
                ]),
                param_grid,
                cv=cv_folds,
                scoring="neg_root_mean_squared_error",
                n_jobs=1,
                refit=True,
                verbose=0,
            )
            gs.fit(X, y)
            self.pipeline    = gs.best_estimator_
            self.best_params = {k.replace("m__", ""): v
                                for k, v in gs.best_params_.items()}
        else:
            self.pipeline.fit(X, y)

        self.m        = self.pipeline.named_steps["m"]
        self.treinado = True
        return self

    def prever(self, X: np.ndarray) -> np.ndarray:
        return self.pipeline.predict(X)

    def avaliar(self, X: np.ndarray, y: np.ndarray) -> dict:
        return calcular_metricas(y, self.prever(X), self.NOME)

    def importancia_features(self) -> pd.DataFrame:
        imp = self.m.feature_importances_ * 100
        return (pd.DataFrame({"feature": self.fn, "importancia": imp})
                  .sort_values("importancia", ascending=False))


# ── T3 — XGBoost ──────────────────────────────────────────────────────────

class ModeloXGBoost:
    """
    T3 — XGBoost com RandomizedSearchCV opcional (dissertação seção 4.4).
    """
    NOME = "XGBoost"

    def __init__(self):
        if not XGBOOST_OK:
            raise ImportError("XGBoost não instalado: pip install xgboost")
        self.pipeline = Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("m",   XGBRegressor(
                n_estimators=300, learning_rate=0.05, max_depth=4,
                subsample=0.8, colsample_bytree=0.8,
                random_state=42, verbosity=0,
            )),
        ])
        self.m  = self.pipeline.named_steps["m"]
        self.fn = []
        self.treinado    = False
        self.best_params = {}

    def treinar(self, X: np.ndarray, y: np.ndarray,
                feature_names=None, tuning: bool = False, cv_folds: int = 5):
        self.fn = list(feature_names) if feature_names is not None else [f"f{i}" for i in range(X.shape[1])]

        if tuning:
            param_dist = {
                "m__learning_rate": [0.01, 0.05, 0.1, 0.3],
                "m__n_estimators":  [100, 300, 500],
                "m__max_depth":     [3, 5, 7],
                "m__subsample":     [0.6, 0.8, 1.0],
                "m__reg_alpha":     [0, 0.1, 1.0],
                "m__reg_lambda":    [1, 5, 10],
            }
            rs = RandomizedSearchCV(
                Pipeline([
                    ("imp", SimpleImputer(strategy="median")),
                    ("m",   XGBRegressor(random_state=42, verbosity=0)),
                ]),
                param_dist,
                n_iter=50,
                cv=cv_folds,
                scoring="neg_root_mean_squared_error",
                n_jobs=1,
                refit=True,
                random_state=42,
                verbose=0,
            )
            rs.fit(X, y)
            self.pipeline    = rs.best_estimator_
            self.best_params = {k.replace("m__", ""): v
                                for k, v in rs.best_params_.items()}
        else:
            self.pipeline.fit(X, y)

        self.m        = self.pipeline.named_steps["m"]
        self.treinado = True
        return self

    def prever(self, X: np.ndarray) -> np.ndarray:
        return self.pipeline.predict(X)

    def avaliar(self, X: np.ndarray, y: np.ndarray) -> dict:
        return calcular_metricas(y, self.prever(X), self.NOME)

    def importancia_features(self) -> pd.DataFrame:
        imp = self.m.feature_importances_ * 100
        return (pd.DataFrame({"feature": self.fn, "importancia": imp})
                  .sort_values("importancia", ascending=False))


# ── T4 — RNA-MLP ──────────────────────────────────────────────────────────

def _mlp_pipeline(**mlp_kwargs) -> Pipeline:
    return Pipeline([
        ("imp", SimpleImputer(strategy="median")),
        ("sc",  StandardScaler()),
        ("m",   MLPRegressor(**mlp_kwargs)),
    ])


class ModeloMLP:
    """
    T4 — Rede Neural Artificial MLP com early stopping.
    Pipeline com StandardScaler para evitar data-leakage no CV.
    O alvo (y) também é padronizado via TransformedTargetRegressor:
    sem isso, a inicialização de pesos e a taxa de aprendizado do Adam
    ficam descalibradas para saídas em milhares (kg/ha), e a rede não
    converge (loss explode, R² fica muito negativo).
    GridSearchCV opcional (dissertação seção 4.4).
    """
    NOME = "Rede Neural (MLP)"

    def __init__(self):
        self.pipeline = TransformedTargetRegressor(
            regressor=_mlp_pipeline(
                hidden_layer_sizes=(128, 64, 32),
                activation="relu",
                solver="adam",
                max_iter=1000,
                early_stopping=True,
                n_iter_no_change=20,
                random_state=42,
            ),
            transformer=StandardScaler(),
        )
        self.fn = []
        self.treinado    = False
        self.best_params = {}

    def treinar(self, X: np.ndarray, y: np.ndarray,
                feature_names=None, tuning: bool = False, cv_folds: int = 5):
        self.fn = list(feature_names) if feature_names is not None else [f"f{i}" for i in range(X.shape[1])]

        if tuning:
            param_grid = {
                "regressor__m__hidden_layer_sizes": [(64, 32), (128, 64), (128, 64, 32), (64, 32, 16)],
                "regressor__m__activation":         ["relu", "tanh"],
                "regressor__m__alpha":              [0.0001, 0.001, 0.01],
                "regressor__m__learning_rate_init": [0.001, 0.01],
            }
            gs = GridSearchCV(
                TransformedTargetRegressor(
                    regressor=_mlp_pipeline(
                        solver="adam", max_iter=500,
                        early_stopping=True, n_iter_no_change=20,
                        random_state=42,
                    ),
                    transformer=StandardScaler(),
                ),
                param_grid,
                cv=cv_folds,
                scoring="neg_root_mean_squared_error",
                n_jobs=1,
                refit=True,
                verbose=0,
            )
            gs.fit(X, y)
            self.pipeline    = gs.best_estimator_
            self.best_params = {k.replace("regressor__m__", ""): v
                                for k, v in gs.best_params_.items()}
        else:
            self.pipeline.fit(X, y)

        self.treinado = True
        return self

    def prever(self, X: np.ndarray) -> np.ndarray:
        return self.pipeline.predict(X)

    def avaliar(self, X: np.ndarray, y: np.ndarray) -> dict:
        return calcular_metricas(y, self.prever(X), self.NOME)

    def importancia_features(self) -> pd.DataFrame:
        m = self.pipeline.regressor_.named_steps["m"]
        w = np.abs(m.coefs_[0]).mean(axis=1)
        total = w.sum()
        w = w / total * 100 if total > 0 else w
        return (pd.DataFrame({"feature": self.fn, "importancia": w})
                  .sort_values("importancia", ascending=False))


# ── Treinar todos ──────────────────────────────────────────────────────────

_CLS_MAP = {
    "Regressão Linear": ModeloRegressaoLinear,
    "Random Forest":    ModeloRandomForest,
    "XGBoost":          ModeloXGBoost,
    "MLP":              ModeloMLP,
}


def treinar_todos(X_train: np.ndarray, y_train: np.ndarray,
                  X_test: np.ndarray,  y_test: np.ndarray,
                  feature_names: list, modelos_sel: list,
                  tuning: bool = False, cv_folds: int = 5) -> dict:
    """
    Treina todos os modelos selecionados.
    tuning=True ativa GridSearchCV/RandomizedSearchCV (mais lento).
    """
    import traceback, time
    resultados = {}

    for nome in modelos_sel:
        if nome not in _CLS_MAP:
            continue
        t0 = time.time()
        print(f"[treinar_todos] iniciando '{nome}'...", flush=True)
        try:
            m = _CLS_MAP[nome]()
            m.treinar(X_train, y_train,
                      feature_names=feature_names,
                      tuning=tuning,
                      cv_folds=cv_folds)
            y_pred = m.prever(X_test)
            resultados[m.NOME] = {
                "modelo":      m,
                "metricas":    m.avaliar(X_test, y_test),
                "y_pred":      y_pred,
                "importancia": m.importancia_features(),
                "best_params": getattr(m, "best_params", {}),
            }
            print(f"[treinar_todos] '{nome}' concluído em {time.time()-t0:.1f}s", flush=True)
        except Exception as e:
            traceback.print_exc()
            print(f"[ml_models] Erro no modelo '{nome}': {e}", flush=True)

    return resultados


# ── Validação cruzada por fold (para análise estatística e boxplot) ─────────

def validacao_cruzada_folds(X: np.ndarray, y: np.ndarray,
                             feature_names: list, modelos_sel: list,
                             n_splits: int = 10, seed: int = 42) -> dict:
    """
    Executa k-fold CV para cada modelo e retorna erros por fold.
    Usado para: boxplot comparativo, ANOVA, Kruskal-Wallis.

    Retorna dict: modelo_nome -> {
        fold_rmse, fold_mae, fold_r2,   # listas por fold
        rmse_mean, rmse_std, r2_mean, r2_std,
        fold_erros_abs,                  # lista de arrays para boxplot
    }
    """
    import time
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
    resultado_cv = {}

    for nome in modelos_sel:
        if nome not in _CLS_MAP:
            continue
        t0 = time.time()
        print(f"[validacao_cruzada_folds] iniciando '{nome}' ({n_splits} folds)...", flush=True)
        fold_rmse, fold_mae, fold_r2, fold_erros_abs = [], [], [], []
        oof_y_true, oof_y_pred = [], []

        for tr_idx, te_idx in kf.split(X):
            Xtr, Xte = X[tr_idx], X[te_idx]
            ytr, yte = y[tr_idx], y[te_idx]
            try:
                m = _CLS_MAP[nome]()
                m.treinar(Xtr, ytr, feature_names=feature_names, tuning=False)
                yp   = m.prever(Xte)
                errs = np.abs(yte - yp)
                fold_erros_abs.append(errs.tolist())
                fold_rmse.append(float(np.sqrt(mean_squared_error(yte, yp))))
                fold_mae.append(float(mean_absolute_error(yte, yp)))
                fold_r2.append(float(r2_score(yte, yp)))
                oof_y_true.extend(yte.tolist())
                oof_y_pred.extend(np.asarray(yp).tolist())
            except Exception as e:
                print(f"[CV fold] {nome}: {e}", flush=True)

        print(f"[validacao_cruzada_folds] '{nome}' concluído em {time.time()-t0:.1f}s", flush=True)
        nome_modelo = _CLS_MAP[nome].NOME
        resultado_cv[nome_modelo] = {
            "fold_rmse":      fold_rmse,
            "fold_mae":       fold_mae,
            "fold_r2":        fold_r2,
            "fold_erros_abs": fold_erros_abs,
            "rmse_mean":      round(float(np.mean(fold_rmse)), 2) if fold_rmse else None,
            "rmse_std":       round(float(np.std(fold_rmse)),  2) if fold_rmse else None,
            "mae_mean":       round(float(np.mean(fold_mae)),  2) if fold_mae  else None,
            "r2_mean":        round(float(np.mean(fold_r2)),   4) if fold_r2   else None,
            "r2_std":         round(float(np.std(fold_r2)),    4) if fold_r2   else None,
            # Out-of-fold: todas as previsões da CV concatenadas na MESMA ordem
            # de folds para todos os modelos (mesmo KFold+seed) — usado pelo
            # Diebold-Mariano sobre n=660, igual à dissertação (seção 5.7).
            "y_true_oof":     np.array(oof_y_true),
            "y_pred_oof":     np.array(oof_y_pred),
        }

    return resultado_cv


# ── Importância por permutação ─────────────────────────────────────────────

def importancia_permutacao(modelo, X_test: np.ndarray, y_test: np.ndarray,
                            feature_names: list, n_repeats: int = 20,
                            seed: int = 42) -> pd.DataFrame:
    """
    Importância por permutação (ΔR²) no conjunto de teste — mede a queda de
    desempenho ao embaralhar cada variável, n_repeats vezes (dissertação
    seção 5.9, Tabela 12).
    """
    from sklearn.inspection import permutation_importance

    r = permutation_importance(modelo.pipeline, X_test, y_test,
                               n_repeats=n_repeats, random_state=seed, n_jobs=1)
    return (pd.DataFrame({
                "feature":           feature_names,
                "importancia_mean":  r.importances_mean,
                "importancia_std":   r.importances_std,
            })
            .sort_values("importancia_mean", ascending=False)
            .reset_index(drop=True))


# ── Tabela comparativa ─────────────────────────────────────────────────────

def tabela_comparativa(resultados: dict) -> pd.DataFrame:
    return (pd.DataFrame([v["metricas"] for v in resultados.values()])
              .sort_values("R²", ascending=False)
              .reset_index(drop=True))
