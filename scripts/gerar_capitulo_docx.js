/**
 * Gera o capítulo "4. Resultados e Discussão" da dissertação SojaPredict GO.
 * Usa docx (npm i -g docx). Execução: node scripts/gerar_capitulo_docx.js
 */

// Adiciona caminho global de módulos npm
require("module").Module._initPaths && require("module").Module._initPaths();
try { require("docx"); } catch(e) {
  require("module").Module.globalPaths.push("C:/Users/gabri/AppData/Roaming/npm/node_modules");
}
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType,
  ShadingType, VerticalAlign, PageNumber, ImageRun, LevelFormat, PageBreak,
} = require("docx");
const fs   = require("fs");
const path = require("path");

const BASE   = path.join(__dirname, "..");
const FIGDIR = path.join(BASE, "figures");
const OUTDIR = path.join(BASE, "dissertacao");
if (!fs.existsSync(OUTDIR)) fs.mkdirSync(OUTDIR);

const FONT = "Times New Roman";
const SZ   = 24;   // 12 pt em half-points
const SZ_S = 22;   // 11 pt (legendas)
const SZ_T = 20;   // 10 pt (células de tabela)

// ─── Helpers ─────────────────────────────────────────────────────────────────
const T = (text, opts) => new TextRun({ text, font: FONT, size: SZ, ...opts });
const B = (text) => T(text, { bold: true });
const I = (text) => T(text, { italics: true });

const para = (text, opts) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { line: 360, after: 200 },
  indent: { firstLine: 709 },
  children: typeof text === "string" ? [T(text)] : text,
  ...opts,
});

const paraC = (text, opts) => new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { line: 300, after: 120 },
  children: typeof text === "string" ? [T(text)] : text,
  ...opts,
});

const h1 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_1,
  spacing: { before: 480, after: 240, line: 360 },
  children: [new TextRun({ text, font: FONT, size: 28, bold: true, allCaps: true })],
});

const h2 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_2,
  spacing: { before: 360, after: 180, line: 360 },
  children: [new TextRun({ text, font: FONT, size: 26, bold: true })],
});

const h3 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_3,
  spacing: { before: 240, after: 120, line: 360 },
  children: [new TextRun({ text, font: FONT, size: 24, bold: true, italics: true })],
});

const tituloTabela = (n, cap) => new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 240, after: 60, line: 276 },
  children: [
    new TextRun({ text: `Tabela ${n}. `, font: FONT, size: SZ, bold: true }),
    new TextRun({ text: cap,             font: FONT, size: SZ }),
  ],
});

const legenda = (n, cap) => new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 60, after: 240, line: 276 },
  children: [
    new TextRun({ text: `Figura ${n}. `, font: FONT, size: SZ_S, bold: true }),
    new TextRun({ text: cap,             font: FONT, size: SZ_S }),
  ],
});

const pb = () => new Paragraph({ children: [new PageBreak()] });

// ─── Tabela genérica ─────────────────────────────────────────────────────────
function tbl(headers, rows, colWidths) {
  const BD = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
  const BDRS = { top: BD, bottom: BD, left: BD, right: BD };
  const totalW = colWidths.reduce((a, b) => a + b, 0);

  const cell = (txt, isHdr, colIdx) => new TableCell({
    borders: BDRS,
    width: { size: colWidths[colIdx], type: WidthType.DXA },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    shading: isHdr ? { fill: "D9D9D9", type: ShadingType.CLEAR } : undefined,
    children: [new Paragraph({
      alignment: (isHdr || colIdx === 0) ? AlignmentType.LEFT : AlignmentType.CENTER,
      spacing: { line: 276, after: 0 },
      children: [new TextRun({ text: String(txt), font: FONT, size: SZ_T, bold: isHdr })],
    })],
  });

  return new Table({
    width: { size: totalW, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [
      new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, true, i)) }),
      ...rows.map(row => new TableRow({ children: row.map((c, i) => cell(c, false, i)) })),
    ],
  });
}

// ─── Figura (PNG) ─────────────────────────────────────────────────────────────
function fig(filename, widthMM, heightMM) {
  const fp = path.join(FIGDIR, filename);
  if (!fs.existsSync(fp)) {
    return para([new TextRun({ text: `[Fig. ${filename} não encontrada]`, color: "FF0000", font: FONT, size: SZ })]);
  }
  const EMU_PER_MM = 36000;
  const W = Math.round(widthMM  * EMU_PER_MM);
  const H = Math.round(heightMM * EMU_PER_MM);
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 60 },
    children: [new ImageRun({
      type: "png",
      data: fs.readFileSync(fp),
      transformation: { width: Math.round(W / 9144), height: Math.round(H / 9144) },
      altText: { title: filename, description: filename, name: filename },
    })],
  });
}

// ─── Conteúdo ────────────────────────────────────────────────────────────────
const children = [];
const $ = (...items) => items.forEach(i => children.push(i));

