/**
 * Gera os elementos pré-textuais da dissertação SojaPredict GO.
 * ABNT NBR 14724:2011
 * Execução: NODE_PATH="C:/Users/gabri/AppData/Roaming/npm/node_modules" node scripts/gerar_pretextual.js
 */
require("module").Module._initPaths && require("module").Module._initPaths();
try { require("docx"); } catch(e) {
  require("module").Module.globalPaths.push("C:/Users/gabri/AppData/Roaming/npm/node_modules");
}
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel,
  PageBreak, PageNumber, Header, Footer, BorderStyle, TabStopType,
  WidthType, Table, TableRow, TableCell, ShadingType,
} = require("docx");
const fs   = require("fs");
const path = require("path");

const OUTDIR = path.join(__dirname, "..", "dissertacao");
if (!fs.existsSync(OUTDIR)) fs.mkdirSync(OUTDIR);

const FONT = "Times New Roman";
const SZ   = 24;   // 12pt
const SZ14 = 28;   // 14pt

// ─── Helpers ─────────────────────────────────────────────────────────────────
const T  = (text, opts) => new TextRun({ text, font: FONT, size: SZ, ...opts });
const B  = (text, sz)   => T(text, { bold: true, size: sz || SZ });
const sp = ()            => new Paragraph({ spacing: { after: 0 }, children: [T("")] });

const pC = (text, opts) => new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { line: 360, after: 200 },
  children: typeof text === "string" ? [T(text)] : text,
  ...opts,
});
const pJ = (text, opts) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { line: 360, after: 200 },
  indent: { firstLine: 709 },
  children: typeof text === "string" ? [T(text)] : text,
  ...opts,
});
const pL = (text, opts) => new Paragraph({
  alignment: AlignmentType.LEFT,
  spacing: { line: 360, after: 100 },
  children: typeof text === "string" ? [T(text)] : text,
  ...opts,
});

// Título de seção pré-textual (ABNT: maiúsculas, negrito, centralizado, sem número)
const titPre = (text) => new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 0, after: 400, line: 360 },
  pageBreakBefore: true,
  children: [new TextRun({ text, font: FONT, size: SZ, bold: true, allCaps: true })],
});

// Linha em branco de assinatura (para Folha de Aprovação)
const assinatura = (label) => [
  pC("_".repeat(60)),
  pC(label),
  sp(),
];

// ─── Entrada de sumário manual (com líder de pontos) ─────────────────────────
const tocEntry = (text, nivel, num) => {
  const indent = nivel === 1 ? 0 : nivel === 2 ? 480 : 960;
  return new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { line: 360, after: 80 },
    indent: { left: indent },
    tabStops: [{ type: TabStopType.RIGHT, position: 8508, leader: "dot" }],
    children: [
      new TextRun({ text: num ? `${num}  ${text}` : text, font: FONT, size: SZ }),
      new TextRun({ text: "\t", font: FONT, size: SZ }),
      new TextRun({ text: "00", font: FONT, size: SZ, color: "AAAAAA" }),
    ],
  });
};

// ─── Conteúdo ────────────────────────────────────────────────────────────────
const children = [];
const $ = (...items) => items.forEach(i => children.push(i));

// ══════════════════════════════════════════════════════════════════════════════
// 1. CAPA (ABNT NBR 14724, item 4.1.1.1)
// ══════════════════════════════════════════════════════════════════════════════
$(
  pC([B("UNIVERSIDADE ESTADUAL DE GOIÁS", SZ)]),
  pC([B("PROGRAMA DE PÓS-GRADUAÇÃO EM ENGENHARIA AGRÍCOLA", SZ)]),
  pC([B("E CIÊNCIAS AMBIENTAIS", SZ)]),
  sp(), sp(), sp(), sp(),
  pC([B("GABRIEL SÁ DA SILVEIRA", SZ)]),
  sp(), sp(), sp(), sp(),
  pC([B("MODELAGEM E PREVISÃO DA PRODUTIVIDADE DA SOJA A PARTIR DE", SZ14)]),
  pC([B("DADOS CLIMÁTICOS DO ESTADO DE GOIÁS USANDO", SZ14)]),
  pC([B("APRENDIZADO DE MÁQUINA", SZ14)]),
  sp(), sp(), sp(), sp(), sp(), sp(), sp(), sp(),
  pC("Anápolis, GO"),
  pC("2025"),
);

