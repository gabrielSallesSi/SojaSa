# SojaPredict GO

**Sistema computacional de apoio à decisão para previsão da produtividade da soja em Goiás**

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-f4d96c.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24250636.svg)](https://doi.org/10.5281/zenodo.24250636)

> **English summary.** SojaPredict GO is a Flask web platform, developed for a master's dissertation in Agricultural Engineering at the State University of Goiás (UEG, Brazil), that compares four machine learning models (multiple linear regression, Random Forest, XGBoost and an MLP neural network) for predicting soybean yield in 55 municipalities of Goiás. The integrated dataset has 660 municipality-season observations from 12 seasons (2014 to 2025) and 14 climate and water-balance predictors built from public INMET, IBGE and CONAB data. In the dissertation results, Random Forest achieved the best test R² (0.562). The app includes a live yield simulator and an analytics panel with training, charts, statistical tests and CSV export. Code under the MIT license; see [How to cite](#como-citar).

---

## O que o sistema faz

- **Carrega** o dataset integrado (ou um CSV/XLSX enviado pelo usuário, até 16 MB).
- **Treina e compara** quatro modelos de regressão no mesmo conjunto de teste e com validação cruzada.
- **Prevê** a produtividade (kg/ha e sacas/ha) a partir de cinco valores climáticos; as demais variáveis (amplitude térmica, evapotranspiração, índice de aridez e balanço hídrico) são calculadas automaticamente.
- **Analisa** os dados com estatística descritiva, correlações de Pearson e Spearman, VIF, Shapiro-Wilk, Kolmogorov-Smirnov, Levene, Bartlett, ANOVA, Kruskal-Wallis, Tukey HSD, Diebold-Mariano, Breusch-Pagan, Durbin-Watson e importância por permutação.
- **Gera gráficos** (distribuição, dispersão, boxplot por região, correlação, métricas, validação cruzada por dobra, real e previsto, importância e resíduos).
- **Exporta** dataset, métricas e previsões em CSV.

A página inicial traz um simulador que consulta os modelos treinados no servidor a cada ajuste e um painel analítico completo, com layout adaptado a celular, tablet e desktop.

## Modelos comparados

| Tratamento | Modelo | Configuração principal |
|---|---|---|
| T1 | Regressão linear múltipla (mínimos quadrados ordinários) | variáveis padronizadas |
| T2 | Random Forest | 300 árvores, `max_features="sqrt"`, `min_samples_leaf=2` |
| T3 | XGBoost | 300 estimadores, `learning_rate=0.05`, `max_depth=4`, subamostragem de 80% |
| T4 | Rede neural MLP | camadas ocultas (128, 64, 32), alvo padronizado |

Todos os modelos usam pipelines do scikit-learn (imputação pela mediana e padronização ajustadas só no treino), divisão 80/20 com semente 42 e validação cruzada com 10 dobras. A otimização de hiperparâmetros (GridSearch/RandomizedSearch) está disponível pela API (`"tuning": true`).

## Dados

| Item | Valor |
|---|---|
| Municípios | 55, em 5 regiões (Sudoeste, Leste, Sul, Centro e Norte) |
| Safras | 12, de 2013/14 a 2024/25 (anos 2014 a 2025) |
| Observações | 660 (município x ano) |
| Variáveis preditoras | 14 |
| Estações INMET | 8 (A001, A002, A041, A043, A044, A045, A046, A048) |
| Produtividade média | 3.285,9 kg/ha (desvio padrão 462,4; mínimo 2.151; máximo 4.840) |

**Variáveis preditoras:** temperatura média, máxima e mínima, amplitude térmica, precipitação total, umidade relativa, evapotranspiração potencial (PET, Hargreaves-Samani), evapotranspiração real (ETR), armazenamento de água no solo, déficit hídrico, excedente hídrico, razão ETR/PET, índice de aridez e chuva por grau. O balanço hídrico segue Thornthwaite-Mather com CAD de 100 mm.

**Fontes**, conforme registradas no próprio dataset (`data/dataset_integrado_soja_go_2014_2024.csv`):

- **Produtividade:** levantamentos anuais da CONAB, IBGE/PAM (SIDRA, tabela 1612, variável 112) e fator regional da SEAPA/GO.
- **Clima:** normais climatológicas INMET 1991-2020 com anomalias anuais (INMET, CONAB e FAEG). Cada município é associado à estação INMET mais próxima (distância de Haversine).

Os scripts de coleta e integração estão em `scripts/01_coletar_ibge_sidra.py`, `scripts/02_coletar_inmet.py` e `scripts/03_conab_e_integracao.py`.

> **Aviso.** Todos os dados vêm de fontes públicas e oficiais (INMET, IBGE, CONAB e SEAPA/GO). Não há dados pessoais no repositório. Os valores municipais são derivados e integrados para fins de pesquisa; confira as fontes originais antes de usá-los em decisões operacionais.

## Resultados

Valores registrados em [`results/`](results) e usados na dissertação.

**Conjunto de teste** ([`results/treino_teste.csv`](results/treino_teste.csv)):

| Modelo | R² treino | R² teste | RMSE (kg/ha) | MAE (kg/ha) | MAPE (%) |
|---|---|---|---|---|---|
| Regressão linear | 0,5198 | 0,4597 | 318,44 | 249,60 | 7,63 |
| **Random Forest** | 0,8808 | **0,5619** | **286,75** | **225,31** | **6,88** |
| XGBoost | 0,9325 | 0,5399 | 293,86 | 227,10 | 6,92 |
| MLP | 0,5133 | 0,4508 | 321,06 | 259,26 | 7,85 |

**Validação cruzada com 10 dobras** ([`results/cv_summary.csv`](results/cv_summary.csv)):

| Modelo | R² médio | Desvio | RMSE médio (kg/ha) |
|---|---|---|---|
| Regressão linear | 0,4667 | 0,0954 | 331,52 |
| **Random Forest** | **0,5508** | 0,0724 | **304,51** |
| XGBoost | 0,5299 | 0,0939 | 310,45 |
| MLP | 0,4320 | 0,1467 | 342,45 |

**Comparação estatística** ([`results/resultados_consolidados.json`](results/resultados_consolidados.json), [`results/diebold_mariano.json`](results/diebold_mariano.json)):

- ANOVA sobre o R² das 10 dobras: F = 2,4446, p = 0,0798 (sem diferença significativa a 5%). Kruskal-Wallis: H = 5,962, p = 0,1135.
- Diebold-Mariano sobre as previsões fora da dobra: diferença significativa entre Random Forest e regressão linear (p < 0,001) e entre Random Forest e MLP (p = 0,0235); entre Random Forest e XGBoost, não significativa (p = 0,1172).

O Random Forest teve o melhor desempenho no teste e na validação cruzada. O painel retreina os modelos ao vivo e pode exibir valores um pouco diferentes conforme a versão das bibliotecas.

## Estrutura

```
SojaSa/
├── app.py                     Servidor Flask: página e API
├── models/ml_models.py        Os quatro modelos, validação cruzada e importância
├── utils/
│   ├── preprocessor.py        Carga do dataset e variáveis do modelo
│   └── statistical_analysis.py Testes estatísticos
├── data/                      Dataset integrado (660 linhas) e validação agrupada
├── results/                   Resultados registrados na dissertação
├── scripts/                   Coleta (IBGE, INMET, CONAB), figuras e geração da dissertação
├── templates/index.html       Página inicial, simulador e painel analítico
├── static/                    CSS, JavaScript e imagens (com créditos em static/img/credits.json)
├── tests/test_app.py          Testes com pytest
├── uploads/                   Arquivos enviados no painel (não versionados)
├── requirements.txt
├── Procfile / render.yaml     Implantação
├── CITATION.cff / .zenodo.json Metadados de citação
└── LICENSE
```

## Como rodar localmente

Requer Python 3.11 ou mais recente.

```bash
git clone https://github.com/gabrielSallesSi/SojaSa.git
cd SojaSa
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Acesse <http://localhost:5000>. Na primeira visita o servidor carrega o dataset e treina os quatro modelos, o que leva alguns segundos. A porta pode ser trocada com a variável `PORT`; `FLASK_DEBUG=1` ativa o modo de depuração.

### Testes

```bash
pip install pytest
python -m pytest -q
```

Os testes cobrem a rota principal, a carga do dataset real, o treino, a previsão e o tratamento de entradas inválidas.

## API

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Página inicial, simulador e painel (`/#painel` abre o painel direto) |
| `GET` | `/api/dataset?modo=csv\|demo` | Carrega o dataset real ou dados sintéticos |
| `POST` | `/api/upload` | Envia CSV/XLSX (campo `file`, até 16 MB) |
| `POST` | `/api/treinar` | Treina os modelos |
| `POST` | `/api/prever` | Previsão a partir do clima |
| `GET` | `/api/estatisticas` | Análise estatística completa |
| `GET` | `/api/vif` | Fator de inflação da variância |
| `GET` | `/api/grafico/<tipo>?dark=1` | Gráfico em PNG (base64) |
| `GET` | `/api/exportar?tipo=dataset\|metricas\|previsoes` | Exporta CSV |
| `GET` | `/api/modelos/status` | Estado do servidor |

Tipos de gráfico: `distribuicao`, `dispersao`, `boxplot`, `correlacao`, `metricas`, `cv_boxplot`, `real_previsto`, `importancia`, `residuos` (aceita `&modelo=`), `evolucao`.

Erros das rotas `/api` voltam sempre em JSON: `{"ok": false, "erro": "..."}`.

**Treinar:**

```bash
curl -X POST http://localhost:5000/api/treinar \
  -H "Content-Type: application/json" \
  -d '{"modelos":["Regressão Linear","Random Forest","XGBoost","MLP"],"test_size":0.2,"seed":42,"cv_folds":10}'
```

Parâmetros: `modelos` (lista com `"Regressão Linear"`, `"Random Forest"`, `"XGBoost"`, `"MLP"`), `test_size` (0,05 a 0,5), `seed`, `cv_folds` (2 a 20) e `tuning` (booleano).

**Prever** (depois de treinar):

```bash
curl -X POST http://localhost:5000/api/prever \
  -H "Content-Type: application/json" \
  -d '{"temp_media":23.5,"temp_max":29,"temp_min":17.5,"precipitacao":1400,"umidade":65}'
```

## Implantação no Render

O repositório já traz `render.yaml` (Blueprint) e `Procfile`:

1. No Render, escolha **New > Blueprint** e conecte este repositório.
2. O Render lê o `render.yaml`: instala com `pip install -r requirements.txt`, usa Python 3.11.9 e inicia com `gunicorn app:app --workers 1 --threads 4 --timeout 280`.
3. Cada `git push` na branch principal gera um novo deploy.

O estado (dados carregados e modelos treinados) fica em memória, por isso o servidor usa um único worker. No plano gratuito o serviço hiberna sem uso, e a primeira visita depois disso volta a treinar os modelos.

## Como citar

Os metadados de citação estão em [`CITATION.cff`](CITATION.cff); o GitHub mostra o botão **Cite this repository** a partir dele. Cada release é arquivada no Zenodo. DOI da versão 1.0.0: [10.5281/zenodo.24250637](https://doi.org/10.5281/zenodo.24250637). DOI de todas as versões (aponta sempre para a mais recente): [10.5281/zenodo.24250636](https://doi.org/10.5281/zenodo.24250636).

> SILVEIRA, Gabriel Sá da. **SojaPredict GO: sistema computacional de apoio à decisão para previsão da produtividade da soja em Goiás**. Versão 1.0.0. Universidade Estadual de Goiás, 2026. Software. Disponível em: https://github.com/gabrielSallesSi/SojaSa. DOI: 10.5281/zenodo.24250637.

## Projeto

- **Autor:** Gabriel Sá da Silveira
- **Orientador:** Prof. Dr. Francisco Ramos de Melo
- **Instituição:** Universidade Estadual de Goiás (UEG), Programa de Pós-Graduação em Engenharia Agrícola

## Referências

- Breiman, L. (2001). Random Forests. *Machine Learning*, 45(1).
- Chen, T.; Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. *KDD*.
- Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *JMLR*, 12.
- Battisti, R.; Sentelhas, P. C. (2015). Drought tolerance of Brazilian soybean cultivars. *Experimental Agriculture*.
- Santos, V. B. (2020). Estimação e previsão de produtividade da soja por RNA. Dissertação, UNESP.
- Sako, H. M. (2022). Modelos multivariados para estimativa da alta produtividade de soja. Dissertação, USP/ESALQ.

## Créditos das imagens

As fotos da página vêm do Wikimedia Commons: imagens de satélite de Chapadão do Céu e do Brasil Central (Coordenação-Geral de Observação da Terra/INPE, CC BY-SA 2.0), folhas de soja (H. Zell, CC BY-SA 3.0), vagem e colheita (United Soybean Board, CC BY 2.0). Detalhes e links em [`static/img/credits.json`](static/img/credits.json).

## Licença

Código sob a [licença MIT](LICENSE). As imagens mantêm suas licenças originais.