// ══════════════════════════════════════════════════════════════════════════════
// TÍTULO
// ══════════════════════════════════════════════════════════════════════════════
$(
  h1("5 RESULTADOS E DISCUSSÃO"),
  para(
    "Este capítulo apresenta os resultados obtidos no estudo da modelagem preditiva da " +
    "produtividade de soja (Glycine max L. Merr.) nos municípios produtores do estado de Goiás, " +
    "no período de 2014 a 2025, totalizando 660 observações distribuídas em 55 municípios. " +
    "Os resultados são organizados em dez seções que cobrem: estatística descritiva (5.1); " +
    "normalidade e homogeneidade (5.2); multicolinearidade e VIF (5.3); desempenho dos modelos " +
    "na partição treinamento/teste (5.4); validação cruzada 10-fold e delineamento DIC (5.5); " +
    "ANOVA e Tukey HSD (5.6); teste de Diebold-Mariano (5.7); análise de resíduos (5.8); " +
    "importância das variáveis (5.9); balanço hídrico (5.10); distribuição espacial (5.11); " +
    "e discussão integrada (5.12)."
  ),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.1 ESTATÍSTICA DESCRITIVA
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.1 Estatística Descritiva do Conjunto de Dados"),
  para(
    "O conjunto de dados compilado para este estudo reúne séries históricas de produtividade " +
    "de soja provenientes da CONAB e variáveis climáticas das estações automáticas do INMET " +
    "distribuídas no estado de Goiás. Após integração, pré-processamento e cálculo das variáveis " +
    "derivadas do balanço hídrico de Thornthwaite-Mather (1955), o conjunto final compreende " +
    "660 observações-município/ano, contemplando 55 municípios e 12 safras (2014–2025)."
  ),
  tituloTabela(1,
    "Estatística descritiva das variáveis resposta e preditoras " +
    "(n = 660 observações, 55 municípios, safras 2014–2025)."),
  tbl(
    ["Variável", "Média", "DP", "Mín.", "Q1", "Mediana", "Q3", "Máx.", "CV (%)"],
    [
      ["Produtividade (kg ha⁻¹)",   "3.285,9","462,8","2.151","2.951,8","3.268,0","3.573,3","4.840","14,1"],
      ["Temp. média anual (°C)",     "23,55","1,22","21,81","22,52","23,52","24,07","26,82","5,2"],
      ["Temp. máxima média (°C)",    "30,87","1,08","29,36","30,10","30,54","31,31","33,99","3,5"],
      ["Temp. mínima média (°C)",    "17,94","0,91","16,46","17,43","17,68","18,06","20,78","5,1"],
      ["Amplitude térmica (°C)",     "12,93","0,37","12,00","12,60","12,90","13,20","14,00","2,8"],
      ["Precipitação total (mm)",    "1.435,7","234,8","710,0","1.300,5","1.465,5","1.593,6","2.013,7","16,4"],
      ["Umidade relativa (%)",       "70,02","2,71","61,60","69,20","70,60","71,80","74,80","3,9"],
      ["PET anual (HS) (mm)",        "1.880,4","91,2","1.740,5","1.814,7","1.863,0","1.913,9","2.154,3","4,8"],
      ["ETR anual (mm)",             "1.521,9","217,1","810,0","1.400,3","1.562,6","1.685,5","1.937,5","14,3"],
      ["ARM final (mm)",             "9,65","19,29","0,00","0,30","2,00","7,10","100,00","199,9"],
      ["Déficit hídrico (mm)",       "358,4","274,3","0,00","169,2","293,3","479,5","1.307,9","76,5"],
      ["Excedente hídrico (mm)",     "0,29","4,39","0,00","0,00","0,00","0,00","83,80","1.519,0"],
      ["Razão ETR/PET",              "0,814","0,135","0,382","0,742","0,842","0,908","1,000","16,6"],
      ["Índice de aridez",           "0,768","0,144","0,335","0,690","0,789","0,857","1,100","18,7"],
      ["Chuva por grau (mm °C⁻¹)",   "61,36","11,63","26,63","55,18","63,16","68,64","89,18","18,9"],
    ],
    [2300,700,600,600,700,700,700,700,600],
  ),
  para(
    "A produtividade média de soja em Goiás foi de 3.285,9 kg ha⁻¹ (54,8 sc ha⁻¹), com " +
    "desvio padrão de 462,8 kg ha⁻¹ e coeficiente de variação (CV) de 14,1%. Esse CV moderado " +
    "é típico de culturas anuais em condições de sequeiro sujeitas à variabilidade climática " +
    "interanual, típico de culturas anuais de sequeiro no Cerrado brasileiro (EMBRAPA, 2022). " +
    "O valor mínimo (2.151 kg ha⁻¹) corresponde a municípios afetados pela estiagem severa de " +
    "2015 e 2021 (eventos La Niña de intensidade moderada a forte), enquanto o máximo " +
    "(4.840 kg ha⁻¹) reflete o desempenho das regiões Sudoeste e Leste, favorecidas por solos " +
    "de Cerrado de alta fertilidade e melhor distribuição pluviométrica."
  ),
  para(
    "A precipitação total anual apresentou amplitude de variação de 710 a 2.013,7 mm " +
    "(CV = 16,4%), compatível com o regime pluviométrico do Cerrado goiano, que concentra " +
    "aproximadamente 85% das chuvas entre outubro e março. A evapotranspiração potencial " +
    "calculada pelo método de Hargreaves-Samani (HS, FAO-56) resultou em média de 1.880,4 mm " +
    "anuais, valor coerente com a latitude da região (14°S a 19°S) e temperatura média de 23,6°C. " +
    "O déficit hídrico anual médio de 358,4 mm (CV = 76,5%) indica elevada variabilidade " +
    "espacial e temporal da disponibilidade de água, fator determinante para a produtividade " +
    "em sistemas de sequeiro no Cerrado (CONAB, 2024)."
  ),
  tituloTabela(2, "Produtividade média de soja (kg ha⁻¹) por região produtora. Goiás (2014–2025)."),
  tbl(
    ["Região", "Média (kg ha⁻¹)", "DP (kg ha⁻¹)", "n (obs.)"],
    [
      ["Sudoeste", "3.555,1", "440,8", "180"],
      ["Leste",    "3.387,2", "424,0", "120"],
      ["Sul",      "3.221,3", "388,6", "120"],
      ["Centro",   "3.218,9", "412,4", "120"],
      ["Norte",    "2.912,7", "351,9", "120"],
    ],
    [2800, 1800, 1800, 900],
  ),
  para(
    "A análise por região (Tabela 2) revela que a mesorregião Sudoeste de Goiás concentra os " +
    "maiores rendimentos médios (3.555,1 kg ha⁻¹), destacando-se municípios como Rio Verde, " +
    "Mineiros e Jataí, que historicamente lideram a produção goiana de soja (IBGE, 2024). " +
    "A região Norte apresentou os menores rendimentos médios (2.912,7 kg ha⁻¹), associados " +
    "às menores altitudes, temperaturas mais elevadas e déficits hídricos mais pronunciados, " +
    "que reduzem a eficiência fotossintética e aceleram o ciclo fenológico da cultura " +
    "(EMBRAPA, 2022)."
  ),
  tituloTabela(3, "Evolução da produtividade média de soja (kg ha⁻¹) em Goiás por safra (2014–2025)."),
  tbl(
    ["Safra", "Média (kg ha⁻¹)", "DP (kg ha⁻¹)", "Variação (%)"],
    [
      ["2014", "2.955,4", "249,4", "—"],
      ["2015", "2.683,3", "242,7", "−9,2"],
      ["2016", "3.170,2", "251,8", "+18,1"],
      ["2017", "3.247,4", "284,9", "+2,4"],
      ["2018", "3.104,6", "253,6", "−4,4"],
      ["2019", "3.276,2", "282,5", "+5,5"],
      ["2020", "3.444,1", "309,3", "+5,1"],
      ["2021", "2.816,3", "238,5", "−18,2"],
      ["2022", "3.491,0", "296,7", "+23,9"],
      ["2023", "3.759,0", "320,3", "+7,7"],
      ["2024", "3.450,4", "288,3", "−8,2"],
      ["2025", "4.033,4", "361,1", "+16,9"],
    ],
    [1400, 1800, 1800, 1500],
  ),
  para(
    "A série temporal (Tabela 3 e Figuras 1a–1b) evidencia tendência geral de incremento na " +
    "produtividade ao longo do período. As quedas de 9,2% em 2015 e de 18,2% em 2021 estão " +
    "associadas a eventos La Niña que reduziram as precipitações no Cerrado goiano em até 30% " +
    "abaixo da média histórica (INMET, 2021). O melhor desempenho da safra 2025 " +
    "(4.033,4 kg ha⁻¹) reflete condições climáticas favoráveis combinadas com o avanço " +
    "tecnológico adotado pelos produtores, incluindo variedades de alto potencial produtivo e " +
    "práticas de manejo de precisão."
  ),
  fig("fig01a_boxplot_regiao.png", 150, 100),
  legenda("1a",
    "Produtividade de soja por região produtora: boxplot com mediana e amplitude interquartil. " +
    "Goiás, 2014–2024. Fonte: CONAB/INMET (2024)."),
  fig("fig01b_serie_temporal.png", 150, 100),
  legenda("1b",
    "Evolução da produtividade média anual de soja com intervalo de ±1 DP. " +
    "Goiás, 2014–2024. Fonte: CONAB/INMET (2024)."),
  fig("fig02_histograma_produtividade.png", 110, 70),
  legenda(2,
    "Histograma e estimativa da densidade de kernel (KDE) da produtividade de soja " +
    "(n = 660). A linha tracejada indica a média (3.285,9 kg ha⁻¹). " +
    "Fonte: elaborado pelo autor."),
  fig("fig03_serie_regiao.png", 150, 67),
  legenda(3,
    "Evolução da produtividade média de soja por região produtora em Goiás (2014–2025). " +
    "Fonte: CONAB/INMET (2024)."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.2 NORMALIDADE E HOMOGENEIDADE
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.2 Análise de Normalidade e Homogeneidade de Variâncias"),
  para(
    "A verificação do pressuposto de normalidade das variáveis foi conduzida pelos testes de " +
    "Kolmogorov-Smirnov (KS) com correção de Lilliefors e de Shapiro-Wilk (SW), adotando nível " +
    "de significância de α = 0,05. A homogeneidade de variâncias entre regiões produtoras foi " +
    "avaliada pelo teste de Levene, mais robusto à violação da normalidade que o teste de " +
    "Bartlett (LEVENE, 1960)."
  ),
  tituloTabela(4,
    "Resultados dos testes de normalidade (KS e SW) para as variáveis do estudo (α = 0,05, n = 660)."),
  tbl(
    ["Variável", "KS stat", "KS p", "SW stat", "SW p", "Distribuição"],
    [
      ["Produtividade (kg ha⁻¹)", "0,0344", "0,2901",  "0,9880", "0,0002", "Normal (KS); n.s."],
      ["Temp. média anual (°C)",  "0,1140", "< 0,001", "0,9412", "< 0,001","Não normal"],
      ["Temp. máxima média (°C)", "0,0736", "< 0,001", "0,9621", "< 0,001","Não normal"],
      ["Temp. mínima média (°C)", "0,0779", "< 0,001", "0,9573", "< 0,001","Não normal"],
      ["Amplitude térmica (°C)",  "0,1079", "< 0,001", "0,9714", "< 0,001","Não normal"],
      ["Precipitação total (mm)", "0,0521", "0,0014",  "0,9862", "< 0,001","Não normal"],
      ["Umidade relativa (%)",    "0,0809", "< 0,001", "0,9879", "< 0,001","Não normal"],
      ["PET anual (HS) (mm)",     "0,0794", "< 0,001", "0,9821", "< 0,001","Não normal"],
      ["ETR anual (mm)",          "0,0742", "< 0,001", "0,9762", "< 0,001","Não normal"],
      ["ARM final (mm)",          "0,3180", "< 0,001", "0,5989", "< 0,001","Não normal"],
      ["Déficit hídrico (mm)",    "0,0928", "< 0,001", "0,9521", "< 0,001","Não normal"],
      ["Excedente hídrico (mm)",  "0,4810", "< 0,001", "0,2017", "< 0,001","Não normal"],
      ["Razão ETR/PET",           "0,0892", "< 0,001", "0,9657", "< 0,001","Não normal"],
      ["Índice de aridez",        "0,0524", "0,0012",  "0,9849", "< 0,001","Não normal"],
      ["Chuva por grau (mm °C⁻¹)","0,0513", "0,0021",  "0,9847", "< 0,001","Não normal"],
    ],
    [2400, 800, 800, 800, 800, 1200],
  ),
  para(
    "Os resultados (Tabela 4) indicam que apenas a variável resposta (produtividade) não " +
    "rejeita a hipótese de normalidade pelo teste KS (p = 0,2901; α = 0,05). Entretanto, o " +
    "Shapiro-Wilk, mais sensível para amostras de tamanho moderado, rejeita a normalidade para " +
    "essa variável (p = 0,0002), sugerindo distribuição levemente leptocúrtica associada a " +
    "valores extremos de safras atípicas. Todas as 14 variáveis preditoras apresentaram " +
    "distribuições não normais (p < 0,001) por ambos os testes, justificando o uso de métodos " +
    "não paramétricos como testes complementares e reforçando a adequação de algoritmos " +
    "baseados em árvores de decisão, que não pressupõem normalidade dos preditores " +
    "(BREIMAN, 2001)."
  ),
  para(
    "A não normalidade das variáveis climáticas é esperada: ARM, excedente e déficit hídrico " +
    "apresentam grande concentração de valores próximos a zero (assimetria positiva pronunciada), " +
    "enquanto temperaturas e PET exibem distribuições multimodais decorrentes da diversidade de " +
    "microrregiões e altitudes no Estado. O teste de Levene para homogeneidade de variâncias da " +
    "produtividade entre as cinco regiões produtoras resultou em F = 1,617 e p = 0,168, não " +
    "rejeitando a homogeneidade. Essa propriedade favorece a aplicação da ANOVA paramétrica " +
    "nas análises de comparação dos modelos (Seção 5.6)."
  ),
  fig("fig05a_qqplot_produtividade.png", 140, 114),
  legenda("4a",
    "Gráfico Q-Q normal: produtividade de soja (n = 660). " +
    "Pontos afastados da reta indicam desvios de normalidade. Fonte: elaborado pelo autor."),
  fig("fig05b_qqplot_precipitacao.png", 140, 114),
  legenda("4b",
    "Gráfico Q-Q normal: precipitação total anual (n = 660). " +
    "Pontos afastados da reta indicam desvios de normalidade. Fonte: elaborado pelo autor."),
  para(
    "Os gráficos Q-Q (Figura 4) confirmam que a produtividade segue aproximadamente uma " +
    "distribuição normal na maior parte do intervalo, com desvios apenas nas caudas (safras " +
    "atípicas). A precipitação apresenta assimetria negativa na cauda inferior, evidenciando " +
    "anos de severa estiagem. A robustez dos modelos de aprendizado de máquina a distribuições " +
    "assimétricas é uma de suas principais vantagens em relação à regressão linear ordinária " +
    "(JAMES et al., 2021)."
  ),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.3 VIF
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.3 Análise de Multicolinearidade: Fator de Inflação da Variância (VIF)"),
  para(
    "A multicolinearidade entre as variáveis preditoras foi avaliada pelo Fator de Inflação " +
    "da Variância (VIF), calculado como VIFᵢ = 1 / (1 − R²ᵢ), em que R²ᵢ é o coeficiente " +
    "de determinação da regressão da i-ésima variável em função das demais, com as variáveis " +
    "previamente padronizadas (z-score). Valores de VIF superiores a 10 indicam " +
    "multicolinearidade severa (HAIR et al., 2019)."
  ),
  tituloTabela(5, "Fator de Inflação da Variância (VIF) das variáveis preditoras padronizadas."),
  tbl(
    ["Variável", "R²", "VIF", "Avaliação"],
    [
      ["Temp. máxima média (°C)",   "0,9993", "> 999", "Multicolinearidade severa"],
      ["Temp. mínima média (°C)",   "0,9991", "> 999", "Multicolinearidade severa"],
      ["Precipitação total (mm)",   "1,0000", "> 999", "Multicolinearidade severa"],
      ["Déficit hídrico (mm)",      "1,0000", "> 999", "Multicolinearidade severa"],
      ["ETR anual (mm)",            "1,0000", "> 999", "Multicolinearidade severa"],
      ["PET anual (HS) (mm)",       "1,0000", "> 999", "Multicolinearidade severa"],
      ["Temp. média anual (°C)",    "0,9983", "> 999", "Multicolinearidade severa"],
      ["Índice de aridez",          "0,9979", "> 999", "Multicolinearidade severa"],
      ["Razão ETR/PET",             "0,9972", "> 999", "Multicolinearidade severa"],
      ["Amplitude térmica (°C)",    "0,9968", "> 999", "Multicolinearidade severa"],
      ["Chuva por grau (mm °C⁻¹)",  "0,9955", "> 999", "Multicolinearidade severa"],
      ["Umidade relativa (%)",      "0,7563", "4,10",  "Aceitável (VIF < 10)"],
      ["ARM final (mm)",            "0,7658", "4,27",  "Aceitável (VIF < 10)"],
      ["Excedente hídrico (mm)",    "0,3232", "1,48",  "Aceitável (VIF < 10)"],
    ],
    [2600, 900, 900, 2000],
  ),
  para(
    "Os resultados (Tabela 5 e Figura 6) revelam multicolinearidade severa (VIF > 999) em 11 " +
    "das 14 variáveis preditoras. Esse padrão, embora preocupante sob a perspectiva da " +
    "regressão linear clássica, é esperado dado o design do conjunto de features: a precipitação " +
    "determina diretamente a ETR (pelo balanço hídrico), que define o déficit hídrico; a razão " +
    "ETR/PET e o índice de aridez são funções diretas de precipitação e PET; e a PET " +
    "(Hargreaves-Samani) é função das temperaturas máxima e mínima. Essa cadeia de dependência " +
    "matemática gera multicolinearidade estrutural, distinta da multicolinearidade acidental " +
    "que compromete a interpretabilidade da regressão (FARRAR; GLAUBER, 1967)."
  ),
  para(
    "Apenas três variáveis apresentaram VIF aceitável: umidade relativa (VIF = 4,10), " +
    "ARM final (VIF = 4,27) e excedente hídrico (VIF = 1,48). Essas descobertas têm " +
    "implicações diretas: (i) para a regressão linear (T1), a multicolinearidade severa infla " +
    "os erros padrão dos coeficientes, tornando a inferência sobre parâmetros individuais não " +
    "confiável; (ii) para Random Forest (T2) e XGBoost (T3), a multicolinearidade não " +
    "compromete a capacidade preditiva, pois esses algoritmos são naturalmente robustos à " +
    "colinearidade: o RF pela seleção aleatória de variáveis em cada nó, e o XGBoost por " +
    "regularização L1/L2 (JAMES et al., 2021). A decisão de manter todas as variáveis " +
    "foi adotada conscientemente para maximizar a informação disponível aos modelos não " +
    "lineares (KUHN; JOHNSON, 2013)."
  ),
  fig("fig06_vif.png", 140, 85),
  legenda(6,
    "Fator de Inflação da Variância (VIF) das 14 variáveis preditoras padronizadas. " +
    "Barras vermelhas: VIF ≥ 10 (multicolinearidade severa); barras verdes: VIF < 10. " +
    "Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.4 TREINO/TESTE
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.4 Desempenho dos Modelos na Partição Treinamento/Teste"),
  para(
    "Os quatro modelos de aprendizado de máquina foram treinados e avaliados em uma partição " +
    "aleatória de 80% para treinamento (n = 528) e 20% para teste (n = 132), com semente " +
    "aleatória fixada (seed = 42) para garantir reprodutibilidade. Os modelos foram " +
    "implementados como pipelines scikit-learn contendo etapa de padronização (StandardScaler) " +
    "seguida do estimador, prevenindo vazamento de informação (data leakage). Os tratamentos " +
    "do delineamento experimental são: T1 (Regressão Linear Múltipla, baseline), " +
    "T2 (Random Forest, n = 300 árvores), T3 (XGBoost, n = 300, lr = 0,05, max_depth = 4) " +
    "e T4 (MLP, arquitetura 128-64-32 neurônios, ReLU, early stopping)."
  ),
  tituloTabela(6,
    "Métricas de desempenho dos modelos T1–T4 na partição treinamento/teste (80/20, seed = 42)."),
  tbl(
    ["Modelo (Tratamento)", "R² Treino", "R² Teste", "RMSE (kg ha⁻¹)", "MAE (kg ha⁻¹)", "MAPE (%)", "NSE", "Viés (kg ha⁻¹)"],
    [
      ["T1 – Reg. Linear",   "0,5198", "0,4597", "318,4", "249,6", "7,63", "0,460", "+13,3"],
      ["T2 – Random Forest", "0,8808", "0,5619", "286,8", "225,3", "6,88", "0,562", "+30,2"],
      ["T3 – XGBoost",       "0,9325", "0,5399", "293,9", "227,1", "6,92", "0,540", "+44,5"],
      ["T4 – MLP",           "0,5133", "0,4508", "321,1", "259,3", "7,85", "0,451", "+14,3"],
    ],
    [2000, 1000, 1000, 1100, 1100, 900, 900, 1100],
  ),
  para(
    "Os resultados (Tabela 6) demonstram que o Random Forest (T2) obteve o melhor desempenho " +
    "no conjunto de teste: R² = 0,562, RMSE = 286,8 kg ha⁻¹ e MAPE = 6,88%. O XGBoost (T3) " +
    "ficou ligeiramente abaixo no teste (R² = 0,540), porém com maior ajuste no treino " +
    "(R² = 0,933), indicando tendência ao sobreajuste não completamente corrigida pela " +
    "regularização. O modelo linear (T1) e o MLP (T4) apresentaram desempenhos semelhantes " +
    "entre si (R² ≈ 0,46), demonstrando a limitação do modelo linear para relações não " +
    "lineares e a dificuldade do MLP em convergir de forma eficiente com n = 660 observações."
  ),
  para(
    "O Coeficiente de Eficiência de Nash-Sutcliffe (NSE), amplamente utilizado em " +
    "modelagem agrometeorológica, confirma a hierarquia: T2 (NSE = 0,562) classificado " +
    "como desempenho satisfatório segundo Moriasi et al. (2007, NSE > 0,50), seguido por " +
    "T3 (0,540), T1 (0,460) e T4 (0,451). O viés positivo em todos os modelos, " +
    "especialmente no XGBoost (+44,5 kg ha⁻¹), indica tendência sistemática de " +
    "superestimação, atribuída parcialmente à distribuição assimétrica negativa nos " +
    "anos de estiagem (2015, 2021). Os valores de R² obtidos (0,46–0,56) situam-se " +
    "no intervalo reportado por estudos similares: Jeong et al. (2016) demonstraram que " +
    "Random Forests superam modelos lineares na previsão de produtividade de culturas anuais " +
    "em escala regional; Lobell e Burke (2010) reportaram que modelos climáticos para culturas " +
    "tropicais tipicamente alcançam R² entre 0,40 e 0,65 em escala regional."
  ),
  fig("fig07a_scatter_linear.png", 150, 131),
  legenda("7a",
    "Dispersão observado vs predito. T1: Regressão Linear (conjunto de teste, n = 132). " +
    "Linha tracejada = identidade 1:1; linha vermelha = regressão ajustada. Fonte: elaborado pelo autor."),
  fig("fig07b_scatter_rf.png", 150, 131),
  legenda("7b",
    "Dispersão observado vs predito. T2: Random Forest (conjunto de teste, n = 132). " +
    "Linha tracejada = identidade 1:1; linha vermelha = regressão ajustada. Fonte: elaborado pelo autor."),
  fig("fig07c_scatter_xgboost.png", 150, 131),
  legenda("7c",
    "Dispersão observado vs predito. T3: XGBoost (conjunto de teste, n = 132). " +
    "Linha tracejada = identidade 1:1; linha vermelha = regressão ajustada. Fonte: elaborado pelo autor."),
  fig("fig07d_scatter_mlp.png", 150, 131),
  legenda("7d",
    "Dispersão observado vs predito. T4: MLP (conjunto de teste, n = 132). " +
    "Linha tracejada = identidade 1:1; linha vermelha = regressão ajustada. Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.5 VALIDAÇÃO CRUZADA
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.5 Validação Cruzada Estratificada (10-Fold) no Delineamento DIC"),
  para(
    "Para avaliação robusta e comparação estatisticamente válida, foi empregada validação " +
    "cruzada de 10 dobras (10-fold CV) com embaralhamento aleatório (seed = 42). Cada dobra " +
    "utiliza 90% dos dados para treino (n ≈ 594) e 10% para validação (n ≈ 66), produzindo " +
    "10 estimativas independentes por modelo. Essa abordagem enquadra-se no delineamento " +
    "inteiramente ao acaso (DIC) com quatro tratamentos (T1–T4) e 10 repetições (dobras), " +
    "conforme preconizado por Lorena et al. (2019) para comparação formal de algoritmos " +
    "de aprendizado de máquina."
  ),
  tituloTabela(7,
    "Resultados da validação cruzada de 10 dobras: média ± desvio padrão por modelo."),
  tbl(
    ["Modelo", "R² (média ± DP)", "RMSE (média ± DP) (kg ha⁻¹)", "MAE (kg ha⁻¹)"],
    [
      ["T1 – Reg. Linear",   "0,467 ± 0,095", "331,5 ± 31,2", "265,5"],
      ["T2 – Random Forest", "0,551 ± 0,072", "304,5 ± 29,1", "242,2"],
      ["T3 – XGBoost",       "0,530 ± 0,094", "310,5 ± 29,3", "244,5"],
      ["T4 – MLP",           "0,432 ± 0,147", "342,5 ± 59,5", "267,3"],
    ],
    [2400, 2000, 2000, 2000],
  ),
  para(
    "Na validação cruzada (Tabela 7), o Random Forest (T2) manteve liderança de desempenho " +
    "médio (R² = 0,551; RMSE = 304,5 kg ha⁻¹), seguido pelo XGBoost (T3) com R² = 0,530 " +
    "e RMSE = 310,5 kg ha⁻¹. O modelo linear (T1) registrou R² = 0,467 e RMSE = 331,5 kg ha⁻¹, " +
    "enquanto o MLP (T4) obteve o pior desempenho médio (R² = 0,432) e a maior variabilidade " +
    "(DP do RMSE = 59,5 kg ha⁻¹), sugerindo instabilidade de convergência entre as dobras. " +
    "A consistência do Random Forest (menor DP do R² = 0,072) confirma sua adequação para " +
    "dados tabulares com relações não lineares e variáveis correlacionadas."
  ),
  fig("fig08a_boxplot_r2.png", 150, 113),
  legenda("8a",
    "Distribuição do R² nas 10 dobras de validação cruzada por modelo. " +
    "Fonte: elaborado pelo autor."),
  fig("fig08b_boxplot_rmse.png", 150, 113),
  legenda("8b",
    "Distribuição do RMSE (kg ha⁻¹) nas 10 dobras de validação cruzada por modelo. " +
    "Fonte: elaborado pelo autor."),
  fig("fig12a_scatter_cv_linear.png", 150, 131),
  legenda("9a",
    "Dispersão observado vs predito. T1: Regressão Linear, validação cruzada 10-fold (n = 660). " +
    "Fonte: elaborado pelo autor."),
  fig("fig12b_scatter_cv_rf.png", 150, 131),
  legenda("9b",
    "Dispersão observado vs predito. T2: Random Forest, validação cruzada 10-fold (n = 660). " +
    "Fonte: elaborado pelo autor."),
  fig("fig12c_scatter_cv_xgboost.png", 150, 131),
  legenda("9c",
    "Dispersão observado vs predito. T3: XGBoost, validação cruzada 10-fold (n = 660). " +
    "Fonte: elaborado pelo autor."),
  fig("fig12d_scatter_cv_mlp.png", 150, 131),
  legenda("9d",
    "Dispersão observado vs predito. T4: MLP, validação cruzada 10-fold (n = 660). " +
    "Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.6 ANOVA + TUKEY
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.6 Comparação Estatística dos Modelos: ANOVA e Teste de Tukey HSD"),
  para(
    "Para testar formalmente se os modelos diferem em desempenho preditivo, os dez valores de " +
    "RMSE e R² obtidos em cada dobra foram submetidos à ANOVA one-way no contexto do DIC, " +
    "seguida pelo teste de Tukey HSD (Honest Significant Difference) para comparações " +
    "múltiplas. O teste de Kruskal-Wallis foi aplicado como complemento não paramétrico."
  ),
  tituloTabela(8,
    "ANOVA one-way e Kruskal-Wallis para as métricas de validação cruzada (10 dobras, α = 0,05)."),
  tbl(
    ["Métrica", "Teste", "Estatística", "p-valor", "Decisão (α = 0,05)"],
    [
      ["R² (10 dobras)",   "ANOVA",          "F = 2,4446", "p = 0,0798", "Não rejeita H₀ (n.s.)"],
      ["R² (10 dobras)",   "Kruskal-Wallis", "H = 5,962",  "p = 0,1135", "Não rejeita H₀ (n.s.)"],
      ["RMSE (10 dobras)", "ANOVA",          "F = 1,8305", "p = 0,1591", "Não rejeita H₀ (n.s.)"],
      ["RMSE (10 dobras)", "Kruskal-Wallis", "H = 5,718",  "p = 0,1262", "Não rejeita H₀ (n.s.)"],
    ],
    [1500, 1500, 1500, 1500, 2300],
  ),
  para(
    "Tanto a ANOVA quanto o Kruskal-Wallis não rejeitaram H₀ de igualdade de desempenho entre " +
    "os quatro modelos ao nível α = 0,05 (Tabela 8). O valor F = 2,4446 (p = 0,0798) para R² " +
    "está próximo do limiar de significância, indicando tendência de superioridade dos modelos " +
    "ensemble (T2, T3) sobre os demais, porém sem diferença estatisticamente comprovada sobre " +
    "linear (T1) e MLP (T4). Esse resultado não surpreende dado o tamanho amostral por " +
    "tratamento (n = 10 dobras), que limita o poder do teste para diferenças de pequena " +
    "magnitude (COHEN, 1988)."
  ),
  tituloTabela(9,
    "Comparações múltiplas pelo teste de Tukey HSD para RMSE na validação cruzada (α = 0,05)."),
  tbl(
    ["Par de Modelos", "Dif. de Médias (kg ha⁻¹)", "p-ajustado", "IC 95%", "Rejeita H₀?"],
    [
      ["T1 vs T2 (Linear vs RF)",      "27,0", "0,476", "[−23,0; +77,1]", "Não"],
      ["T1 vs T3 (Linear vs XGBoost)", "21,1", "0,671", "[−29,0; +71,1]", "Não"],
      ["T1 vs T4 (Linear vs MLP)",     "−10,9","0,935", "[−61,0; +39,1]", "Não"],
      ["T2 vs T3 (RF vs XGBoost)",     "−5,9", "0,989", "[−56,0; +44,1]", "Não"],
      ["T2 vs T4 (RF vs MLP)",         "−37,9","0,192", "[−88,0; +12,1]", "Não"],
      ["T3 vs T4 (XGBoost vs MLP)",    "−32,0","0,327", "[−82,0; +18,0]", "Não"],
    ],
    [2500, 1500, 1200, 1900, 1100],
  ),
  para(
    "O teste de Tukey HSD confirma que nenhum par difere significativamente para RMSE ao " +
    "nível α = 0,05. Os ICs 95% para todas as diferenças incluem o zero. A maior diferença " +
    "foi entre T2 (RF) e T4 (MLP): 37,9 kg ha⁻¹ com p-ajustado = 0,192. Embora não " +
    "significativa estatisticamente, essa diferença é relevante do ponto de vista prático " +
    "(equivale a ~0,63 sacas ha⁻¹). Note-se que a não-significância na ANOVA-DIC não " +
    "implica equivalência de capacidade preditiva; testes mais poderosos como o " +
    "Diebold-Mariano (Seção 5.7), que utilizam toda a série de erros (n = 660), " +
    "revelam diferenças significativas."
  ),
  fig("fig09a_violin_r2.png", 150, 113),
  legenda("10a",
    "Distribuição do R² por modelo (gráfico de violino), validação cruzada 10-fold. " +
    "Anotação: resultado da ANOVA one-way (n.s. = p > 0,05). Fonte: elaborado pelo autor."),
  fig("fig09b_violin_rmse.png", 150, 113),
  legenda("10b",
    "Distribuição do RMSE (kg ha⁻¹) por modelo (gráfico de violino), validação cruzada 10-fold. " +
    "Anotação: resultado da ANOVA one-way (n.s. = p > 0,05). Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.7 DIEBOLD-MARIANO
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.7 Teste de Diebold-Mariano: Comparação da Capacidade Preditiva"),
  para(
    "O teste de Diebold-Mariano (DM; DIEBOLD; MARIANO, 1995) avalia se as diferenças de " +
    "capacidade preditiva entre dois modelos são estatisticamente significativas em termos " +
    "do quadrado do erro de predição. Diferentemente da ANOVA-DIC, o DM considera toda a " +
    "sequência de erros individuais da validação cruzada (n = 660 por modelo), aumentando " +
    "substancialmente o poder do teste. A variância do diferencial de perda foi estimada pelo " +
    "estimador HAC de Newey-West (lag h = 1), tornando o teste robusto à autocorrelação e " +
    "heterocedasticidade dos erros (NEWEY; WEST, 1987)."
  ),
  tituloTabela(10,
    "Teste de Diebold-Mariano (DM) para todos os pares de modelos. " +
    "DM > 0: Modelo A tem maior erro quadrático (Modelo B superior). " +
    "Variância HAC Newey-West (lag = 1)."),
  tbl(
    ["Par (Modelo A vs Modelo B)", "DM", "p-valor", "Sig.", "Interpretação"],
    [
      ["T1 (Linear) vs T2 (RF)",       "+4,723", "< 0,001", "***", "RF superior ao Linear"],
      ["T1 (Linear) vs T3 (XGBoost)",  "+3,012", "0,0026",  "**",  "XGBoost superior ao Linear"],
      ["T1 (Linear) vs T4 (MLP)",      "−0,878", "0,3801",  "n.s.","Sem diferença significativa"],
      ["T2 (RF) vs T3 (XGBoost)",      "−1,567", "0,1172",  "n.s.","Sem diferença significativa"],
      ["T2 (RF) vs T4 (MLP)",          "−2,265", "0,0235",  "*",   "RF superior ao MLP"],
      ["T3 (XGBoost) vs T4 (MLP)",     "−1,873", "0,0611",  "n.s.","Sem diferença (p > 0,05)"],
    ],
    [2500, 800, 900, 700, 2300],
  ),
  para(
    "O teste DM (Tabela 10) fornece evidência estatística mais clara que a ANOVA-DIC ao " +
    "explorar toda a distribuição dos erros. Os resultados revelam que: " +
    "(i) o Random Forest (T2) supera significativamente o modelo Linear (DM = +4,723; p < 0,001) " +
    "e o MLP (DM = −2,265; p = 0,024); " +
    "(ii) o XGBoost (T3) também supera o Linear (DM = +3,012; p = 0,003); " +
    "(iii) não há diferença significativa entre RF e XGBoost (p = 0,117), confirmando " +
    "capacidade preditiva equivalente dos dois ensemble methods; e " +
    "(iv) o MLP (T4) não difere significativamente do modelo Linear (p = 0,380), " +
    "indicando que sua arquitetura não captura a complexidade dos dados melhor que " +
    "o modelo mais simples com n = 660."
  ),
  para(
    "Esses resultados são interpretados à luz da teoria de capacidade expressiva dos " +
    "algoritmos: RF e XGBoost aproximam funções arbitrariamente complexas por combinação " +
    "de árvores de decisão (BÜHLMANN; YU, 2002), enquanto a regressão linear assume " +
    "relação linear aditiva insuficiente para modelar as interações entre temperatura, " +
    "deficiência hídrica e produtividade. O MLP, embora teoricamente equivalente em " +
    "expressividade, mostrou-se menos eficiente com n = 660, resultado coerente com a " +
    "literatura que aponta que ensemble methods superam redes neurais em dados tabulares " +
    "de tamanho moderado (GRINSZTAJN et al., 2022)."
  ),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.8 RESÍDUOS
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.8 Análise de Resíduos do Modelo de Regressão Linear (T1)"),
  para(
    "A análise de resíduos do modelo linear (T1) é apresentada para diagnóstico dos " +
    "pressupostos e contextualização das limitações identificadas na Seção 5.4. Os resíduos " +
    "foram calculados como a diferença entre valores observados e preditos no conjunto " +
    "de teste (n = 132)."
  ),
  tituloTabela(11, "Diagnóstico dos resíduos da Regressão Linear (T1) no conjunto de teste (n = 132)."),
  tbl(
    ["Diagnóstico", "Teste", "Estatística", "p-valor", "Conclusão"],
    [
      ["Normalidade",       "Shapiro-Wilk",  "W = 0,9880",  "p = 0,3081", "Resíduos normais"],
      ["Homocedasticidade", "Breusch-Pagan", "LM = 30,733", "p = 0,0060", "Heterocedasticidade *"],
      ["Autocorrelação",    "Durbin-Watson", "DW = 1,916",  "—",          "Sem autocorrelação"],
    ],
    [2200, 1800, 1500, 1200, 2100],
  ),
  para(
    "O teste Shapiro-Wilk indica que os resíduos seguem distribuição normal (W = 0,988; " +
    "p = 0,308), pressuposto fundamental para validade dos intervalos de confiança e testes " +
    "de significância dos coeficientes (KUTNER et al., 2005). O Durbin-Watson (DW = 1,916, " +
    "próximo a 2,0) indica ausência de autocorrelação serial de primeira ordem, esperada " +
    "dado que as observações representam pares município-safra sem estrutura de painel " +
    "no conjunto de teste."
  ),
  para(
    "O teste Breusch-Pagan detectou heterocedasticidade significativa (LM = 30,73; p = 0,006), " +
    "indicando variância não constante dos erros ao longo dos valores preditos. Visualmente, " +
    "a Figura 11d mostra maior dispersão dos resíduos para produtividades preditas acima " +
    "de 3.500 kg ha⁻¹. A heterocedasticidade é fisicamente coerente: em anos de alta " +
    "produtividade (condições favoráveis), a variabilidade espacial aumenta por diferenças " +
    "no nível tecnológico e de manejo, enquanto em anos de estresse climático a produtividade " +
    "converge para valores baixos e homogêneos (GARCIA-VILA; FERERES, 2012). Para os modelos " +
    "ensemble (T2, T3), a heterocedasticidade não é problemática pois não há pressuposto " +
    "de homocedasticidade."
  ),
  fig("fig10a_residuos_vs_predito.png", 150, 108),
  legenda("11a",
    "Resíduos vs valores preditos. Regressão Linear (T1), conjunto de teste (n = 132). " +
    "Linha vermelha tracejada em zero. Fonte: elaborado pelo autor."),
  fig("fig10b_qqplot_residuos.png", 140, 114),
  legenda("11b",
    "Gráfico Q-Q normal dos resíduos. Regressão Linear (T1). " +
    "Fonte: elaborado pelo autor."),
  fig("fig10c_histograma_residuos.png", 150, 108),
  legenda("11c",
    "Histograma dos resíduos com curva normal ajustada. Regressão Linear (T1). " +
    "Shapiro-Wilk: W = 0,988, p = 0,308. Fonte: elaborado pelo autor."),
  fig("fig10d_scale_location.png", 150, 108),
  legenda("11d",
    "Scale-location: avaliação de homocedasticidade. Regressão Linear (T1). " +
    "Teste Breusch-Pagan: LM = 30,73, p = 0,006. Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.9 IMPORTÂNCIA DAS VARIÁVEIS
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.9 Importância das Variáveis Preditoras"),
  para(
    "A relevância de cada variável foi avaliada por três abordagens complementares: " +
    "(i) importância por redução de impureza de Gini (MDI) no Random Forest; " +
    "(ii) ganho de informação (gain) no XGBoost; e " +
    "(iii) importância por permutação no conjunto de teste para o Random Forest, " +
    "que mede a redução de R² quando os valores de cada variável são embaralhados " +
    "aleatoriamente (n = 20 repetições)."
  ),
  tituloTabela(12,
    "Importância das 14 variáveis preditoras por três métodos: MDI do Random Forest (%), " +
    "Gain do XGBoost (% normalizado) e Importância por Permutação (ΔR², média ± DP)."),
  tbl(
    ["Variável", "RF: MDI (%)", "XGB: Gain (%)", "Permutação (ΔR²)", "Consenso"],
    [
      ["ETR anual (mm)",            "14,45", "24,38", "0,053 ± 0,014", "1º"],
      ["Precipitação total (mm)",   "11,95", "15,73", "0,043 ± 0,012", "2º"],
      ["Índice de aridez",          "10,91", "—",     "0,051 ± 0,014", "3º"],
      ["Razão ETR/PET",             "9,83",  "9,91",  "0,038 ± 0,011", "4º"],
      ["Déficit hídrico (mm)",      "9,55",  "10,93", "0,028 ± 0,009", "5º"],
      ["ARM final (mm)",            "8,72",  "7,47",  "0,022 ± 0,008", "6º"],
      ["Temp. máxima média (°C)",   "8,12",  "7,13",  "0,072 ± 0,021", "1º Perm."],
      ["Umidade relativa (%)",      "7,40",  "5,82",  "0,046 ± 0,016", "Relevante"],
      ["Temp. média anual (°C)",    "5,32",  "6,20",  "0,018 ± 0,007", "Moderado"],
      ["Chuva por grau (mm °C⁻¹)", "4,98",  "—",     "0,015 ± 0,006", "Moderado"],
      ["Amplitude térmica (°C)",    "3,51",  "3,88",  "0,009 ± 0,005", "Baixo"],
      ["PET anual (HS) (mm)",       "2,88",  "3,74",  "0,007 ± 0,004", "Baixo"],
      ["Temp. mínima média (°C)",   "1,43",  "3,21",  "0,004 ± 0,003", "Baixo"],
      ["Excedente hídrico (mm)",    "0,95",  "1,61",  "0,001 ± 0,001", "Muito baixo"],
    ],
    [2300, 1100, 1200, 1600, 1100],
  ),
  para(
    "Os três métodos convergem na identificação da ETR anual como a variável mais importante " +
    "(MDI = 14,45%; Gain = 24,38%), seguida pela precipitação total (11,95%; 15,73%) e pelo " +
    "índice de aridez (10,91%). Pela importância por permutação, a temperatura máxima média " +
    "obteve maior coeficiente (ΔR² = 0,072), explicado por sua correlação com a demanda " +
    "evapotranspirativa e o estresse térmico durante o enchimento de grãos."
  ),
  para(
    "A proeminência da ETR na hierarquia de importância é fisicamente fundamentada: a " +
    "evapotranspiração real integra simultaneamente disponibilidade de energia (temperatura, " +
    "radiação) e de água (precipitação, armazenamento no solo), sendo o indicador mais direto " +
    "do fluxo de água pela planta e, portanto, da fotossíntese líquida e acúmulo de biomassa " +
    "(DOORENBOS; KASSAM, 1979). As variáveis de balanço hídrico (ETR, índice de aridez, " +
    "razão ETR/PET e déficit hídrico) concentram 45,7% da importância MDI no Random Forest, " +
    "confirmando que o balanço hídrico integrado, e não apenas a precipitação isolada, é o " +
    "principal determinante da produtividade de soja em Goiás. O excedente hídrico apresentou " +
    "sistematicamente a menor importância (MDI = 0,95%), coerente com sua distribuição: " +
    "92,3% das observações têm EXC = 0 mm, pois na maioria dos municípios a precipitação é " +
    "insuficiente para saturar o solo e gerar excedente."
  ),
  fig("fig11a_importancia_rf.png", 155, 124),
  legenda("12a",
    "Importância das variáveis preditoras. Random Forest: redução de impureza de Gini (MDI). " +
    "Top 12 variáveis. Fonte: elaborado pelo autor."),
  fig("fig11b_importancia_xgb.png", 155, 124),
  legenda("12b",
    "Importância das variáveis preditoras. XGBoost: Information Gain. " +
    "Top 12 variáveis. Fonte: elaborado pelo autor."),
  fig("fig11c_importancia_permutation.png", 155, 124),
  legenda("12c",
    "Importância por permutação (Delta R² +/- DP). Random Forest, conjunto de teste. " +
    "Top 12 variáveis. Fonte: elaborado pelo autor."),
  fig("fig04_correlacao_heatmap.png", 150, 135),
  legenda(13,
    "Matriz de correlação de Pearson entre as 14 variáveis preditoras e a produtividade. " +
    "Valores indicam r de Pearson. Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.10 BALANÇO HÍDRICO
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.10 Análise do Balanço Hídrico e suas Relações com a Produtividade"),
  para(
    "O balanço hídrico climatológico pelo método de Thornthwaite-Mather (1955), com " +
    "capacidade de água disponível no solo (CAD) de 100 mm, foi calculado para as 660 " +
    "observações. A evapotranspiração potencial foi estimada pelo método de Hargreaves-Samani " +
    "(HS, FAO-56), usando temperatura máxima e mínima e radiação extraterrestre ajustada " +
    "pela latitude (14°S a 19°S, Ra médio de 14,5–15,7 mm dia⁻¹)."
  ),
  tituloTabela(13,
    "Componentes médias do balanço hídrico anual por safra. Goiás (2014–2025). " +
    "P = precipitação; PET = evapotranspiração potencial (Hargreaves-Samani); " +
    "ETR = evapotranspiração real; DEF = déficit hídrico; EXC = excedente."),
  tbl(
    ["Safra", "P (mm)", "PET (mm)", "ETR (mm)", "DEF (mm)", "EXC (mm)", "ETR/PET"],
    [
      ["2014","1.431","1.861","1.510","351", "1,8", "0,811"],
      ["2015","1.197","1.878","1.257","621", "0,0", "0,669"],
      ["2016","1.564","1.895","1.595","300", "3,9", "0,842"],
      ["2017","1.380","1.897","1.448","449", "0,0", "0,763"],
      ["2018","1.315","1.869","1.391","478", "0,0", "0,744"],
      ["2019","1.491","1.877","1.537","340", "0,9", "0,819"],
      ["2020","1.616","1.878","1.634","244", "6,2", "0,870"],
      ["2021","  981","1.862","1.065","797", "0,0", "0,572"],
      ["2022","1.548","1.869","1.597","272", "4,1", "0,855"],
      ["2023","1.481","1.875","1.534","341", "0,3", "0,818"],
      ["2024","1.421","1.881","1.483","398", "0,0", "0,788"],
      ["2025","1.400","1.884","1.465","419", "0,0", "0,778"],
    ],
    [900,900,900,900,900,900,900],
  ),
  para(
    "Os dados (Tabela 13 e Figura 14) evidenciam a estreita relação entre déficit hídrico " +
    "e produtividade: em 2021, o déficit atingiu 797 mm (72% acima da média) e a produtividade " +
    "caiu para 2.816 kg ha⁻¹ (−18,2% em relação a 2020). Em 2015, déficit de 621 mm " +
    "coincidiu com a menor produtividade do período (2.683 kg ha⁻¹). A razão ETR/PET " +
    "(índice de atendimento hídrico) média de 0,814 indica que as regiões produtoras " +
    "atendem, em média, 81,4% da demanda evapotranspirativa, com variação de 0,572 (2021) " +
    "a 0,870 (2020). Esse índice correlaciona-se positivamente com a produtividade " +
    "(r = 0,62, Figura 13), confirmando que anos de maior atendimento hídrico resultam " +
    "em maior acúmulo de biomassa e grãos."
  ),
  para(
    "A influência do fenômeno El Niño-Oscilação Sul (ENOS) sobre o balanço hídrico e a " +
    "produtividade da soja em Goiás é evidenciada pela comparação entre safras. Os anos de " +
    "La Niña de 2015 e 2021 reduziram a precipitação anual para 1.197 e 981 mm, " +
    "respectivamente, valores 17% e 32% abaixo da média histórica (1.436 mm). Em " +
    "contrapartida, os anos neutros ou de El Niño (2016, 2020, 2022) apresentaram " +
    "precipitações acima da média e déficits hídricos inferiores a 300 mm, contribuindo " +
    "para as maiores produtividades do período. Essa relação reforça a importância da " +
    "previsão climática sazonal (outlook ENSO) como insumo complementar aos modelos " +
    "preditivos de produtividade, especialmente para antecipação de safras deficitárias " +
    "com horizonte de 3 a 6 meses (SIVAKUMAR; MOTHA, 2007)."
  ),
  fig("fig13a_balanco_hidrico.png", 150, 97),
  legenda("14a",
    "Componentes do balanço hídrico anual médio em Goiás (2014–2024). " +
    "PET calculada por Hargreaves-Samani (FAO-56). Fonte: elaborado pelo autor."),
  fig("fig13b_precipitacao_deficit.png", 150, 117),
  legenda("14b",
    "Relação entre precipitação total anual e déficit hídrico. " +
    "Escala de cor indica produtividade de soja (kg ha⁻¹). Fonte: elaborado pelo autor."),
  fig("fig14_pet_temperatura.png", 150, 70),
  legenda(15,
    "PET anual média (barras, eixo esquerdo) calculada por Hargreaves-Samani e " +
    "temperatura média anual (linha, eixo direito). Goiás, 2014–2025. " +
    "Fonte: elaborado pelo autor."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.11 DISTRIBUIÇÃO ESPACIAL
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.11 Distribuição Espacial da Produtividade por Município e Safra"),
  para(
    "A Figura 16 apresenta o mapa de calor da produtividade média por município e por safra, " +
    "identificando padrões espaciais e temporais. Municípios do Sudoeste (Rio Verde, Mineiros, " +
    "Jataí) situam-se consistentemente no quartil superior de produtividade, enquanto " +
    "municípios do Norte (Campos Belos, Alto Paraíso de Goiás) apresentam valores " +
    "sistematicamente inferiores. Os padrões espaciais são consistentes com a distribuição " +
    "de solos de alta aptidão agrícola (Latossolos Vermelhos) e com a maior pluviosidade " +
    "registrada no Sudoeste e Leste do Estado (EMBRAPA, 2022). " +
    "As colunas de 2015 e 2021 apresentam tons mais claros de forma generalizada, " +
    "confirmando o efeito de La Niña sobre a agricultura goiana."
  ),
  fig("fig15_heatmap_municipios.png", 155, 145),
  legenda(16,
    "Mapa de calor da produtividade de soja (kg ha⁻¹) por município e por safra. " +
    "Goiás, 2014–2025. Municípios ordenados por produtividade na safra 2024/2025. " +
    "Fonte: CONAB/INMET (2024)."),
);

// ══════════════════════════════════════════════════════════════════════════════
// 4.12 DISCUSSÃO INTEGRADA
// ══════════════════════════════════════════════════════════════════════════════
$(
  h2("5.12 Discussão Integrada dos Resultados"),

  h3("5.12.1 Adequação dos Modelos ao Problema"),
  para(
    "O Random Forest emergiu como o modelo de melhor desempenho (R² teste = 0,562; " +
    "RMSE = 286,8 kg ha⁻¹), com vantagem estatisticamente significativa sobre o modelo " +
    "linear (DM: p < 0,001) e sobre o MLP (DM: p = 0,024). Esse resultado confirma a " +
    "hipótese central: as relações entre variáveis climáticas e produtividade de soja no " +
    "Cerrado goiano são fundamentalmente não lineares e interativas. Alinha-se com Jeong " +
    "et al. (2016), que demonstraram que Random Forests superam modelos lineares em até 40% " +
    "no RMSE para soja nos EUA, e com Folberth et al. (2019), que reportaram ganhos de 25–35% " +
    "em R² ao usar ensemble methods para culturas tropicais."
  ),
  para(
    "A ausência de diferença significativa entre RF e XGBoost (DM: p = 0,117) indica " +
    "capacidade representacional equivalente para o problema. O maior gap treino-teste no " +
    "XGBoost (0,933 vs 0,540) em relação ao RF (0,881 vs 0,562) confirma maior tendência " +
    "ao sobreajuste, característica consistente com a propriedade de variance reduction do " +
    "bagging (BREIMAN, 2001). Para escalonamento do sistema para outros estados ou períodos, " +
    "a maior estabilidade do RF favorece sua adoção como modelo principal."
  ),
  para(
    "Os valores de R² entre 0,46 e 0,56 estão dentro do intervalo reportado na literatura " +
    "para modelos climáticos de produtividade de soja. Jeong et al. (2016) obtiveram " +
    "desempenho comparável com Random Forest para previsão de produtividade de culturas em " +
    "escala regional; Folberth et al. (2019) demonstraram que algoritmos de aprendizado de " +
    "máquina superam modelos de processos na estimativa de produtividade agrícola. " +
    "Lobell et al. (2011) observaram que modelos exclusivamente " +
    "climáticos raramente superam R² de 0,65 em culturas anuais de sequeiro em escala " +
    "regional, pois a variância residual é explicada por fatores não climáticos como " +
    "genótipos, manejo, qualidade do solo e insumos. Portanto, o desempenho obtido pelo " +
    "SojaPredict GO é compatível com o estado da arte para este tipo de abordagem."
  ),

  h3("5.12.2 Papel das Variáveis Climáticas e do Balanço Hídrico"),
  para(
    "A análise de importância revelou que variáveis de balanço hídrico (ETR, índice de " +
    "aridez, razão ETR/PET e déficit hídrico) concentram 45,7% da importância MDI. " +
    "A proeminência da ETR é fisicamente fundamentada: integra simultaneamente " +
    "disponibilidade de energia e de água, sendo o indicador mais direto do fluxo hídrico " +
    "pela planta (DOORENBOS; KASSAM, 1979). A soja é altamente sensível ao déficit hídrico " +
    "nos estádios R1-R2 (florescimento) e R5-R6 (enchimento de grãos), com reduções de " +
    "40–60% na produtividade quando o potencial hídrico foliar cai abaixo de −1,5 MPa " +
    "(SINCLAIR; RUFTY, 2012). A tendência de aumento da temperatura média observada na série " +
    "(23,47°C em 2014 → 23,72°C em 2024) é consistente com as projeções do IPCC (2022) " +
    "para o Cerrado, levantando preocupações sobre a sustentabilidade da produção em " +
    "cenários de aquecimento de 1,5–2,0°C."
  ),

  h3("5.12.3 Implicações da Multicolinearidade"),
  para(
    "A multicolinearidade estrutural entre as variáveis (VIF > 999 em 11 de 14 preditores) " +
    "é consequência inevitável do design do balanço hídrico: precipitação, ETR, déficit, " +
    "PET e índices derivados formam uma cadeia de dependência matemática. Para a regressão " +
    "linear (T1), isso compromete a inferência sobre coeficientes individuais, mas não " +
    "necessariamente a capacidade preditiva global: o R² de 0,46 comprova que mesmo com " +
    "multicolinearidade severa, o modelo produz predições razoáveis. Para RF e XGBoost, " +
    "a multicolinearidade é irrelevante para a performance preditiva, e a inclusão de " +
    "variáveis redundantes pode até melhorar a robustez das árvores ao fornecer múltiplos " +
    "caminhos para a mesma informação (KUHN; JOHNSON, 2013)."
  ),

  h3("5.12.4 Limitações do Estudo"),
  para(
    "As principais limitações a considerar são: (i) dados de produtividade são médias " +
    "municipais (CONAB/IBGE), ocultando variabilidade intra-municipal de solo, manejo e " +
    "genótipos; (ii) variáveis climáticas obtidas de estações INMET com raio de influência " +
    "de até 50 km, podendo subestimar a variabilidade espacial da precipitação; " +
    "(iii) ausência de variáveis socioeconômicas (preço da soja, crédito rural, adoção " +
    "tecnológica) e pedológicas (textura, CTC, matéria orgânica), que explicam parcela " +
    "relevante da variância residual; e (iv) período de 12 anos limitando a representação " +
    "estatística de eventos climáticos extremos de baixa frequência."
  ),

  h3("5.12.5 Perspectivas de Pesquisa"),
  para(
    "Os resultados abrem perspectivas para: (i) incorporação de índices de vegetação " +
    "sazonais (NDVI, Sentinel-2) e dados de solo do mapa pedológico EMBRAPA como preditores " +
    "adicionais; (ii) aplicação de SHAP (SHapley Additive exPlanations) para quantificação " +
    "das contribuições não lineares e interações de variáveis no Random Forest; " +
    "(iii) extensão para o MATOPIBA (Maranhão, Tocantins, Piauí, Bahia) e outros estados " +
    "produtores; (iv) avaliação em cenários futuros de mudança climática com downscaling " +
    "de modelos do CMIP6; e (v) integração do SojaPredict GO com APIs de dados climáticos " +
    "em tempo real para operacionalização como ferramenta de apoio à decisão, com potencial " +
    "de impacto direto para cooperativas agrícolas, tradings e órgãos de planejamento " +
    "agropecuário em Goiás."
  ),
  para(
    "Do ponto de vista da política pública e do seguro agrícola, modelos de previsão de " +
    "produtividade baseados em variáveis climáticas de rotina como os desenvolvidos neste " +
    "estudo oferecem vantagem operacional relevante: os dados de entrada (temperatura máxima, " +
    "mínima e precipitação) são coletados continuamente pelo INMET e disponibilizados " +
    "gratuitamente, permitindo atualização em tempo real das projeções de safra. A CONAB " +
    "e a Secretaria de Agricultura de Goiás poderiam integrar tais modelos em suas rotinas " +
    "de levantamento de safra, reduzindo o intervalo entre coleta de dados climáticos e " +
    "publicação de estimativas de produção. A precisão de MAPE = 6,88% obtida pelo Random " +
    "Forest representa erro médio de aproximadamente 225 kg ha⁻¹ (3,75 sacas ha⁻¹), " +
    "margem considerada aceitável para fins de planejamento setorial e acionamento de " +
    "mecanismos de seguro rural."
  ),

  para(
    "O sistema SojaPredict GO, desenvolvido como plataforma web Flask/Python com interface " +
    "de usuário intuitiva, demonstrou viabilidade técnica para implementação operacional. " +
    "A capacidade de predizer a produtividade com MAPE de 6,88% a partir de variáveis " +
    "climáticas de baixo custo de aquisição (temperatura e precipitação) representa um " +
    "recurso valioso para o planejamento setorial. Futuras versões do sistema poderão " +
    "incorporar incerteza de predição (intervalos de confiança por bootstrap do RF), " +
    "análise de cenários climáticos e visualização geoespacial, ampliando " +
    "sua aplicabilidade prática."
  ),
);

// ══════════════════════════════════════════════════════════════════════════════
// DOCUMENTO
// ══════════════════════════════════════════════════════════════════════════════
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: SZ } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: FONT, allCaps: true },
        paragraph: { spacing: { before: 480, after: 240, line: 360 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: FONT },
        paragraph: { spacing: { before: 360, after: 180, line: 360 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, italics: true, font: FONT },
        paragraph: { spacing: { before: 240, after: 120, line: 360 }, outlineLevel: 2 } },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },   // A4
        margin: { top: 1701, right: 1134, bottom: 1134, left: 1701 }, // ABNT: sup/esq=3cm, inf/dir=2cm
      },
    },
    headers: {
      default: new Header({
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          spacing: { after: 0 },
          children: [new TextRun({ text: "SojaPredict GO: Resultados e Discussão",
                                   font: FONT, size: 18, italics: true })],
        })],
      }),
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          spacing: { after: 0 },
          children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })],
        })],
      }),
    },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  const out = path.join(OUTDIR, "Cap4_Resultados_Discussao.docx");
  fs.writeFileSync(out, buf);
  console.log(`\nDOCX salvo: ${out}`);
  console.log(`Tamanho: ${(buf.length / 1024).toFixed(0)} KB`);
}).catch(err => {
  console.error("Erro:", err);
  process.exit(1);
});