// ══════════════════════════════════════════════════════════════════════════════
// 2. FOLHA DE ROSTO (ABNT NBR 14724, item 4.1.1.2)
// ══════════════════════════════════════════════════════════════════════════════
$(
  new Paragraph({ pageBreakBefore: true, spacing: { after: 0 }, children: [T("")] }),
  pC([B("GABRIEL SÁ DA SILVEIRA", SZ)]),
  sp(), sp(), sp(),
  pC([B("MODELAGEM E PREVISÃO DA PRODUTIVIDADE DA SOJA A PARTIR DE", SZ14)]),
  pC([B("DADOS CLIMÁTICOS DO ESTADO DE GOIÁS USANDO", SZ14)]),
  pC([B("APRENDIZADO DE MÁQUINA", SZ14)]),
  sp(), sp(), sp(),
  // Nota de natureza (ABNT: alinhada à direita, metade direita da página)
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 200 },
    indent: { left: 4500 },
    children: [T(
      "Dissertação apresentada ao Programa de Pós-Graduação em " +
      "Engenharia Agrícola e Ciências Ambientais da Universidade " +
      "Estadual de Goiás como requisito parcial para obtenção do " +
      "título de Mestre em Engenharia Agrícola e Ciências Ambientais.",
      { size: SZ }
    )],
  }),
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 60 },
    indent: { left: 4500 },
    children: [T("Área de concentração: Sistemas de Produção Agropecuária e Agroindustrial.", { size: SZ })],
  }),
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 200 },
    indent: { left: 4500 },
    children: [T("Orientador: Prof. Dr. Francisco Ramos de Melo.", { size: SZ })],
  }),
  sp(), sp(), sp(), sp(), sp(), sp(),
  pC("Anápolis, GO"),
  pC("2025"),
);

// ══════════════════════════════════════════════════════════════════════════════
// 3. FOLHA DE APROVAÇÃO (ABNT NBR 14724, item 4.1.1.3)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("FOLHA DE APROVAÇÃO"),
  pC([B("GABRIEL SÁ DA SILVEIRA", SZ)]),
  sp(),
  pC([B("MODELAGEM E PREVISÃO DA PRODUTIVIDADE DA SOJA A PARTIR DE DADOS CLIMÁTICOS DO ESTADO DE GOIÁS USANDO APRENDIZADO DE MÁQUINA", SZ)]),
  sp(),
  pJ("Dissertação apresentada ao Programa de Pós-Graduação em Engenharia Agrícola e Ciências Ambientais da Universidade Estadual de Goiás como requisito parcial para obtenção do título de Mestre em Engenharia Agrícola e Ciências Ambientais."),
  sp(),
  pL([T("Aprovada em: _____ / _____ / 2025.")]),
  sp(),
  pC([B("BANCA EXAMINADORA", SZ)]),
  sp(),
  ...assinatura("Prof. Dr. Francisco Ramos de Melo (Orientador)\nUniversidade Estadual de Goiás (UEG)"),
  ...assinatura("Prof. Dr. _________________________________\nInstituição"),
  ...assinatura("Prof. Dr. _________________________________\nInstituição"),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4. DEDICATÓRIA (opcional — ABNT NBR 14724, item 4.1.2.1)
// ══════════════════════════════════════════════════════════════════════════════
$(
  new Paragraph({ pageBreakBefore: true, spacing: { after: 0 }, children: [T("")] }),
  sp(), sp(), sp(), sp(), sp(), sp(), sp(), sp(), sp(), sp(),
  new Paragraph({
    alignment: AlignmentType.RIGHT,
    spacing: { line: 360, after: 200 },
    children: [T("À minha família, pelo apoio incondicional em todos os momentos desta caminhada.")],
  }),
);

