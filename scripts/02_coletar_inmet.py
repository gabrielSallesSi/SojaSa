"""
SCRIPT 02 — Coleta INMET
Dados climáticos diários — Estações Automáticas de Goiás — 2014 a 2024
Temperatura (°C), Precipitação (mm), Umidade relativa (%)
⚠️  Demora ~10 minutos (88 requisições com pausa entre elas)
"""

import requests
import pandas as pd
import numpy as np
import time
from pathlib import Path

INMET_BASE = "https://apitempo.inmet.gov.br"
ANOS       = list(range(2014, 2025))
DATA_DIR   = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

ESTACOES_GO = {
    "A001": {"nome": "Goiânia",   "lat": -16.64, "lon": -49.22},
    "A041": {"nome": "Anápolis",  "lat": -16.33, "lon": -48.95},
    "A043": {"nome": "Rio Verde", "lat": -17.80, "lon": -50.93},
    "A046": {"nome": "Jataí",     "lat": -17.88, "lon": -51.72},
    "A002": {"nome": "Catalão",   "lat": -18.17, "lon": -47.94},
    "A044": {"nome": "Formosa",   "lat": -15.54, "lon": -47.33},
    "A045": {"nome": "Posse",     "lat": -14.09, "lon": -46.37},
    "A048": {"nome": "Itumbiara", "lat": -18.42, "lon": -49.22},
}


def buscar_diario(estacao_id: str, ano: int) -> pd.DataFrame:
    url = f"{INMET_BASE}/estacao/diaria/{estacao_id}/{ano}-01-01/{ano}-12-31"
    try:
        r = requests.get(url, timeout=30)
        if r.status_code == 200 and r.json():
            df = pd.DataFrame(r.json())
            df["estacao_id"]   = estacao_id
            df["estacao_nome"] = ESTACOES_GO[estacao_id]["nome"]
            return df
    except Exception as e:
        print(f"      Erro: {e}")
    return pd.DataFrame()


def achar_coluna(df, candidatos):
    for c in candidatos:
        if c in df.columns:
            return c
    return None


def agregar_anual(df: pd.DataFrame, estacao_id: str, ano: int) -> dict | None:
    if df.empty:
        return None

    col_data = next((c for c in df.columns if "DATA" in c.upper() or "DT_" in c.upper()), None)
    if not col_data:
        return None

    df["_dt"] = pd.to_datetime(df[col_data], errors="coerce")

    col_tx = achar_coluna(df, ["TEM_MAX","TEMP_MAX"])
    col_tn = achar_coluna(df, ["TEM_MIN","TEMP_MIN"])
    col_tm = achar_coluna(df, ["TEM_INS","TEMP_INS","TEM_MED"])
    col_p  = achar_coluna(df, ["CHUVA","PREC_TOTAL"])
    col_u  = achar_coluna(df, ["UMD_INS","UMD_MED","UR_INS"])

    def media(col):
        if not col: return np.nan
        s = pd.to_numeric(df[col], errors="coerce")
        s = s[(s > -50) & (s < 60)] if "TEM" in (col or "") else s[s >= 0]
        return round(s.mean(), 2)

    def soma(col):
        if not col: return np.nan
        s = pd.to_numeric(df[col], errors="coerce")
        return round(s[s >= 0].sum(), 1)

    tx = media(col_tx); tn = media(col_tn)
    return {
        "estacao_id":                  estacao_id,
        "estacao_nome":                ESTACOES_GO[estacao_id]["nome"],
        "latitude":                    ESTACOES_GO[estacao_id]["lat"],
        "longitude":                   ESTACOES_GO[estacao_id]["lon"],
        "ano":                         ano,
        "temp_media_anual_C":          media(col_tm),
        "temp_max_media_anual_C":      tx,
        "temp_min_media_anual_C":      tn,
        "amplitude_termica_C":         round(tx - tn, 1) if not (np.isnan(tx) or np.isnan(tn)) else np.nan,
        "precipitacao_total_mm":       soma(col_p),
        "umidade_relativa_media_pct":  media(col_u),
        "fonte":     "INMET - BDMEP / API Estações Automáticas",
        "url_fonte": "https://apitempo.inmet.gov.br",
    }


def main():
    print("\n" + "="*55)
    print("  INMET — Dados Climáticos — Goiás 2014-2024")
    print("  ⚠️  Aguarde ~10 minutos (88 requisições à API)")
    print("="*55)

    registros = []
    total = len(ESTACOES_GO) * len(ANOS)
    i = 0

    for est_id, info in ESTACOES_GO.items():
        print(f"\n📍 {est_id} — {info['nome']}")
        for ano in ANOS:
            i += 1
            print(f"  [{i:02d}/{total}] {ano}...", end=" ", flush=True)
            df_dia = buscar_diario(est_id, ano)
            if not df_dia.empty:
                reg = agregar_anual(df_dia, est_id, ano)
                if reg:
                    registros.append(reg)
                    print(f"T={reg['temp_media_anual_C']}°C  P={reg['precipitacao_total_mm']}mm  UR={reg['umidade_relativa_media_pct']}%")
                else:
                    print("falha na agregação")
            else:
                print("sem dados")
            time.sleep(0.5)

    if registros:
        df = pd.DataFrame(registros).sort_values(["estacao_nome","ano"]).reset_index(drop=True)
        saida = DATA_DIR / "inmet_climatico_estacoes_go_2014_2024.csv"
        df.to_csv(saida, index=False, encoding="utf-8-sig")
        print(f"\n✅ Salvo: {saida}")
        print(f"   {len(df)} registros | {df['estacao_nome'].nunique()} estações")
    else:
        print("\n❌ Nenhum dado coletado. Verifique sua conexão com a internet.")


if __name__ == "__main__":
    main()
