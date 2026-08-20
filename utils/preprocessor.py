"""
Pré-processamento e feature engineering.

Inclui:
- Carregamento robusto de CSV/XLSX
- Geração de dados sintéticos para modo demo
- Detecção de outliers (Z-score e IQR)
- Imputação por mediana ou KNN
- Feature engineering: balanço hídrico Thornthwaite-Mather + Hargreaves-Samani
- arm_final_mm incluído em FEATURES_MODELO (dissertação seção 4.3)
"""
import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer, KNNImputer
import warnings
warnings.filterwarnings("ignore")


# ── Estações INMET em Goiás ────────────────────────────────────────────────

COORD_ESTACOES = {
    "A001": (-16.64, -49.22, "Goiânia"),
    "A041": (-16.33, -48.95, "Anápolis"),
    "A043": (-17.80, -50.93, "Rio Verde"),
    "A046": (-17.88, -51.72, "Jataí"),
    "A002": (-18.17, -47.94, "Catalão"),
    "A044": (-15.54, -47.33, "Formosa"),
    "A045": (-14.09, -46.37, "Posse"),
    "A048": (-18.42, -49.22, "Itumbiara"),
}

ASSOC_MUN_ESTACAO = {
    "Rio Verde":        "A043", "Jataí":       "A046", "Mineiros":     "A046",
    "Chapadão do Céu":  "A046", "Montividiu":  "A043", "Serranópolis": "A046",
    "Goiatuba":         "A048", "Itumbiara":   "A048", "Catalão":      "A002",
    "Cristalina":       "A002", "Jussara":     "A001", "Perolândia":   "A043",
    "Caiapônia":        "A046", "Doverlândia": "A046", "Porteirão":    "A048",
}

# ── Features do modelo (dissertação seção 4.3) ─────────────────────────────
# Inclui arm_final_mm conforme balanço hídrico Thornthwaite-Mather

FEATURES_MODELO = [
    # Temperatura
    "temp_media_anual_C",
    "temp_max_media_anual_C",
    "temp_min_media_anual_C",
    "amplitude_termica_C",
    # Precipitação e umidade
    "precipitacao_total_mm",
    "umidade_relativa_media_pct",
    # Balanço hídrico (Thornthwaite-Mather, 1955)
    "pet_anual_mm",          # Evapotranspiração potencial (Hargreaves-Samani, FAO-56)
    "etr_anual_mm",          # Evapotranspiração real
    "arm_final_mm",          # Armazenamento de água no solo
    "def_hidrico_mm",        # Déficit hídrico
    "exc_hidrico_mm",        # Excedente hídrico
    "razao_etr_pet",         # Índice de atendimento hídrico (ETR/PET)
    # Índices derivados
    "indice_aridez",
    "chuva_por_grau",
]

TARGET = "produtividade_kg_ha"


# ── Normalização de nomes de colunas ──────────────────────────────────────

def _normalizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """Restaura sufixo _C maiúsculo nas colunas de temperatura."""
    mapa = {
        "temp_media_anual_c":     "temp_media_anual_C",
        "temp_max_media_anual_c": "temp_max_media_anual_C",
        "temp_min_media_anual_c": "temp_min_media_anual_C",
        "amplitude_termica_c":    "amplitude_termica_C",
    }
    return df.rename(columns={k: v for k, v in mapa.items() if k in df.columns})


# ── Leitura de arquivo ────────────────────────────────────────────────────

def _ler_arquivo(caminho) -> pd.DataFrame:
    from pathlib import Path
    ext = Path(caminho).suffix.lower()
    if ext in (".xlsx", ".xls"):
        return pd.read_excel(caminho)
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return pd.read_csv(caminho, encoding=enc)
        except (UnicodeDecodeError, Exception):
            continue
    raise ValueError(f"Não foi possível ler: {caminho}")


# ── Carregamento do dataset ───────────────────────────────────────────────