// ══════════════════════════════════════════════════════════════════════════════
// 5. AGRADECIMENTOS (opcional — ABNT NBR 14724, item 4.1.2.2)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("AGRADECIMENTOS"),
  pJ("Ao Prof. Dr. Francisco Ramos de Melo, pela orientação segura, pela disponibilidade e pela confiança depositada no desenvolvimento desta pesquisa."),
  pJ("À Universidade Estadual de Goiás (UEG), ao Programa de Pós-Graduação em Engenharia Agrícola e Ciências Ambientais e ao corpo docente, pelos ensinamentos e pela infraestrutura disponibilizada."),
  pJ("À Companhia Nacional de Abastecimento (CONAB) e ao Instituto Nacional de Meteorologia (INMET), pela disponibilização dos dados de produtividade e climáticos que viabilizaram este estudo."),
  pJ("Aos colegas de programa, pelo companheirismo, pelas discussões acadêmicas e pelo apoio mútuo ao longo desta jornada."),
  pJ("À minha família, pelo suporte emocional e pela compreensão durante os períodos de dedicação intensiva à pesquisa."),
  pJ("A todos que, de forma direta ou indireta, contribuíram para a realização deste trabalho."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 6. RESUMO (ABNT NBR 14724, item 4.1.3.1 + NBR 6028)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("RESUMO"),
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 0 },
    children: [T(
      "A previsão da produtividade de soja (Glycine max (L.) Merr.) é de fundamental importância " +
      "para o planejamento agropecuário em Goiás, estado responsável por aproximadamente 11% da " +
      "produção nacional de grãos. O presente estudo teve como objetivo desenvolver, validar e " +
      "comparar modelos de aprendizado de máquina para previsão da produtividade de soja no estado " +
      "de Goiás, utilizando variáveis climáticas e componentes do balanço hídrico como preditores. " +
      "Foram analisadas 660 observações de 55 municípios em 12 safras (2014–2025), obtidas da " +
      "Companhia Nacional de Abastecimento (CONAB), do Instituto Brasileiro de Geografia e " +
      "Estatística (IBGE) e do Instituto Nacional de Meteorologia (INMET). As 14 variáveis " +
      "preditoras incluíram temperatura do ar (máxima, mínima, média e amplitude), precipitação " +
      "total, umidade relativa, evapotranspiração potencial estimada pelo método de " +
      "Hargreaves-Samani (FAO-56), e componentes do balanço hídrico de Thornthwaite-Mather (1955): " +
      "evapotranspiração real, déficit hídrico, excedente hídrico, armazenamento no solo, razão " +
      "ETR/PET e índice de aridez. Foram comparados quatro tratamentos em Delineamento " +
      "Inteiramente Casualizado (DIC) com 10 repetições por validação cruzada k-fold: Regressão " +
      "Linear Múltipla (T1), Random Forest (T2), XGBoost (T3) e Rede Neural Artificial Multilayer " +
      "Perceptron (T4). O Random Forest obteve o melhor desempenho no conjunto de teste " +
      "(R² = 0,562; RMSE = 286,8 kg ha⁻¹; MAPE = 6,88%; NSE = 0,562), com superioridade " +
      "estatisticamente significativa sobre o modelo linear pelo Teste de Diebold-Mariano " +
      "(p < 0,001) e sobre o MLP (p = 0,024). A ANOVA one-way não identificou diferença " +
      "significativa entre os tratamentos (F = 2,44; p = 0,080), indicando diferenças de pequena " +
      "magnitude. A evapotranspiração real anual foi a variável de maior importância preditiva " +
      "(MDI = 14,45%; Gain = 24,38%), seguida da precipitação total e do índice de aridez, " +
      "confirmando que o balanço hídrico integrado é o principal determinante da produtividade de " +
      "soja em condições de sequeiro no Cerrado goiano. O sistema SojaPredict GO, desenvolvido " +
      "como aplicação web em Python/Flask, demonstrou viabilidade técnica para operacionalização " +
      "como ferramenta de apoio à tomada de decisão no agronegócio."
    )],
  }),
  sp(),
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 0 },
    children: [
      T("Palavras-chave: ", { bold: true }),
      T("aprendizado de máquina; Random Forest; XGBoost; balanço hídrico; produtividade da soja; Cerrado; Goiás."),
    ],
  }),
);

