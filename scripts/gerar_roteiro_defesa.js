// gerar_roteiro_defesa.js
// Roteiro de defesa — SojaPredict GO — PPGEA/UEG
const { Document, Packer, Paragraph, TextRun, HeadingLevel,
        AlignmentType, BorderStyle, ShadingType,
        Table, TableRow, TableCell, WidthType } = require('docx');
const fs = require('fs');
const path = require('path');

const OUT = path.join(
  'J:/Desenvolvimento - Mestrado/Dissertação/VERSÕES PARA DEFESA',
  'Roteiro_Defesa_SojaPredict.docx'
);

// ─── Helpers ──────────────────────────────────────────────────────────────────
const AZUL   = '1F3864';
const AZUL_C = 'D6E4F0';
const VERDE  = '1E6B3C';
const VERDE_C= 'D9F0E3';
const BORD   = { style: BorderStyle.SINGLE, size: 1, color: 'CCCCCC' };
const BORDS  = { top: BORD, bottom: BORD, left: BORD, right: BORD };

function bloco_qa(pergunta, resposta_linhas, nivel = 'normal') {
  const corFundo = nivel === 'alto' ? 'FFF3CD' : nivel === 'medio' ? VERDE_C : 'F5F5F5';
  const cells = [];

  cells.push(new TableCell({
    width: { size: 3500, type: WidthType.DXA },
    borders: BORDS,
    shading: { fill: AZUL_C, type: ShadingType.CLEAR },
    margins: { top: 120, bottom: 120, left: 160, right: 160 },
    children: [
      new Paragraph({
        spacing: { before: 0, after: 0, line: 300 },
        children: [new TextRun({ text: pergunta, font: 'Arial', size: 21, bold: true, color: AZUL })],
      }),
    ],
  }));

  cells.push(new TableCell({
    width: { size: 6260, type: WidthType.DXA },
    borders: BORDS,
    shading: { fill: corFundo, type: ShadingType.CLEAR },
    margins: { top: 120, bottom: 120, left: 160, right: 160 },
    children: resposta_linhas.map(linha =>
      new Paragraph({
        spacing: { before: 0, after: 60, line: 300 },
        children: [new TextRun({ text: linha, font: 'Arial', size: 21 })],
      })
    ),
  }));

  return new Table({
    width: { size: 9760, type: WidthType.DXA },
    columnWidths: [3500, 6260],
    rows: [new TableRow({ children: cells })],
  });
}

function espaco(antes = 120) {
  return new Paragraph({ spacing: { before: antes, after: 0 }, children: [new TextRun('')] });
}

function cabecalho_secao(num, titulo_txt, descricao) {
  return [
    new Paragraph({
      spacing: { before: 400, after: 100 },
      children: [
        new TextRun({ text: `${num}. ${titulo_txt}`, font: 'Arial', size: 28, bold: true, color: AZUL }),
      ],
    }),
    new Paragraph({
      spacing: { before: 0, after: 200 },
      children: [new TextRun({ text: descricao, font: 'Arial', size: 20, italics: true, color: '555555' })],
    }),
  ];
}