def carregar_dataset(data_dir=None) -> pd.DataFrame:
    """
    Carrega dataset do disco. Ordem de prioridade:
      1. Nomes canônicos  2. Qualquer CSV/XLSX com produtividade_kg_ha  3. Dados sintéticos
    """
    from pathlib import Path

    if data_dir is None:
        data_dir = Path(__file__).parent.parent / "data"
    data_dir = Path(data_dir)

    nomes_base = [
        "dataset_integrado_soja_go_2014_2024",
        "inmet_climatico_estacoes_go_2014_2025",
        "dataset_soja_go",
    ]

    for nome in nomes_base:
        for ext in (".xlsx", ".xls", ".csv"):
            arq = data_dir / (nome + ext)
            if arq.exists():
                return _normalizar_colunas(_ler_arquivo(arq))

    # Correção de bug histórico (.csv.csv)
    arq = data_dir / "dataset_integrado_soja_go_2014_2024.csv.csv"
    if arq.exists():
        return _normalizar_colunas(_ler_arquivo(arq))

    # Varredura geral
    for ext in (".xlsx", ".xls", ".csv"):
        for arq in sorted(data_dir.glob(f"*{ext}")):
            try:
                df = _ler_arquivo(arq)
                if "produtividade_kg_ha" in [c.lower() for c in df.columns]:
                    return _normalizar_colunas(df)
            except Exception:
                continue

    return gerar_dados_sinteticos()


# ── Balanço hídrico (Thornthwaite-Mather) ────────────────────────────────

def _bh_anual(precip: float, pet: float, cad: float = 100.0):
    """
    Balanço hídrico simplificado anual — Thornthwaite-Mather (1955).
    Retorna: (etr, arm, def_hid, exc_hid) todos em mm.
    """
    P, EP = max(float(precip), 0.0), max(float(pet), 0.0)
    if P >= EP:
        exc = max(P - EP - min(cad, P - EP), 0.0)
        arm = min(cad, P - EP)
        return round(EP, 1), round(arm, 1), 0.0, round(exc, 1)
    arm = cad * np.exp((P - EP) / cad)
    arm = max(0.0, min(cad, arm))
    etr = min(P + (cad - arm), EP)
    return round(etr, 1), round(arm, 1), round(EP - etr, 1), 0.0


# ── Dados sintéticos (modo demo) ──────────────────────────────────────────

def gerar_dados_sinteticos(anos=None) -> pd.DataFrame:
    """Dados sintéticos baseados em médias reais CONAB/INMET — modo demo."""
    if anos is None:
        anos = list(range(2014, 2025))

    rng = np.random.default_rng(42)
    municipios = [
        "Rio Verde", "Jataí", "Mineiros", "Chapadão do Céu", "Montividiu",
        "Serranópolis", "Goiatuba", "Itumbiara", "Catalão", "Cristalina",
        "Anápolis", "Formosa", "Posse", "Jussara", "Perolândia",
    ]
    prod_base  = {2014:2900, 2015:2650, 2016:3100, 2017:3250, 2018:3180,
                  2019:3300, 2020:3420, 2021:2800, 2022:3500, 2023:3600, 2024:3660}
    chuva_base = {2014:1420, 2015:1180, 2016:1560, 2017:1380, 2018:1310,
                  2019:1490, 2020:1620, 2021:980,  2022:1550, 2023:1480, 2024:1421}

    estacoes = {m: list(ASSOC_MUN_ESTACAO.values())[i % 8]
                for i, m in enumerate(municipios)}

    rows = []
    for mun in municipios:
        for ano in anos:
            tm  = 23.5 + (ano - 2014) * 0.05 + rng.normal(0, 0.5)
            tx  = tm + 5.5 + rng.normal(0, 0.3)
            tn  = tm - 5.0 + rng.normal(0, 0.3)
            p   = chuva_base.get(ano, 1400) * (1 + rng.normal(0, 0.08))
            u   = 65 + rng.normal(0, 4)
            # Hargreaves-Samani (aproximação FAO-56 para Ra médio de Goiás 16-18°S)
            Ra  = 37.5 * 0.408
            pet = round(0.0023 * (tm + 17.8) * (max(tx - tn, 0) ** 0.5) * Ra * 365, 1)
            etr, arm, defh, exc = _bh_anual(p, pet)
            ia  = round(p / pet, 3)  if pet > 0 else 0.0
            cpg = round(p / tm, 2)   if tm > 0  else 0.0
            rows.append({
                "ano":             ano,
                "municipio_id":    f"52{municipios.index(mun) + 1:04d}",
                "municipio_nome":  mun,
                "uf":              "GO",
                "produtividade_kg_ha": round(
                    max(1500, min(5500, prod_base.get(ano, 3200) + rng.normal(0, 200)))
                ),
                "produtividade_sc_ha": 0,
                "estacao_id":      estacoes[mun],
                "estacao_nome":    COORD_ESTACOES.get(estacoes[mun], ("", "", "?"))[2],
                "latitude":        COORD_ESTACOES.get(estacoes[mun], (0, 0, ""))[0],
                "longitude":       COORD_ESTACOES.get(estacoes[mun], (0, 0, ""))[1],
                "temp_media_anual_C":         round(tm, 2),
                "temp_max_media_anual_C":     round(tx, 2),
                "temp_min_media_anual_C":     round(tn, 2),
                "amplitude_termica_C":        round(tx - tn, 1),
                "precipitacao_total_mm":      round(p, 1),
                "umidade_relativa_media_pct": round(u, 1),
                "pet_anual_mm":               pet,
                "etr_anual_mm":               etr,
                "arm_final_mm":               arm,
                "def_hidrico_mm":             defh,
                "exc_hidrico_mm":             exc,
                "razao_etr_pet":              round(etr / pet, 3) if pet > 0 else np.nan,
                "indice_aridez":              ia,
                "chuva_por_grau":             cpg,
            })

    df = pd.DataFrame(rows)
    df["produtividade_sc_ha"] = (df["produtividade_kg_ha"] / 60).round(1)
    return df.sort_values(["municipio_nome", "ano"]).reset_index(drop=True)