// ══════════════════════════════════════════════════════════════════════════════
// 7. ABSTRACT (ABNT NBR 14724, item 4.1.3.2)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("ABSTRACT"),
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 0 },
    children: [T(
      "Soybean (Glycine max (L.) Merr.) yield prediction is of fundamental importance for " +
      "agricultural planning in Goiás, a state responsible for approximately 11% of Brazil's " +
      "national grain production. This study aimed to develop, validate, and compare machine " +
      "learning models for soybean yield prediction in the state of Goiás, using climatic " +
      "variables and water balance components as predictors. A total of 660 observations from " +
      "55 municipalities over 12 crop seasons (2014–2025) were analyzed, sourced from CONAB, " +
      "IBGE, and INMET. The 14 predictive variables included air temperature (maximum, minimum, " +
      "mean, and thermal amplitude), total precipitation, relative humidity, potential " +
      "evapotranspiration estimated by the Hargreaves-Samani (FAO-56) method, and components of " +
      "the Thornthwaite-Mather (1955) water balance: actual evapotranspiration, water deficit, " +
      "water surplus, soil water storage, ETR/PET ratio, and aridity index. Four treatments were " +
      "compared in a Completely Randomized Design (CRD) with 10 replications by k-fold " +
      "cross-validation: Multiple Linear Regression (T1), Random Forest (T2), XGBoost (T3), and " +
      "Multilayer Perceptron artificial neural network (T4). Random Forest achieved the best " +
      "performance on the test set (R² = 0.562; RMSE = 286.8 kg ha⁻¹; MAPE = 6.88%; " +
      "NSE = 0.562), with statistically significant superiority over the linear model by the " +
      "Diebold-Mariano Test (p < 0.001) and over MLP (p = 0.024). One-way ANOVA revealed no " +
      "significant difference among treatments (F = 2.44; p = 0.080), indicating small-magnitude " +
      "differences. Annual actual evapotranspiration was the most important predictive variable " +
      "(MDI = 14.45%; Gain = 24.38%), followed by total precipitation and aridity index, " +
      "confirming that integrated water balance is the primary determinant of soybean yield under " +
      "rainfed conditions in the Goiás Cerrado. The SojaPredict GO system, developed as a " +
      "Python/Flask web application, demonstrated technical feasibility for operational deployment " +
      "as a decision-support tool in agribusiness."
    )],
  }),
  sp(),
  new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 276, after: 0 },
    children: [
      T("Keywords: ", { bold: true }),
      T("machine learning; Random Forest; XGBoost; water balance; soybean yield; Cerrado; Goiás."),
    ],
  }),
);

// ══════════════════════════════════════════════════════════════════════════════
// 8. LISTA DE FIGURAS (ABNT NBR 14724, item 4.1.3.5)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("LISTA DE FIGURAS"),
);

