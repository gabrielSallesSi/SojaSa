"""Testes mínimos do SojaPredict GO: rota principal, carga de dados, treino e previsão."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app as sojaapp  # noqa: E402


@pytest.fixture(scope="module")
def client():
    sojaapp.app.config["TESTING"] = True
    with sojaapp.app.test_client() as c:
        yield c


@pytest.fixture(scope="module")
def treinado(client):
    """Carrega o dataset real e treina dois modelos rápidos com CV curta."""
    r = client.get("/api/dataset?modo=csv")
    assert r.status_code == 200 and r.get_json()["ok"]
    r = client.post("/api/treinar", json={
        "modelos": ["Regressão Linear", "Random Forest"],
        "test_size": 0.2, "seed": 42, "cv_folds": 3,
    })
    body = r.get_json()
    assert r.status_code == 200, body
    return body


def test_rota_principal(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "SojaPredict GO" in html
    assert 'id="painel-overlay"' in html


def test_dataset_real(client):
    body = client.get("/api/dataset?modo=csv").get_json()
    assert body["ok"]
    assert body["registros"] == 660
    assert body["n_municipios"] == 55
    assert body["n_anos"] == 12
    assert len(body["features_disponiveis"]) == 14


def test_treino(treinado):
    assert treinado["ok"]
    assert set(treinado["modelos_treinados"]) == {"Regressão Linear Múltipla", "Random Forest"}
    assert -1 <= treinado["melhor_r2"] <= 1


def test_previsao(client, treinado):
    r = client.post("/api/prever", json={
        "temp_media": 23.5, "temp_max": 29, "temp_min": 17.5,
        "precipitacao": 1400, "umidade": 65,
    })
    body = r.get_json()
    assert r.status_code == 200 and body["ok"]
    assert set(body["previsoes"]) == {"Regressão Linear Múltipla", "Random Forest"}
    for v in body["previsoes"].values():
        assert 1000 < v["kg_ha"] < 7000
    assert body["media_kg_ha"] > 0


def test_previsao_entrada_invalida(client, treinado):
    r = client.post("/api/prever", json={"temp_media": "quente"})
    assert r.status_code == 400
    assert r.get_json()["ok"] is False


def test_treino_parametro_invalido(client):
    r = client.post("/api/treinar", json={"test_size": 0.99})
    assert r.status_code == 400


def test_api_inexistente_responde_json(client):
    r = client.get("/api/nao-existe")
    assert r.status_code == 404
    assert r.get_json()["ok"] is False


def test_upload_nome_malicioso(client, tmp_path):
    csv = "produtividade_kg_ha,precipitacao_total_mm\n3000,1400\n3200,1500\n"
    import io
    r = client.post("/api/upload", data={
        "file": (io.BytesIO(csv.encode()), "../../evil.csv"),
    }, content_type="multipart/form-data")
    body = r.get_json()
    assert r.status_code == 200, body
    assert body["arquivo"] == "evil.csv"
    assert not (Path(sojaapp.BASE).parent / "evil.csv").exists()
    (Path(sojaapp.UPL) / "evil.csv").unlink(missing_ok=True)
    # restaura o dataset real para os demais testes
    client.get("/api/dataset?modo=csv")