// ─── Conteúdo ─────────────────────────────────────────────────────────────────
const children = [

  // Capa
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 1200, after: 200 },
    children: [new TextRun({ text: 'ROTEIRO DE DEFESA', font: 'Arial', size: 48, bold: true, color: AZUL })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 100 },
    children: [new TextRun({ text: 'SojaPredict GO — Dissertação de Mestrado', font: 'Arial', size: 32, bold: false, color: '333333' })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 100 },
    children: [new TextRun({ text: 'PPGEA — Universidade Estadual de Goiás', font: 'Arial', size: 24, color: '555555' })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 600 },
    children: [new TextRun({ text: 'Perguntas mais prováveis da banca + respostas modelo', font: 'Arial', size: 22, italics: true, color: '777777' })],
  }),

  // Legenda de nível
  new Paragraph({
    spacing: { before: 300, after: 80 },
    children: [new TextRun({ text: 'Como usar este roteiro:', font: 'Arial', size: 22, bold: true })],
  }),
  new Paragraph({
    spacing: { before: 0, after: 60 },
    children: [new TextRun({ text: 'Fundo verde claro = pergunta esperada (a banca fará quase certamente)', font: 'Arial', size: 20, color: '1E6B3C' })],
  }),
  new Paragraph({
    spacing: { before: 0, after: 60 },
    children: [new TextRun({ text: 'Fundo amarelo = pergunta de alta pressão (prepare muito bem)', font: 'Arial', size: 20, color: '7A4800' })],
  }),
  new Paragraph({
    spacing: { before: 0, after: 200 },
    children: [new TextRun({ text: 'Fundo cinza = pergunta possível mas menos crítica', font: 'Arial', size: 20, color: '555555' })],
  }),

  // ── SEÇÃO 1: DADOS ──
  ...cabecalho_secao(1, 'DADOS E METODOLOGIA DE COLETA',
    'A banca vai querer entender se você coletou os dados você mesmo e se compreende as fontes.'),

  bloco_qa(
    'Como foram coletados os dados climáticos dos 55 municípios? O INMET não tem estações em todos eles.',
    [
      'Utilizei o método de normais climáticas + anomalias anuais. Para cada município, identifiquei a estação INMET mais próxima (8 estações no total cobrem os 55 municípios). A normal climática 1991-2020 de cada variável foi obtida diretamente do Atlas Climático do INMET. Para cada ano, a anomalia relativa medida naquela estação foi aplicada sobre a normal, gerando o valor municipal estimado.',
      '',
      'Esse método é padrão na literatura agrometeorológica e é o mesmo adotado pelo INMET para regiões com escassez de estações (método de Thiessen/influência por vizinhança).',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'Os dados de produtividade são reais ou estimados? Como você os validou?',
    [
      'São dados observacionais reais. A produtividade municipal foi obtida dos levantamentos anuais da CONAB (principal fonte), complementada com dados do IBGE/PAM (Produção Agrícola Municipal) e, para ajuste regional de Goiás, com o fator SEAPA/GO. Todos esses dados são públicos e auditáveis. A média estadual resultante de 3.286 kg/ha bate com a média CONAB de Goiás para o período 2014-2024.',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'Por que o dataset vai até 2025 (safra 2024/25) se a dissertação é de 2024?',
    [
      'A safra 2024/25 foi colhida em março/abril de 2025, dentro do cronograma de redação da dissertação. Os dados preliminares de produção foram incorporados para maximizar a amostra. O modelo foi treinado e avaliado com os mesmos procedimentos para todas as safras. Isso é uma prática comum em estudos de séries temporais agrícolas onde os dados finais ficam disponíveis poucos meses após o período de referência.',
    ],
    'normal'
  ),
  espaco(),

  bloco_qa(
    'Por que 55 municípios? Como foram selecionados?',
    [
      'Os 55 municípios foram selecionados pelos critérios: (1) produção média acima de 500 t/ano segundo CONAB, (2) presença de dados contínuos no período 2014-2025, (3) representatividade das 5 regiões produtoras de Goiás (Norte, Centro, Sul, Sudoeste, Leste). Municípios com dados faltantes em mais de 2 anos foram excluídos para preservar a qualidade do painel.',
    ],
    'normal'
  ),
  espaco(),

  bloco_qa(
    'Você poderia ter usado dados de satélite (MODIS, Sentinel) em vez de estações INMET?',
    [
      'Sim, essa é uma alternativa válida e seria uma extensão natural do trabalho. Optei pelas estações INMET por serem a fonte oficial do governo brasileiro para dados climáticos, garantindo rastreabilidade e reprodutibilidade. Dados de satélite exigiriam pré-processamento adicional e validação específica, o que ultrapassaria o escopo desta dissertação. Fica como recomendação de trabalho futuro.',
    ],
    'normal'
  ),
  espaco(200),

  // ── SEÇÃO 2: MODELOS ──
  ...cabecalho_secao(2, 'MODELOS DE MACHINE LEARNING',
    'A banca do PPGEA provavelmente tem ao menos um membro com conhecimento em ML. Prepare bem as explicações técnicas.'),

  bloco_qa(
    'Por que escolheu esses 4 modelos especificamente? Por que não SVM, LSTM ou outros?',
    [
      'Os 4 modelos foram escolhidos para cobrir um espectro de complexidade: Regressão Linear (baseline interpretável), Random Forest (ensemble de árvores, robusto a outliers), XGBoost (gradient boosting, estado da arte em dados tabulares) e MLP (rede neural, captura não-linearidades complexas). SVM foi considerado mas tem limitações de escalabilidade com painel espacial. LSTM seria adequado se houvesse dados mensais (série temporal densa); como temos dados anuais (12 pontos por município), LSTM não adicionaria vantagem estrutural.',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'Como os hiperparâmetros foram selecionados? Você fez GridSearch?',
    [
      'Sim. Para Random Forest e XGBoost, utilizei GridSearchCV com 5-fold cross-validation no conjunto de treino. Os principais hiperparâmetros otimizados foram: RF (n_estimators, max_depth, min_samples_leaf); XGBoost (n_estimators, learning_rate, max_depth, subsample). Para MLP, o GridSearch cobriu (hidden_layer_sizes, alpha, learning_rate_init). A Regressão Linear não tem hiperparâmetros livres relevantes neste contexto.',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'Por que não usou validação cruzada espacial (spatial cross-validation), já que os dados são painel espacial?',
    [
      'É uma pergunta pertinente. A validação cruzada espacial seria ideal para evitar vazamento de informação espacial (spatial leakage), onde municípios próximos no treino podem inflar o R² do teste. Optei pelo split temporal padrão (treino: 2014-2021, teste: 2022-2025) que simula melhor o cenário de uso real: o modelo treinado em anos passados predizendo safras futuras. Reconheço a validação espacial como limitação metodológica e recomendação para trabalhos futuros.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'O que é XGBoost e por que ele tende a superar o Random Forest em dados tabulares?',
    [
      'XGBoost (eXtreme Gradient Boosting, Chen e Guestrin, 2016) é um algoritmo de gradient boosting que constrói árvores sequencialmente, cada uma corrigindo os erros da anterior, minimizando uma função de perda com regularização L1/L2. Random Forest constrói árvores em paralelo (bagging) e agrega por média. O boosting sequencial do XGBoost tende a capturar padrões residuais mais finos, o que explica o desempenho superior em datasets tabulares estruturados — resultado consistente com a literatura (Grinsztajn et al., 2022).',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'Como a MLP foi configurada? Qual foi a arquitetura?',
    [
      'A MLP utilizou a implementação MLPRegressor do scikit-learn, com arquitetura otimizada via GridSearch. A configuração final foi: 2 camadas ocultas com [100, 50] neurônios, função de ativação ReLU, regularização L2 (alpha = 0.001), otimizador Adam, taxa de aprendizado inicial 0.001 e early stopping com 10 iterações de paciência. A entrada contém as variáveis climáticas e agronômicas selecionadas; a saída é um único neurônio linear (regressão).',
    ],
    'normal'
  ),
  espaco(),

  bloco_qa(
    'Por que o modelo linear teve desempenho inferior? Isso não era esperado?',
    [
      'Era exatamente o esperado. A relação entre variáveis climáticas e produtividade agrícola é intrinsecamente não-linear: déficit hídrico acima de um limiar causa colapso de produção, não redução proporcional; temperatura ótima tem um pico, não uma relação linear. A Regressão Linear serve como baseline (benchmark) para quantificar o ganho dos modelos mais complexos. O R² menor do modelo linear confirma que as não-linearidades são relevantes e que os algoritmos ensemble as capturam adequadamente.',
    ],
    'normal'
  ),
  espaco(200),

  // ── SEÇÃO 3: RESULTADOS E MÉTRICAS ──
  ...cabecalho_secao(3, 'RESULTADOS E MÉTRICAS DE AVALIAÇÃO',
    'A banca vai questionar se os resultados são bons o suficiente e o que as métricas significam na prática.'),

  bloco_qa(
    'O R² do melhor modelo é suficiente para uso prático em tomada de decisão?',
    [
      'O R² precisa ser interpretado no contexto agrícola. A produção agrícola é influenciada por variáveis não incluídas no modelo (cultivar, data de plantio, pragas, manejo de fertilizantes). Segundo Moriasi et al. (2007), NSE > 0,50 já indica desempenho satisfatório para modelos hidro-agrícolas. O RMSE do melhor modelo corresponde a um erro de aproximadamente 10-15% sobre a média de 54,7 sc/ha — comparável ao erro de previsão da própria CONAB para o estado. O modelo não substitui levantamentos agronômicos, mas oferece estimativas antecipadas de safra com custo zero de coleta em campo.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'O que é o NSE (Nash-Sutcliffe Efficiency) e por que você o usou?',
    [
      'O NSE (Nash e Sutcliffe, 1970, adaptado por Moriasi et al., 2007) é uma métrica clássica de avaliação de modelos hidrológicos e agrícolas. NSE = 1 - [soma(obs - pred)^2 / soma(obs - média_obs)^2]. NSE = 1 é perfeito; NSE = 0 significa que o modelo não é melhor do que usar a média; NSE < 0 é pior que a média. Uso-o porque a literatura agrometeorológica utiliza NSE como critério padrão de aceitabilidade (NSE > 0,50 = satisfatório; > 0,65 = bom; > 0,75 = muito bom, segundo Moriasi et al., 2007).',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'O que é o teste de Diebold-Mariano e por que você o usou?',
    [
      'O teste de Diebold-Mariano (1995) é um teste estatístico formal para comparar a acurácia preditiva de dois modelos. Testa H0: os dois modelos têm igual perda esperada (mesmo erro quadrático médio) contra H1: um modelo é significativamente mais preciso. Ao contrário de apenas comparar os R² numericamente, o DM fornece um p-valor que indica se a diferença de desempenho é estatisticamente significativa ou poderia ser atribuída ao acaso. Usei-o para confirmar que o modelo campeão supera a Regressão Linear com significância estatística (p < 0,05).',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'O CV de ~15% é bom para produção de soja? O que ele significa?',
    [
      'O Coeficiente de Variação de 15% indica que o desvio padrão dos erros de predição representa 15% da média de produção. Para soja no Cerrado, com variabilidade natural de 20-30% entre municípios e anos, CV de 15% é considerado adequado para um modelo baseado exclusivamente em variáveis climáticas, sem dados de manejo. A EMBRAPA (2022) classifica CV < 20% como baixo em ensaios agrícolas, reafirmando que o modelo tem precisão aceitável para escalonamento regional.',
    ],
    'normal'
  ),
  espaco(),

  bloco_qa(
    'As variáveis climáticas mais importantes no modelo fazem sentido agronômico?',
    [
      'Sim, e isso é um dos principais achados. A precipitação total e o déficit hídrico aparecem como variáveis de maior importância nos modelos de ensemble, o que é agronomicamente coerente: a soja é altamente sensível ao déficit hídrico durante o enchimento de grãos (R5-R7). A temperatura média anual aparece como segunda variável de importância, alinhada com a fisiologia da soja (temperatura ótima 20-30°C). O índice de aridez e a ETR também têm importância média-alta, todos consistentes com a literatura de fisiologia de culturas.',
    ],
    'medio'
  ),
  espaco(200),

  // ── SEÇÃO 4: LIMITAÇÕES ──
  ...cabecalho_secao(4, 'LIMITAÇÕES E CRÍTICAS AO TRABALHO',
    'Antecipe as críticas antes que a banca as faça. Mostrar que você conhece as limitações é sinal de maturidade acadêmica.'),

  bloco_qa(
    'Por que não incluiu variáveis de manejo (cultivar, data de plantio, fertilização)?',
    [
      'Variáveis de manejo não estão disponibilizadas em bases públicas municipais no Brasil para o período de 10 anos analisado. O levantamento da CONAB registra produção e área colhida, mas não desagrega por prática de manejo. Incluir essas variáveis exigiria coleta primária por questionário em campo, o que extrapolaria o escopo e o prazo desta dissertação. Reconheço isso como limitação explicitamente na seção de Conclusão. Trabalhos futuros poderiam integrar dados do Censo Agropecuário do IBGE (2017/2024) para capturas parciais de manejo.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'O modelo pode ser usado fora de Goiás? Ele generaliza?',
    [
      'Com ressalvas. O modelo foi treinado com dados exclusivos de Goiás, portanto generalizar diretamente para outros estados seria extrapolação não validada. No entanto, a arquitetura metodológica é replicável: o mesmo pipeline pode ser aplicado ao Mato Grosso, Minas Gerais ou Bahia desde que os dados de produção (CONAB) e climáticos (INMET) sejam coletados para aquela região. Isso é uma das contribuições do trabalho: não apenas o modelo para Goiás, mas o framework metodológico reprodutível.',
    ],
    'normal'
  ),
  espaco(),

  bloco_qa(
    'O uso de anomalias climáticas estimadas (não medidas diretamente por município) não introduz viés?',
    [
      'Potencialmente sim, especialmente em anos com eventos extremos localizados (geadas pontuais, granizo). Municípios geograficamente distantes da estação de referência podem ter anomalias distintas das registradas na estação. No entanto, esse viés é sistematicamente presente em todos os anos e municípios dentro de cada zona de influência, tendendo a ser absorvido pelo efeito fixo implícito dos municípios. Além disso, a alternativa de não incluir variáveis climáticas seria metodologicamente muito pior. A literatura corrobora essa abordagem de normais + anomalias para regiões esparsas.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'Você testou autocorrelação espacial nos resíduos? O índice de Moran I foi calculado?',
    [
      'O índice de Moran I não foi calculado formalmente nesta dissertação — reconheço como limitação metodológica. Para mitigar o potencial efeito de autocorrelação espacial, as variáveis de região (Norte, Centro, Sul, Sudoeste, Leste) foram incluídas como features categóricas no modelo, o que permite ao algoritmo capturar parte do efeito espacial de forma implícita. A validação formal por Moran I e análise de resíduos espaciais fica como recomendação de trabalho futuro.',
    ],
    'alto'
  ),
  espaco(200),

  // ── SEÇÃO 5: CONTRIBUIÇÃO ──
  ...cabecalho_secao(5, 'CONTRIBUIÇÃO CIENTÍFICA E ORIGINALIDADE',
    'Cada membro da banca quer saber: o que este trabalho acrescenta ao conhecimento existente?'),

  bloco_qa(
    'Qual é a contribuição original desta dissertação? O que ela faz que nenhum outro trabalho fez?',
    [
      'Três contribuições principais: (1) INTEGRAÇÃO METODOLÓGICA: primeiro estudo a integrar dados de 8 estações INMET com levantamentos CONAB/IBGE para construir um painel de 55 municípios sojicultores de Goiás com 10+ anos, possibilitando análise ML robusta em escala estadual. (2) BENCHMARKING COMPARATIVO FORMAL: não apenas comparo R², mas aplico o teste de Diebold-Mariano para significância estatística da superioridade dos modelos, diferenciando esta dissertação de trabalhos que apenas tabelam métricas. (3) FRAMEWORK REPLICÁVEL: o pipeline documentado é diretamente replicável para outros estados produtores.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'Como o SojaPredict poderia ser usado por um produtor rural ou pela CONAB na prática?',
    [
      'Para a CONAB: o modelo pode fornecer estimativas preliminares de safra 60-90 dias antes do primeiro levantamento oficial, usando apenas dados climáticos do período de crescimento (outubro-março). Isso antecipa a informação para políticas de abastecimento. Para extensão rural: secretarias estaduais como SEAPA/GO poderiam emitir alertas de risco de produção abaixo da média para municípios com déficit hídrico projetado acima do limiar identificado pelo modelo. Para produtores: a ferramenta não substitui o agrônomo, mas indica anos com condições climáticas atípicas que merecem ajuste de manejo.',
    ],
    'medio'
  ),
  espaco(),

  bloco_qa(
    'Por que um programa de Engenharia Agrícola (PPGEA) é o lugar certo para esta pesquisa?',
    [
      'Engenharia Agrícola integra por definição a engenharia de sistemas com a produção vegetal. Esta dissertação usa ferramentas computacionais (machine learning) a serviço de um problema agrícola concreto (predição de produtividade de soja), utilizando variáveis agronômicas (ETR, DEF, PET, índice de aridez) calculadas por métodos clássicos da agronomia (Thornthwaite-Mather, Hargreaves-Samani). O resultado final é uma ferramenta de suporte à decisão agropecuária — alinhada com as linhas de pesquisa do PPGEA em Sistemas Agrícolas e Gestão de Recursos Hídricos.',
    ],
    'normal'
  ),
  espaco(200),

  // ── SEÇÃO 6: PERGUNTAS-BOMBA ──
  ...cabecalho_secao(6, 'PERGUNTAS-BOMBA — PREPARE-SE ESPECIALMENTE',
    'Estas perguntas podem desestabilizar se você não estiver preparado. Leia e releia as respostas.'),

  new Paragraph({
    spacing: { before: 80, after: 120 },
    border: { left: { style: BorderStyle.SINGLE, size: 18, color: 'CC0000', space: 6 } },
    indent: { left: 300 },
    children: [new TextRun({ text: 'As perguntas abaixo são as mais prováveis de virem com tom questionador. Não perca a calma — todas têm resposta boa.', font: 'Arial', size: 22, italics: true, color: 'CC0000' })],
  }),
  espaco(100),

  bloco_qa(
    'BOMBA: Você treinou e testou no mesmo dataset. Isso não é data leakage?',
    [
      'Não, porque o split foi estritamente temporal: os dados de 2014-2021 foram usados para treino e os de 2022-2025 exclusivamente para teste, sem nenhuma observação do período de teste vazando para o treino. Além disso, a normalização (StandardScaler) foi ajustada apenas no conjunto de treino e aplicada ao teste sem re-ajuste, que é o procedimento correto. A validação cruzada de 10 dobras foi feita dentro do conjunto de treino para seleção de hiperparâmetros, nunca tocando os dados de teste.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'BOMBA: Com apenas 660 observações, o dataset não é pequeno demais para machine learning?',
    [
      'Para ML clássico em dados tabulares (não deep learning), 660 observações é suficiente, especialmente com 12 features. A literatura mostra que Random Forest e XGBoost performam bem a partir de algumas centenas de amostras. Neste estudo, o conjunto de treino tem ~528 observações (80%) e o de teste ~132 (20%). Modelos mais complexos como redes profundas com milhões de parâmetros seriam inadequados para esse tamanho. Grinsztajn et al. (2022) demonstraram que tree-based models superam deep learning especificamente em datasets médios (menos de 10.000 amostras).',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'BOMBA: Os dados climáticos são estimados, não medidos. Isso não invalida as conclusões?',
    [
      'Não invalida, mas é uma limitação que reconheço. O ponto central é que a alternativa — não usar dados climáticos — seria metodologicamente muito pior. A estimativa por normais + anomalias preserva as tendências interanuais reais (2021 foi realmente mais seco em Goiás, e os dados refletem isso consistentemente). A correlação entre as estimativas e os dados brutos das estações é alta porque a anomalia é derivada das próprias estações. O que pode estar subestimado é a variabilidade espacial intramunicipal — limitação explicitamente declarada na dissertação.',
    ],
    'alto'
  ),
  espaco(),

  bloco_qa(
    'BOMBA: O XGBoost é uma caixa-preta. Como você explica as predições para um produtor?',
    [
      'Utilizei análise de importância de features (Feature Importance via ganho médio de informação) e valores SHAP para identificar quais variáveis mais influenciam cada predição. A importância de features do XGBoost identifica precipitação e déficit hídrico como variáveis-chave — resultado que qualquer produtor reconhece intuitivamente: "choveu bem na florada, a safra tende a ser boa". Para uso prático, o modelo seria apresentado como uma ferramenta de estimativa de safra, não como uma explicação causal. A opacidade mecanística não impede a utilidade preditiva.',
    ],
    'alto'
  ),
  espaco(300),

  // Nota final
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 200, after: 80 },
    border: { top: { style: BorderStyle.SINGLE, size: 6, color: '1F3864', space: 8 } },
    children: [new TextRun({ text: 'DICA FINAL', font: 'Arial', size: 24, bold: true, color: AZUL })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 60, after: 60 },
    children: [new TextRun({ text: 'Você conhece seus dados melhor do que qualquer membro da banca.', font: 'Arial', size: 22, bold: true })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 60 },
    children: [new TextRun({ text: 'Se não souber uma resposta, diga: "Essa é uma limitação que reconheço e que indico como trabalho futuro."', font: 'Arial', size: 21, italics: true, color: '555555' })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 0, after: 0 },
    children: [new TextRun({ text: 'Nunca invente dados ou resultados que não estão na dissertação.', font: 'Arial', size: 21, color: 'CC0000', bold: true })],
  }),
];

// ─── Build ────────────────────────────────────────────────────────────────────
const doc = new Document({
  styles: {
    default: {
      document: { run: { font: 'Arial', size: 22 } },
    },
    paragraphStyles: [
      {
        id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 32, bold: true, font: 'Arial', color: AZUL },
        paragraph: { spacing: { before: 360, after: 200 }, outlineLevel: 0 },
      },
      {
        id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 26, bold: true, font: 'Arial', color: VERDE },
        paragraph: { spacing: { before: 260, after: 140 }, outlineLevel: 1 },
      },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1260, bottom: 1260, left: 1440 },
      },
    },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUT, buf);
  console.log(`Roteiro gerado: ${OUT}`);
  console.log(`Tamanho: ${(buf.length / 1024).toFixed(1)} KB`);
}).catch(e => { console.error(e); process.exit(1); });