const figuras = [
  [1,  "Distribuição da produtividade de soja por região produtora e evolução da produtividade média anual. Goiás, 2014–2025."],
  [2,  "Histograma e estimativa da densidade de kernel (KDE) da produtividade de soja (n = 660)."],
  [3,  "Evolução da produtividade média de soja por região produtora em Goiás (2014–2025)."],
  [4,  "Gráficos Q-Q normal para produtividade e precipitação total anual."],
  [5,  "Fator de Inflação da Variância (VIF) das 14 variáveis preditoras padronizadas."],
  [6,  "Dispersão entre valores observados e preditos de produtividade (conjunto de teste, n = 132)."],
  [7,  "Distribuição das métricas nas 10 dobras de validação cruzada por modelo."],
  [8,  "Dispersão observado × predito nos 10 folds de validação cruzada (n = 660)."],
  [9,  "Distribuição de R² e RMSE nas 10 dobras de validação cruzada (gráfico de violino)."],
  [10, "Análise de resíduos do modelo de Regressão Linear (T1), conjunto de teste (n = 132)."],
  [11, "Importância das 14 variáveis preditoras por três métodos complementares."],
  [12, "Matriz de correlação de Pearson entre as 14 variáveis preditoras e a produtividade."],
  [13, "Componentes do balanço hídrico anual médio em Goiás e relação precipitação-déficit-produtividade."],
  [14, "Evapotranspiração potencial anual e temperatura média anual. Goiás, 2014–2025."],
  [15, "Mapa de calor da produtividade de soja por município e safra. Goiás, 2014–2025."],
];

figuras.forEach(([n, cap]) => {
  children.push(new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { line: 360, after: 60 },
    tabStops: [{ type: TabStopType.RIGHT, position: 8508, leader: "dot" }],
    children: [
      new TextRun({ text: `Figura ${n}`, font: FONT, size: SZ, bold: true }),
      new TextRun({ text: `  ${cap}`, font: FONT, size: SZ }),
      new TextRun({ text: "\t", font: FONT, size: SZ }),
      new TextRun({ text: "00", font: FONT, size: SZ, color: "AAAAAA" }),
    ],
  }));
});

// ══════════════════════════════════════════════════════════════════════════════
// 9. LISTA DE TABELAS (ABNT NBR 14724, item 4.1.3.4)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("LISTA DE TABELAS"),
);

const tabelas = [
  [1,  "Estatística descritiva das variáveis resposta e preditoras (n = 660 observações, 55 municípios, safras 2014–2025)."],
  [2,  "Produtividade média de soja (kg ha⁻¹) por região produtora. Goiás (2014–2025)."],
  [3,  "Evolução da produtividade média de soja (kg ha⁻¹) em Goiás por safra (2014–2025)."],
  [4,  "Resultados dos testes de normalidade (KS e SW) para as variáveis do estudo (α = 0,05, n = 660)."],
  [5,  "Fator de Inflação da Variância (VIF) das variáveis preditoras padronizadas."],
  [6,  "Métricas de desempenho dos modelos T1–T4 na partição treinamento/teste (80/20, seed = 42)."],
  [7,  "Resultados da validação cruzada de 10 dobras: média ± desvio padrão por modelo."],
  [8,  "ANOVA one-way e Kruskal-Wallis para as métricas de validação cruzada (10 dobras, α = 0,05)."],
  [9,  "Comparações múltiplas pelo teste de Tukey HSD para RMSE na validação cruzada (α = 0,05)."],
  [10, "Teste de Diebold-Mariano (DM) para todos os pares de modelos. Variância HAC Newey-West."],
  [11, "Diagnóstico dos resíduos da Regressão Linear (T1) no conjunto de teste (n = 132)."],
  [12, "Importância das 14 variáveis preditoras por três métodos: MDI do RF, Gain do XGBoost e Permutação."],
  [13, "Componentes médias do balanço hídrico anual por safra. Goiás (2014–2025)."],
];

tabelas.forEach(([n, cap]) => {
  children.push(new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { line: 360, after: 60 },
    tabStops: [{ type: TabStopType.RIGHT, position: 8508, leader: "dot" }],
    children: [
      new TextRun({ text: `Tabela ${n}`, font: FONT, size: SZ, bold: true }),
      new TextRun({ text: `  ${cap}`, font: FONT, size: SZ }),
      new TextRun({ text: "\t", font: FONT, size: SZ }),
      new TextRun({ text: "00", font: FONT, size: SZ, color: "AAAAAA" }),
    ],
  }));
});

// ══════════════════════════════════════════════════════════════════════════════
// 10. LISTA DE ABREVIATURAS E SIGLAS (ABNT NBR 14724, item 4.1.3.3)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("LISTA DE ABREVIATURAS E SIGLAS"),
);

