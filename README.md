# 🌱 SojaPredict GO — Plataforma Completa

Landing Page + Painel Analítico Python integrados via Flask.

## 👤 Projeto
- **Mestrando:** Gabriel Sá da Silveira
- **Orientador:** Prof. Dr. Francisco Ramos de Melo
- **Instituição:** UEG — Eng. Agrícola · 2025/2026

---

## 📁 Estrutura

```
sojapredict-full/
├── app.py                    ← Servidor Flask (LP + API completa)
├── requirements.txt
├── README.md
├── templates/
│   └── index.html            ← LP + Painel integrados
├── static/
│   ├── css/
│   │   ├── style.css         ← Estilos da LP
│   │   └── dashboard.css     ← Estilos do painel analítico
│   └── js/
│       ├── particles.js      ← Partículas animadas
│       ├── main.js           ← Animações LP + dark mode
│       ├── simulator.js      ← Simulador da LP
│       └── dashboard.js      ← Painel analítico (chama API Flask)
├── models/
│   ├── ml_models.py          ← Ridge, Random Forest, XGBoost, MLP
│   └── __init__.py
├── utils/
│   ├── preprocessor.py       ← Carregamento e feature engineering
│   ├── statistical_analysis.py ← ANOVA, Shapiro-Wilk, correlações
│   └── __init__.py
├── data/                     ← CSVs dos datasets (coloque aqui)
├── uploads/                  ← Uploads do usuário
└── models_saved/             ← Modelos serializados (futuro)
```

---

## 🚀 Como rodar

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. (Opcional) Colocar o dataset na pasta data/
#    dataset_integrado_municipal_soja_go_2014_2025.csv

# 3. Iniciar o servidor
python app.py

# 4. Acessar no navegador
#    http://localhost:5000
```

---

## 🔌 API Flask — Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| `GET`  | `/` | Landing Page |
| `POST` | `/api/upload` | Upload de CSV/XLSX |
| `GET`  | `/api/dataset?modo=csv\|demo` | Carrega dataset |
| `POST` | `/api/treinar` | Treina modelos ML |
| `POST` | `/api/prever` | Previsão por inputs climáticos |
| `GET`  | `/api/estatisticas` | Análise estatística completa |
| `GET`  | `/api/grafico/<tipo>` | Gera gráfico PNG (base64) |
| `GET`  | `/api/exportar?tipo=...` | Exporta CSV |
| `GET`  | `/api/modelos/status` | Status do servidor |

### Tipos de gráfico disponíveis
`distribuicao` · `dispersao` · `boxplot` · `correlacao` · `metricas` · `real_previsto` · `importancia` · `residuos` · `evolucao`

### Exemplo — Treinar modelos via curl
```bash
curl -X POST http://localhost:5000/api/treinar \
  -H "Content-Type: application/json" \
  -d '{"modelos":["Random Forest","XGBoost"],"test_size":0.2,"seed":42}'
```

### Exemplo — Previsão via curl
```bash
curl -X POST http://localhost:5000/api/prever \
  -H "Content-Type: application/json" \
  -d '{"temp_media":23.5,"temp_max":29,"temp_min":17.5,"precipitacao":1400,"umidade":65}'
```

---

## 🎯 Fluxo de uso no painel

1. **Dados** → clique em "Dados Coletados" ou faça upload de CSV/XLSX
2. **Exploração** → gere gráficos de distribuição, dispersão, boxplot, correlação
3. **Modelos ML** → selecione algoritmos, configure test_size e seed, clique Treinar
4. **Previsão** → ajuste os sliders climáticos e calcule a previsão com todos os modelos
5. **Estatística** → execute Shapiro-Wilk, ANOVA, correlações e resíduos
6. **Exportar** → baixe dataset, métricas ou previsões em CSV

---

## 📚 Referências
- Breiman (2001) · Random Forest
- Chen & Guestrin (2016) · XGBoost
- Pedregosa et al. (2011) · scikit-learn
- Battisti & Sentelhas (2015) · Soja/Cerrado
- Santos (2020) · RNA + MATOPIBA
- Sako (2022) · ML multivariado soja