# ── Detecção de outliers ───────────────────────────────────────────────────

def detectar_outliers_zscore(df: pd.DataFrame, colunas: list,
                              threshold: float = 3.0) -> pd.DataFrame:
    """
    Identifica outliers pelo escore Z (|z| > threshold).
    Retorna DataFrame com coluna 'outlier_zscore' booleana.
    """
    df_out = df.copy()
    mask = pd.Series(False, index=df.index)
    for col in colunas:
        if col not in df.columns:
            continue
        s = df[col].dropna()
        z = np.abs((df[col] - s.mean()) / s.std())
        mask |= (z > threshold)
    df_out["outlier_zscore"] = mask
    return df_out


def detectar_outliers_iqr(df: pd.DataFrame, colunas: list,
                           fator: float = 1.5) -> pd.DataFrame:
    """
    Identifica outliers pelo intervalo interquartílico (IQR).
    Retorna DataFrame com coluna 'outlier_iqr' booleana.
    """
    df_out = df.copy()
    mask = pd.Series(False, index=df.index)
    for col in colunas:
        if col not in df.columns:
            continue
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lb  = q1 - fator * iqr
        ub  = q3 + fator * iqr
        mask |= ((df[col] < lb) | (df[col] > ub))
    df_out["outlier_iqr"] = mask
    return df_out


def resumo_outliers(df: pd.DataFrame, colunas: list) -> list:
    """Retorna contagem de outliers por variável (Z-score e IQR)."""
    resultado = []
    for col in colunas:
        if col not in df.columns:
            continue
        s = df[col].dropna()
        mu, sigma = s.mean(), s.std()
        z_out = int(((np.abs((s - mu) / sigma) if sigma > 0 else pd.Series(0, index=s.index)) > 3).sum())
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        iqr_out = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())
        resultado.append({
            "variável":        col,
            "n":               int(len(s)),
            "outliers_zscore": z_out,
            "outliers_iqr":    iqr_out,
            "pct_zscore":      round(z_out / len(s) * 100, 1) if len(s) > 0 else 0,
            "pct_iqr":         round(iqr_out / len(s) * 100, 1) if len(s) > 0 else 0,
        })
    return resultado


# ── Construção de X, y ────────────────────────────────────────────────────

def get_X_y(df: pd.DataFrame, features=None,
            imputar: bool = True, metodo_imputacao: str = "median"):
    """
    Extrai X e y do DataFrame.

    metodo_imputacao: "median" | "mean" | "knn"
    """
    if features is None:
        features = [f for f in FEATURES_MODELO if f in df.columns]

    df_m = df[features + [TARGET]].dropna(subset=[TARGET])
    X = df_m[features].values.astype(float)
    y = df_m[TARGET].values.astype(float)

    if imputar:
        if metodo_imputacao == "knn":
            imp = KNNImputer(n_neighbors=5)
        elif metodo_imputacao == "mean":
            imp = SimpleImputer(strategy="mean")
        else:
            imp = SimpleImputer(strategy="median")
        X = imp.fit_transform(X)

    return X, y, features