const siglas = [
  ["ABNT",    "Associação Brasileira de Normas Técnicas"],
  ["ANN",     "Artificial Neural Network (Rede Neural Artificial)"],
  ["ARM",     "Armazenamento de Água no Solo"],
  ["ANOVA",   "Analysis of Variance (Análise de Variância)"],
  ["CAD",     "Capacidade de Água Disponível no Solo"],
  ["CONAB",   "Companhia Nacional de Abastecimento"],
  ["CV",      "Coeficiente de Variação"],
  ["DEF",     "Déficit Hídrico"],
  ["DIC",     "Delineamento Inteiramente Casualizado"],
  ["DM",      "Teste de Diebold-Mariano"],
  ["DP",      "Desvio Padrão"],
  ["EMBRAPA", "Empresa Brasileira de Pesquisa Agropecuária"],
  ["ENOS",    "El Niño-Oscilação Sul"],
  ["ETR",     "Evapotranspiração Real"],
  ["EXC",     "Excedente Hídrico"],
  ["FAO",     "Food and Agriculture Organization of the United Nations"],
  ["HAC",     "Heteroscedasticity and Autocorrelation Consistent"],
  ["IBGE",    "Instituto Brasileiro de Geografia e Estatística"],
  ["INMET",   "Instituto Nacional de Meteorologia"],
  ["KDE",     "Kernel Density Estimation"],
  ["KS",      "Kolmogorov-Smirnov"],
  ["MAE",     "Mean Absolute Error (Erro Médio Absoluto)"],
  ["MAPE",    "Mean Absolute Percentage Error (Erro Percentual Médio Absoluto)"],
  ["MDI",     "Mean Decrease in Impurity (Redução Média de Impureza)"],
  ["ML",      "Machine Learning (Aprendizado de Máquina)"],
  ["MLP",     "Multilayer Perceptron (Perceptron Multicamada)"],
  ["MSE",     "Mean Squared Error (Erro Quadrático Médio)"],
  ["NSE",     "Nash-Sutcliffe Efficiency (Coeficiente de Eficiência de Nash-Sutcliffe)"],
  ["OLS",     "Ordinary Least Squares (Mínimos Quadrados Ordinários)"],
  ["PET",     "Evapotranspiração Potencial"],
  ["R²",      "Coeficiente de Determinação"],
  ["RF",      "Random Forest (Floresta Aleatória)"],
  ["RMSE",    "Root Mean Squared Error (Raiz do Erro Quadrático Médio)"],
  ["RNA",     "Rede Neural Artificial"],
  ["SHAP",    "SHapley Additive exPlanations"],
  ["SW",      "Shapiro-Wilk"],
  ["UEG",     "Universidade Estadual de Goiás"],
  ["VIF",     "Variance Inflation Factor (Fator de Inflação da Variância)"],
  ["XGBoost", "Extreme Gradient Boosting"],
];

siglas.forEach(([abbr, def]) => {
  children.push(new Paragraph({
    alignment: AlignmentType.LEFT,
    spacing: { line: 360, after: 60 },
    tabStops: [{ type: TabStopType.LEFT, position: 1800 }],
    children: [
      new TextRun({ text: abbr, font: FONT, size: SZ, bold: true }),
      new TextRun({ text: "\t", font: FONT, size: SZ }),
      new TextRun({ text: def,  font: FONT, size: SZ }),
    ],
  }));
});

// ══════════════════════════════════════════════════════════════════════════════
// 11. SUMÁRIO (ABNT NBR 14724, item 4.1.3.7 + NBR 6027)
// Nota: os números de página serão atualizados ao abrir no Word (Ctrl+A → F9)
// ══════════════════════════════════════════════════════════════════════════════
$(
  titPre("SUMÁRIO"),
);

// Entradas pré-textuais (sem numeração)
const preTextuais = [
  "FOLHA DE APROVAÇÃO", "DEDICATÓRIA", "AGRADECIMENTOS",
  "RESUMO", "ABSTRACT", "LISTA DE FIGURAS",
  "LISTA DE TABELAS", "LISTA DE ABREVIATURAS E SIGLAS",
];
preTextuais.forEach(t => children.push(tocEntry(t, 1, null)));

