"""Validação temporal (origem móvel) do SojaPredict GO.
Para cada safra-alvo Y de 2020 a 2025, treina com as safras anteriores a Y e prevê Y.
Compara: (a) modelos com as 14 variáveis climáticas, como no sistema;
(b) os mesmos modelos sobre a produtividade sem tendência linear estadual (ajustada só no treino);
(c) linhas de base: média histórica do município; tendência estadual; tendência + efeito do município.
Rodar na raiz do repositório: python validacao_temporal/validacao_temporal_sojapredict.py
Gera validacao_temporal_resumo.csv e validacao_temporal_por_safra.csv nesta pasta.
"""
import os, sys, numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '.')
from utils.preprocessor import carregar_dataset, get_X_y
from models.ml_models import treinar_todos
from sklearn.metrics import r2_score, mean_squared_error

df = carregar_dataset(); X, y, fn = get_X_y(df)[:3]
ano = df['ano'].values; mun = df['municipio'].values
MODS = ["Regressão Linear", "Random Forest", "XGBoost", "MLP"]
pred = {}; obs = []; anos = []

def add(nome, p): pred.setdefault(nome, []).append(p)

for Y in range(2020, 2026):
    tr = ano < Y; te = ano == Y
    out = treinar_todos(X[tr], y[tr], X[te], y[te], fn, MODS, cv_folds=5)
    for n, r in out.items(): add(n + " (sem tendência)", r['y_pred'])
    c = np.polyfit(ano[tr], y[tr], 1)
    t_tr, t_te = np.polyval(c, ano[tr]), np.polyval(c, ano[te])
    out = treinar_todos(X[tr], y[tr] - t_tr, X[te], y[te] - t_te, fn, MODS, cv_folds=5)
    for n, r in out.items(): add(n + " (com tendência)", r['y_pred'] + t_te)
    hist = pd.Series(y[tr]).groupby(mun[tr]).mean()
    add("Base: média histórica do município", pd.Series(mun[te]).map(hist).values)
    add("Base: tendência estadual", t_te)
    ef = pd.Series(y[tr] - t_tr).groupby(mun[tr]).mean()
    add("Base: tendência + efeito do município", t_te + pd.Series(mun[te]).map(ef).values)
    obs.append(y[te]); anos += [Y] * te.sum()

yt = np.concatenate(obs); anos = np.array(anos)
linhas, por_ano = [], []
for n, l in pred.items():
    p = np.concatenate(l)
    linhas.append(dict(abordagem=n, R2=r2_score(yt, p), RMSE=mean_squared_error(yt, p) ** .5,
                       MAE=np.mean(abs(p - yt)), MAPE=np.mean(abs(p - yt) / yt) * 100, vies=np.mean(p - yt)))
    for Y in range(2020, 2026):
        m = anos == Y
        por_ano.append(dict(abordagem=n, safra=Y, RMSE=mean_squared_error(yt[m], p[m]) ** .5,
                            vies=np.mean(p[m] - yt[m]), r_pearson=np.corrcoef(yt[m], p[m])[0, 1]))
pd.DataFrame(linhas).round(3).to_csv(os.path.join(AQUI, 'validacao_temporal_resumo.csv'), index=False)
pd.DataFrame(por_ano).round(3).to_csv(os.path.join(AQUI, 'validacao_temporal_por_safra.csv'), index=False)
pd.set_option('display.width', 220)
print(pd.DataFrame(linhas).round(3).to_string())
print(pd.Series(yt).groupby(anos).mean().round(1).to_dict())
