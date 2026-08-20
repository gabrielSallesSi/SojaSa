"""
SCRIPT 01 — Coleta IBGE/SIDRA
Produtividade de soja (kg/ha) — Municípios de Goiás — 2014 a 2024
Tabela 1612 — PAM | Variável 112 — Rendimento médio (kg/ha)
"""

import requests
import pandas as pd
import time
from pathlib import Path

IBGE_BASE  = "https://servicodados.ibge.gov.br/api/v3/agregados"
ANOS       = list(range(2014, 2025))
COD_ESTADO = "52"
TABELA     = "1612"
DATA_DIR   = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Mozilla/5.0 (academic research)"})


def buscar_url_bruta(url: str) -> list:
    try:
        req  = requests.Request("GET", url)
        prep = req.prepare()
        prep.url = url
        r = SESSION.send(prep, timeout=60)
        if r.status_code == 200:
            return r.json()
        print(f"    ⚠️  HTTP {r.status_code}")
        return []
    except Exception as e:
        print(f"    ❌ {e}")
        return []


def buscar_ano(variavel: str, ano: int) -> list:
    url = (
        f"{IBGE_BASE}/{TABELA}/periodos/{ano}/variaveis/{variavel}"
        f"?localidades=N6[N3[{COD_ESTADO}]]"
    )
    return buscar_url_bruta(url)


def to_float(valor) -> float | None:
    """Converte valor da API para float. Retorna None para '...', '-', vazio."""
    if valor is None:
        return None
    s = str(valor).strip()
    if s in ("...", "-", "", "X", "x"):
        return None
    # Remove separadores de milhar brasileiros
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def extrair_series(dados_json: list, coluna: str) -> list:
    """Extrai todas as séries de todos os resultados."""
    rows = []
    for var in dados_json:
        for resultado in var.get("resultados", []):
            for serie in resultado.get("series", []):
                mid   = serie["localidade"]["id"]
                mnome = serie["localidade"]["nome"]
                for ano_str, valor in serie["serie"].items():
                    val = to_float(valor)
                    rows.append({
                        "municipio_id":   mid,
                        "municipio_nome": mnome,
                        "ano":            int(ano_str),
                        coluna:           val,
                    })
    return rows


def coletar_todos_anos(variavel: str, coluna: str) -> pd.DataFrame:
    todos = []
    for ano in ANOS:
        print(f"    {ano}...", end=" ", flush=True)
        dados = buscar_ano(variavel, ano)
        rows  = extrair_series(dados, coluna)
        if rows:
            n_validos = sum(1 for r in rows if r[coluna] is not None and r[coluna] > 0)
            todos.extend(rows)
            print(f"{len(rows)} municípios ({n_validos} com valor)")
        else:
            print("sem dados")
        time.sleep(0.6)
    return pd.DataFrame(todos) if todos else pd.DataFrame()


def main():
    print("\n" + "="*57)
    print("  IBGE/SIDRA — Produtividade Soja — Goiás 2014-2024")
    print("="*57)

    # ── 1. Rendimento médio kg/ha ──────────────────────────────
    print("\n[1/3] Rendimento médio (kg/ha) — variável 112")
    df_rend = coletar_todos_anos("112", "produtividade_kg_ha")
    if df_rend.empty:
        print("❌ Nenhum dado."); return

    # Converter para numérico (garante tipo correto)
    df_rend["produtividade_kg_ha"] = pd.to_numeric(df_rend["produtividade_kg_ha"], errors="coerce")
    df_rend = df_rend[df_rend["produtividade_kg_ha"].notna() & (df_rend["produtividade_kg_ha"] > 0)]
    print(f"  → {len(df_rend)} registros com produtividade > 0")

    if len(df_rend) == 0:
        print("\n⚠️  A variável 112 retornou apenas '...' — usando variável 116 (rendimento médio alternativo)")
        df_rend = coletar_todos_anos("116", "produtividade_kg_ha")
        df_rend["produtividade_kg_ha"] = pd.to_numeric(df_rend["produtividade_kg_ha"], errors="coerce")
        df_rend = df_rend[df_rend["produtividade_kg_ha"].notna() & (df_rend["produtividade_kg_ha"] > 0)]
        print(f"  → {len(df_rend)} registros (var 116)")

    print(f"  → Total válido: {len(df_rend)} registros\n")

    # ── 2. Área plantada ha ────────────────────────────────────
    print("[2/3] Área plantada (ha) — variável 109")
    df_area = coletar_todos_anos("109", "area_plantada_ha")
    if not df_area.empty:
        df_area["area_plantada_ha"] = pd.to_numeric(df_area["area_plantada_ha"], errors="coerce")
        df_area = df_area[df_area["area_plantada_ha"].notna() & (df_area["area_plantada_ha"] > 0)]
    print(f"  → {len(df_area)} registros\n")

    # ── 3. Produção toneladas ──────────────────────────────────
    print("[3/3] Produção (toneladas) — variável 214")
    df_prod = coletar_todos_anos("214", "producao_toneladas")
    if not df_prod.empty:
        df_prod["producao_toneladas"] = pd.to_numeric(df_prod["producao_toneladas"], errors="coerce")
        df_prod = df_prod[df_prod["producao_toneladas"].notna() & (df_prod["producao_toneladas"] > 0)]
    print(f"  → {len(df_prod)} registros\n")

    # ── Diagnóstico se ainda vazio ─────────────────────────────
    if len(df_rend) == 0:
        print("❌ Variável 112 e 116 sem dados. Tente a URL abaixo no navegador para diagnosticar:")
        print("   https://servicodados.ibge.gov.br/api/v3/agregados/1612/periodos/2020/variaveis/112?localidades=N6[N3[52]]")
        print("   Se mostrar valores '...', a tabela 1612 não tem rendimento por município.")
        print("   Neste caso rode: python scripts/01_coletar_ibge_sidra_v2.py")
        return

    # ── Merge ──────────────────────────────────────────────────
    df = df_rend.copy()
    if not df_area.empty:
        df = df.merge(df_area[["municipio_id","ano","area_plantada_ha"]],
                      on=["municipio_id","ano"], how="left")
    if not df_prod.empty:
        df = df.merge(df_prod[["municipio_id","ano","producao_toneladas"]],
                      on=["municipio_id","ano"], how="left")

    df["produtividade_kg_ha"] = pd.to_numeric(df["produtividade_kg_ha"], errors="coerce")
    df["produtividade_sc_ha"] = (df["produtividade_kg_ha"] / 60).round(1)
    df["estado"]    = "Goiás"
    df["uf"]        = "GO"
    df["fonte"]     = "IBGE/SIDRA - PAM - Tabela 1612"
    df["url_fonte"] = "https://sidra.ibge.gov.br/tabela/1612"

    saida = DATA_DIR / "ibge_produtividade_soja_go_2014_2024.csv"
    df.sort_values(["municipio_nome","ano"]).to_csv(saida, index=False, encoding="utf-8-sig")

    print("=" * 57)
    print(f"✅ Salvo: {saida.name}")
    print(f"   Registros:           {len(df)}")
    print(f"   Municípios:          {df['municipio_nome'].nunique()}")
    print(f"   Anos:                {sorted(df['ano'].unique())}")
    print(f"   Produtividade média: {df['produtividade_kg_ha'].mean():.0f} kg/ha")
    print(f"\n   Próximo: python scripts/02_coletar_inmet.py")


if __name__ == "__main__":
    main()