children.push(sp());

// Entradas textuais
const sumEntradas = [
  [1, "1", "INTRODUÇÃO", []],
  [1, "2", "REVISÃO DE LITERATURA", [
    [2, "2.1", "Importância econômica da soja no Brasil e no Cerrado goiano"],
    [2, "2.2", "Influência do clima na produtividade da soja"],
    [2, "2.3", "Modelagem preditiva na agricultura"],
    [2, "2.4", "Aprendizado de máquina aplicado à previsão de produtividade"],
    [2, "2.5", "Redes Neurais Artificiais (RNA)"],
    [2, "2.6", "Random Forest e XGBoost na previsão agrícola"],
    [2, "2.7", "Python como plataforma de implementação"],
    [2, "2.8", "Balanço hídrico como variável preditora de produtividade"],
  ]],
  [1, "3", "OBJETIVOS", [
    [2, "3.1", "Objetivo Geral"],
    [2, "3.2", "Objetivos Específicos"],
  ]],
  [1, "4", "MATERIAL E MÉTODOS", [
    [2, "4.1", "Área de estudo e dados utilizados"],
    [2, "4.2", "Delineamento Experimental"],
    [2, "4.3", "Preparação e Processamento de Dados"],
    [2, "4.4", "Desenvolvimento de Modelos Preditivos"],
    [2, "4.5", "Simulação e Validação dos Modelos"],
    [2, "4.6", "Visualização e Análise dos Resultados"],
    [2, "4.7", "Análise Estatística"],
  ]],
  [1, "5", "RESULTADOS E DISCUSSÃO", [
    [2, "5.1",  "Estatística Descritiva do Conjunto de Dados"],
    [2, "5.2",  "Análise de Normalidade e Homogeneidade de Variâncias"],
    [2, "5.3",  "Análise de Multicolinearidade: Fator de Inflação da Variância (VIF)"],
    [2, "5.4",  "Desempenho dos Modelos na Partição Treinamento/Teste"],
    [2, "5.5",  "Validação Cruzada Estratificada (10-Fold) no Delineamento DIC"],
    [2, "5.6",  "Comparação Estatística dos Modelos: ANOVA e Teste de Tukey HSD"],
    [2, "5.7",  "Teste de Diebold-Mariano: Comparação da Capacidade Preditiva"],
    [2, "5.8",  "Análise de Resíduos do Modelo de Regressão Linear (T1)"],
    [2, "5.9",  "Importância das Variáveis Preditoras"],
    [2, "5.10", "Análise do Balanço Hídrico e suas Relações com a Produtividade"],
    [2, "5.11", "Distribuição Espacial da Produtividade por Município e Safra"],
    [2, "5.12", "Discussão Integrada dos Resultados"],
  ]],
  [1, "6", "CONCLUSÃO", []],
];

sumEntradas.forEach(([nivel, num, titulo, subs]) => {
  children.push(tocEntry(titulo, nivel, num));
  (subs || []).forEach(([snivel, snum, stitulo]) => children.push(tocEntry(stitulo, snivel, snum)));
});

children.push(sp());
children.push(tocEntry("REFERÊNCIAS", 1, null));

// ══════════════════════════════════════════════════════════════════════════════
// DOCUMENTO
// ══════════════════════════════════════════════════════════════════════════════
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: SZ } } },
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1701, right: 1134, bottom: 1134, left: 1701 },
      },
    },
    // Sem cabeçalho/rodapé de página nos pré-textuais (ABNT)
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  const out = path.join(OUTDIR, "pretextual.docx");
  fs.writeFileSync(out, buf);
  console.log(`\nDOCX salvo: ${out}`);
  console.log(`Tamanho: ${(buf.length / 1024).toFixed(0)} KB`);
}).catch(err => {
  console.error("Erro:", err);
  process.exit(1);
});
