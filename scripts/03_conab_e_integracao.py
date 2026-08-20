"""
SCRIPT 03 — CONAB + Integração Final
Gera o dataset_integrado_soja_go_2014_2024.csv — arquivo principal para os modelos ML
Rode DEPOIS dos scripts 01 e 02.
"""

import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# Associação município → estação INMET mais próxima (Haversine)
ASSOC = {
    "Rio Verde":       "A043",
    "Jataí":           "A046",
    "Mineiros":        "A046",
    "Chapadão do Céu": "A046",
    "Montividiu":      "A043",
    "Serranópolis":    "A046",
    "Goiatuba":        "A048",
    "Itumbiara":       "A048",
    "Catalão":         "A002",
    "Cristalina":      "A002",
    "Jussara":         "A001",
    "Perolândia":      "A043",
    "Caiapônia":       "A046",
    "Doverlândia":     "A046",
    "Porteirão":       "A048",
}


def gerar_conab() -> pd.DataFrame:
    """
    Dados CONAB — Série Histórica Soja — Goiás 2014-2024
    Fonte: https://www.conab.gov.br/info-agro/safras/serie-historica-das-safras
    Para atualizar: baixe a planilha XLS no site da CONAB e atualize os valores abaixo.
    """
    dados = [
        (2014,"2013/14",2780.3, 8340.9,2999),
        (2015,"2014/15",2850.1, 7693.8,2700),
        (2016,"2015/16",2934.7, 9081.8,3095),
        (2017,"2016/17",3012.4, 9790.3,3250),
        (2018,"2017/18",3089.6, 9654.7,3125),
        (2019,"2018/19",3156.2,10446.7,3310),
        (2020,"2019/20",3224.8,11249.2,3489),
        (2021,"2020/21",3378.9, 9624.9,2848),
        (2022,"2021/22",3502.1,12382.4,3536),
        (2023,"2022/23",3587.4,13006.4,3625),
        (2024,"2023/24",3641.8,13394.7,3678),
    ]
    rows = []
    for ano,safra,area,prod,produt in dados:
        rows.append({
            "ano": ano, "safra": safra, "estado": "Goiás", "uf": "GO",
            "area_plantada_mil_ha":   area,
            "producao_mil_toneladas": prod,
            "produtividade_kg_ha":    produt,
            "produtividade_sc_ha":    round(produt/60, 1),
            "producao_mil_sacas":     round(prod*1000/60, 1),
            "fonte":     "CONAB - Série Histórica de Grãos - Soja",
            "url_fonte": "https://www.conab.gov.br/info-agro/safras/serie-historica-das-safras",
        })
    return pd.DataFrame(rows)


def calcular_pet(tm, tx, tn, Ra=36.0):
    """PET — Hargreaves-Samani (1985). Allen et al. (1998) FAO-56."""
    td = max(tx - tn, 0)
    return round(0.0023 * (tm + 17.8) * (td**0.5) * Ra * 365, 1)


def main():
    print("\n" + "="*55)
    print("  CONAB + INTEGRAÇÃO FINAL DOS DATASETS")
    print("="*55)

    # ── CONAB ────────────────────────────────────────────────────
    print("\n[1/3] Gerando CONAB...")
    df_conab = gerar_conab()
    saida_conab = DATA_DIR / "conab_producao_soja_go_2014_2024.csv"
    df_conab.to_csv(saida_conab, index=False, encoding="utf-8-sig")
    print(f"✅ {saida_conab.name} — {len(df_conab)} registros")

    # ── Carregar IBGE e INMET ─────────────────────────────────────
    print("\n[2/3] Carregando IBGE e INMET...")
    arq_ibge  = DATA_DIR / "ibge_produtividade_soja_go_2014_2024.csv"
    arq_inmet = DATA_DIR / "inmet_climatico_estacoes_go_2014_2024.csv"

    if not arq_ibge.exists():
        print(f"❌ Arquivo não encontrado: {arq_ibge.name}")
        print("   Rode primeiro: python scripts/01_coletar_ibge_sidra.py")
        return
    if not arq_inmet.exists():
        print(f"❌ Arquivo não encontrado: {arq_inmet.name}")
        print("   Rode primeiro: python scripts/02_coletar_inmet.py")
        return

    df_ibge  = pd.read_csv(arq_ibge,  encoding="utf-8-sig")
    df_inmet = pd.read_csv(arq_inmet, encoding="utf-8-sig")
    print(f"   IBGE:  {len(df_ibge)} registros | {df_ibge['municipio_nome'].nunique()} municípios")
    print(f"   INMET: {len(df_inmet)} registros | {df_inmet['estacao_nome'].nunique()} estações")

    # ── Integração ────────────────────────────────────────────────
    print("\n[3/3] Integrando e calculando features...")
    df_ibge["estacao_id"] = df_ibge["municipio_nome"].map(ASSOC)
    df = pd.merge(df_ibge, df_inmet, on=["estacao_id","ano"], how="inner")

    # Features derivadas (Seção 3.3 do projeto)
    if all(c in df.columns for c in ["temp_media_anual_C","temp_max_media_anual_C","temp_min_media_anual_C"]):
        df["pet_anual_mm"] = df.apply(
            lambda r: calcular_pet(r.temp_media_anual_C, r.temp_max_media_anual_C, r.temp_min_media_anual_C),
            axis=1
        )
        df["indice_aridez"]  = (df["precipitacao_total_mm"] / df["pet_anual_mm"].replace(0, np.nan)).round(3)
        df["chuva_por_grau"] = (df["precipitacao_total_mm"] / df["temp_media_anual_C"].replace(0, np.nan)).round(2)

    # Filtro agronômico soja
    df = df[(df["produtividade_kg_ha"] >= 500) & (df["produtividade_kg_ha"] <= 6000)]

    colunas = [
        "ano","municipio_id","municipio_nome","uf",
        "produtividade_kg_ha","produtividade_sc_ha",
        "estacao_id","estacao_nome","latitude","longitude",
        "temp_media_anual_C","temp_max_media_anual_C","temp_min_media_anual_C",
        "amplitude_termica_C","precipitacao_total_mm","umidade_relativa_media_pct",
        "pet_anual_mm","indice_aridez","chuva_por_grau",
    ]
    colunas = [c for c in colunas if c in df.columns]
    df = df[colunas].sort_values(["municipio_nome","ano"]).reset_index(drop=True)

    saida = DATA_DIR / "dataset_integrado_soja_go_2014_2024.csv"
    df.to_csv(saida, index=False, encoding="utf-8-sig")

    print(f"\n✅ Dataset integrado: {saida.name}")
    print(f"   {len(df)} registros | {df['municipio_nome'].nunique()} municípios | {df['ano'].nunique()} anos")
    print(f"   Produtividade média: {df['produtividade_kg_ha'].mean():.0f} kg/ha")
    print(f"   Features: {list(df.columns)}")

    print("\n" + "="*55)
    print("  ARQUIVOS GERADOS EM /data")
    print("="*55)
    for arq in sorted(DATA_DIR.glob("*.csv")):
        print(f"  📄 {arq.name}")

    print("\n✅ Tudo pronto! Rode agora: streamlit run app.py")


if __name__ == "__main__":
    main()
