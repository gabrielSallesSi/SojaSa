# Validação temporal com origem móvel

Material suplementar do artigo sobre o SojaPredict GO submetido à revista Pesquisa Agropecuária Tropical.

Cada safra de 2019/20 a 2024/25 é prevista com modelos treinados apenas nas safras anteriores. São comparados:

- os quatro modelos do sistema com a produtividade original;
- os mesmos modelos treinados sobre os desvios em relação a uma tendência linear estadual, ajustada só nas safras de treino;
- três linhas de base sem clima: média histórica do município, tendência estadual e tendência somada ao efeito do município.

## Como rodar

Na raiz do repositório, com as dependências de `requirements.txt` instaladas:

```
python validacao_temporal/validacao_temporal_sojapredict.py
```

## Arquivos

- `validacao_temporal_sojapredict.py`: script da análise
- `validacao_temporal_resumo.csv`: métricas agregadas das 330 previsões (R², RMSE, MAE, MAPE e viés)
- `validacao_temporal_por_safra.csv`: RMSE, viés e correlação de Pearson por safra
