"""
Validacao agrupada por municipio (GroupKFold / GroupShuffleSplit)
==================================================================

Objetivo: reproduzir a Tabela 6 (particao treino/teste 80/20) e a
Tabela 7 (validacao cruzada 10-fold) da dissertacao, mas garantindo
que nenhum municipio apareca simultaneamente em treino e teste ou em
treino e validacao. Isso testa se o desempenho reportado (R2 = 0,562
para o Random Forest) se mantem quando a informacao especifica de
cada municipio nao pode "vazar" entre as safras.

Como usar
---------
1. Ajuste a secao "CONFIGURACAO" abaixo com o caminho do seu arquivo
   e os nomes reais das colunas (municipio, safra, produtividade e as
   14 variaveis preditoras).
2. Rode o script. Ele imprime duas tabelas: a validacao original
   (embaralhamento aleatorio, para referencia) e a validacao agrupada
   por municipio. Compare os dois R2 do Random Forest.
3. Se a diferenca for pequena (poucos centesimos de R2), voce pode
   reportar isso na dissertacao como confirmacao de robustez. Se for
   grande, é melhor voce descrever esse resultado antes da banca
   perguntar.
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, GroupKFold
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import xgboost as xgb

# ============================== CONFIGURACAO ==============================
CAMINHO_DADOS = r"J:\Desenvolvimento - Mestrado\projeto_final_V2\sojapredict-lp\data\dataset_integrado_soja_go_2014_2024.csv"
CSV_SEPARADOR = ","
CSV_ENCODING = "utf-8-sig"   # utf-8-sig resolve o BOM que o Excel adiciona ao salvar CSV
COL_MUNICIPIO = "municipio"
COL_SAFRA = "safra"
COL_ALVO = "produtividade_kg_ha"

COLS_PREDITORAS = [
    "temp_media_anual_C", "temp_max_media_anual_C", "temp_min_media_anual_C",
    "amplitude_termica_C", "precipitacao_total_mm", "umidade_relativa_media_pct",
    "pet_anual_mm", "etr_anual_mm", "arm_final_mm", "def_hidrico_mm",
    "exc_hidrico_mm", "razao_etr_pet", "indice_aridez", "chuva_por_grau",
]

SEED = 42
# ============================================================================


def carregar_dados():
    df = pd.read_csv(CAMINHO_DADOS, sep=CSV_SEPARADOR, encoding=CSV_ENCODING)
    faltantes = [c for c in COLS_PREDITORAS + [COL_ALVO, COL_MUNICIPIO] if c not in df.columns]
    if faltantes:
        raise ValueError(
            f"Colunas nao encontradas no arquivo: {faltantes}. "
            "Ajuste COL_MUNICIPIO, COL_ALVO e COLS_PREDITORAS na secao CONFIGURACAO."
        )
    return df


def metricas(y_true, y_pred):
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    r2 = r2_score(y_true, y_pred)
    return {"R2": r2, "RMSE": rmse, "MAE": mae, "MAPE": mape}


def construir_modelos():
    # mesmos hiperparametros reportados na dissertacao (Tabela 6 / secao 4.4)
    return {
        "T1 - Regressao Linear": Pipeline([
            ("scaler", StandardScaler()),
            ("modelo", LinearRegression()),
        ]),
        "T2 - Random Forest": Pipeline([
            ("scaler", StandardScaler()),
            ("modelo", RandomForestRegressor(n_estimators=300, random_state=SEED)),
        ]),
        "T3 - XGBoost": Pipeline([
            ("scaler", StandardScaler()),
            ("modelo", xgb.XGBRegressor(
                n_estimators=300, learning_rate=0.05, max_depth=4,
                random_state=SEED, verbosity=0,
            )),
        ]),
        "T4 - MLP": Pipeline([
            ("scaler", StandardScaler()),
            ("modelo", MLPRegressor(
                hidden_layer_sizes=(128, 64, 32), activation="relu",
                early_stopping=True, random_state=SEED, max_iter=2000,
            )),
        ]),
    }


def validar_particao_80_20_agrupada(df):
    """Equivalente agrupado por municipio da Tabela 6."""
    X = df[COLS_PREDITORAS].values
    y = df[COL_ALVO].values
    grupos = df[COL_MUNICIPIO].values

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=SEED)
    idx_treino, idx_teste = next(splitter.split(X, y, groups=grupos))

    municipios_treino = set(grupos[idx_treino])
    municipios_teste = set(grupos[idx_teste])
    intersecao = municipios_treino & municipios_teste
    print(f"Municipios em treino: {len(municipios_treino)} | "
          f"em teste: {len(municipios_teste)} | "
          f"sobrepostos: {len(intersecao)} (deve ser 0)\n")

    resultados = {}
    for nome, modelo in construir_modelos().items():
        modelo.fit(X[idx_treino], y[idx_treino])
        pred = modelo.predict(X[idx_teste])
        resultados[nome] = metricas(y[idx_teste], pred)

    print("=== Particao 80/20 agrupada por municipio (equivalente a Tabela 6) ===")
    print(pd.DataFrame(resultados).T.round(4))
    print()
    return resultados


def validar_cv_10fold_agrupada(df):
    """Equivalente agrupado por municipio da Tabela 7 (10-fold CV)."""
    X = df[COLS_PREDITORAS].values
    y = df[COL_ALVO].values
    grupos = df[COL_MUNICIPIO].values

    gkf = GroupKFold(n_splits=10)
    modelos = construir_modelos()
    resultados_por_modelo = {nome: [] for nome in modelos}

    for idx_treino, idx_valid in gkf.split(X, y, groups=grupos):
        for nome, modelo in construir_modelos().items():
            modelo.fit(X[idx_treino], y[idx_treino])
            pred = modelo.predict(X[idx_valid])
            resultados_por_modelo[nome].append(metricas(y[idx_valid], pred))

    print("=== Validacao cruzada 10-fold agrupada por municipio (equivalente a Tabela 7) ===")
    for nome, lista_metricas in resultados_por_modelo.items():
        df_metricas = pd.DataFrame(lista_metricas)
        media = df_metricas.mean()
        desvio = df_metricas.std()
        print(f"{nome}: R2 = {media['R2']:.3f} +/- {desvio['R2']:.3f} | "
              f"RMSE = {media['RMSE']:.1f} +/- {desvio['RMSE']:.1f}")
    print()
    return resultados_por_modelo


if __name__ == "__main__":
    dados = carregar_dados()
    print(f"Total de observacoes: {len(dados)} | "
          f"Municipios unicos: {dados[COL_MUNICIPIO].nunique()}\n")

    validar_particao_80_20_agrupada(dados)
    validar_cv_10fold_agrupada(dados)

    print(
        "Compare os R2 acima com os da Tabela 6 (T2 = 0,562) e da Tabela 7 "
        "da dissertacao. Se a queda for pequena, cite essa validacao agrupada "
        "como analise de robustez na secao 5.4 ou 5.5. Se a queda for grande, "
        "declare isso na secao 5.12.4 (Limitacoes) e ajuste o discurso sobre "
        "generalizacao do modelo para novos municipios."
    )
