/**
 * Gera o capítulo "6. Conclusão" da dissertação SojaPredict GO.
 * ABNT NBR 14724:2011
 * Execução: NODE_PATH="C:/Users/gabri/AppData/Roaming/npm/node_modules" node scripts/gerar_conclusao.js
 */
require("module").Module._initPaths && require("module").Module._initPaths();
try { require("docx"); } catch(e) {
  require("module").Module.globalPaths.push("C:/Users/gabri/AppData/Roaming/npm/node_modules");
}
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel,
} = require("docx");
const fs   = require("fs");
const path = require("path");

const OUTDIR = path.join(__dirname, "..", "dissertacao");
if (!fs.existsSync(OUTDIR)) fs.mkdirSync(OUTDIR);

const FONT = "Times New Roman";
const SZ   = 24;

const T = (text, opts) => new TextRun({ text, font: FONT, size: SZ, ...opts });
const pJ = (text, opts) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { line: 360, after: 200 },
  indent: { firstLine: 709 },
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

const children = [];
const $ = (...items) => items.forEach(i => children.push(i));

// ══════════════════════════════════════════════════════════════════════════════
// 6. CONCLUSÃO
// ══════════════════════════════════════════════════════════════════════════════
$(
  h1("6 CONCLUSÃO"),

  pJ(
    "O presente estudo desenvolveu e comparou quatro modelos de aprendizado de máquina para " +
    "previsão da produtividade de soja no estado de Goiás, utilizando variáveis climáticas e " +
    "componentes do balanço hídrico de Thornthwaite-Mather como preditores. Com base nos " +
    "resultados obtidos ao longo das análises descritas nos capítulos anteriores, as seguintes " +
    "conclusões são apresentadas."
  ),

  h2("6.1 Desempenho dos Modelos Preditivos"),

  pJ(
    "O Random Forest (T2) demonstrou o melhor desempenho preditivo entre os quatro modelos " +
    "avaliados, obtendo R² = 0,562, RMSE = 286,8 kg ha⁻¹ e MAPE = 6,88% no conjunto de teste " +
    "independente. O XGBoost (T3) apresentou desempenho ligeiramente inferior no teste " +
    "(R² = 0,540), embora com maior ajuste no treinamento (R² = 0,933), evidenciando tendência " +
    "ao sobreajuste não completamente controlada pela regularização. A Regressão Linear " +
    "Múltipla (T1) e o MLP (T4) apresentaram desempenhos equivalentes entre si " +
    "(R² de teste em torno de 0,45–0,46), confirmando que modelos lineares e redes neurais " +
    "com poucos dados não capturam adequadamente as relações não lineares entre clima e " +
    "produtividade no Cerrado goiano."
  ),

  pJ(
    "O Teste de Diebold-Mariano, aplicado com estimador HAC de Newey-West, forneceu evidência " +
    "estatística robusta da superioridade do Random Forest sobre o modelo linear (p < 0,001) e " +
    "sobre o MLP (p = 0,024). O XGBoost também superou significativamente o modelo linear " +
    "(p = 0,003). Não foi identificada diferença significativa entre RF e XGBoost (p = 0,117), " +
    "indicando capacidade preditiva equivalente dos dois métodos ensemble. Esses resultados " +
    "confirmam a hipótese central do estudo de que algoritmos baseados em árvores de decisão " +
    "são mais adequados que modelos lineares e redes neurais para conjuntos de dados tabulares " +
    "de tamanho moderado com relações não lineares entre preditores climáticos e produtividade."
  ),

  pJ(
    "A ANOVA one-way no contexto do DIC não identificou diferença significativa entre os quatro " +
    "modelos ao nível de 5% (F = 2,44; p = 0,080). Esse resultado é coerente com o pequeno " +
    "número de repetições por tratamento (n = 10 dobras de validação cruzada) e com as " +
    "diferenças de magnitude relativamente pequenas entre os modelos. O teste mais poderoso " +
    "de Diebold-Mariano, que utiliza toda a distribuição de erros (n = 660 por modelo), " +
    "revelou diferenças que a ANOVA não detectou, reforçando a importância de combinar " +
    "múltiplos testes estatísticos na comparação formal de algoritmos."
  ),

  h2("6.2 Determinantes Climáticos da Produtividade"),

  pJ(
    "A análise de importância das variáveis revelou que os componentes do balanço hídrico " +
    "concentram a maior parte do poder preditivo dos modelos ensemble. A evapotranspiração " +
    "real anual (ETR) emergiu como a variável mais importante (MDI = 14,45%; Gain = 24,38%), " +
    "seguida pela precipitação total (11,95%; 15,73%) e pelo índice de aridez (10,91%). " +
    "Conjuntamente, as variáveis de balanço hídrico (ETR, índice de aridez, razão ETR/PET e " +
    "déficit hídrico) concentram 45,7% da importância MDI no Random Forest."
  ),

  pJ(
    "Esse padrão é fisicamente coerente: a ETR integra simultaneamente a demanda evapotranspirativa " +
    "(função da temperatura e da radiação solar) e a disponibilidade de água no solo (função da " +
    "precipitação e da capacidade de armazenamento), constituindo o indicador mais direto do " +
    "fluxo hídrico pela planta e, consequentemente, da fotossíntese líquida e do acúmulo de " +
    "biomassa nos grãos. A importância secundária da temperatura máxima (ΔR² = 0,072 pela " +
    "importância por permutação) reflete o papel do estresse térmico sobre o florescimento e " +
    "o enchimento de grãos, especialmente nos municípios do Norte e Centro de Goiás, onde as " +
    "temperaturas máximas frequentemente excedem 33°C durante o período reprodutivo da cultura."
  ),

  pJ(
    "A análise do balanço hídrico evidenciou o efeito marcante de eventos La Niña sobre a " +
    "produtividade goiana: em 2015 e 2021, déficits hídricos de 621 e 797 mm, respectivamente, " +
    "resultaram nas menores produtividades do período (2.683 e 2.816 kg ha⁻¹). A razão ETR/PET " +
    "média de 0,814 indica que, em condições normais, as regiões produtoras atendem 81,4% da " +
    "demanda evapotranspirativa da soja, valor que cai para 0,572 em anos de La Niña intensa."
  ),

  h2("6.3 Adequação do Sistema SojaPredict GO"),

  pJ(
    "O sistema SojaPredict GO, desenvolvido como aplicação web Python/Flask com interface " +
    "intuitiva para entrada de variáveis climáticas e retorno das predições de produtividade, " +
    "demonstrou viabilidade técnica e operacional. A precisão de MAPE = 6,88% obtida pelo " +
    "Random Forest representa erro médio de aproximadamente 225 kg ha⁻¹ (3,75 sacas ha⁻¹), " +
    "margem considerada aceitável para fins de planejamento setorial, estimativas pré-safra e " +
    "acionamento de mecanismos de seguro rural agrícola."
  ),

  pJ(
    "A dependência exclusiva de variáveis climáticas de rotina, coletadas continuamente pelo " +
    "INMET e disponibilizadas gratuitamente, constitui vantagem operacional relevante: permite " +
    "a geração de estimativas de produtividade em tempo real à medida que os dados climáticos " +
    "são atualizados, sem a necessidade de levantamentos de campo onerosos. O sistema representa, " +
    "portanto, uma ferramenta de baixo custo e alta aplicabilidade para cooperativas agrícolas, " +
    "tradings, órgãos de planejamento e seguradoras rurais que atuam em Goiás."
  ),

  h2("6.4 Limitações e Perspectivas Futuras"),

  pJ(
    "As principais limitações identificadas neste estudo são: (i) os dados de produtividade " +
    "municipal (CONAB/IBGE) representam médias regionais que ocultam a variabilidade " +
    "intra-municipal associada a diferenças de solo, variedade e manejo; (ii) a ausência de " +
    "variáveis pedológicas e socioeconômicas limita a explicação da variância residual " +
    "(R² máximo de 0,56); (iii) o período de 12 anos (2014–2025) é relativamente curto para " +
    "representação estatística de eventos climáticos extremos de baixa frequência; e " +
    "(iv) a multicolinearidade estrutural entre as variáveis do balanço hídrico (VIF > 999 em " +
    "11 de 14 preditores) limita a interpretabilidade dos coeficientes da Regressão Linear, " +
    "embora não comprometa a capacidade preditiva dos modelos ensemble."
  ),

  pJ(
    "Como perspectivas para trabalhos futuros, recomenda-se: (i) incorporar índices de " +
    "vegetação sazonais (NDVI, EVI via Sentinel-2) e dados de textura de solo do mapa " +
    "pedológico da EMBRAPA como preditores adicionais; (ii) aplicar SHAP (SHapley Additive " +
    "exPlanations) para explicabilidade local das predições; (iii) estender a abordagem ao " +
    "MATOPIBA e a outros estados produtores do Centro-Oeste e Sul do Brasil; " +
    "(iv) avaliar o desempenho dos modelos em cenários futuros de mudança climática com " +
    "dados de downscaling dos modelos CMIP6; (v) implementar predição por intervalos de " +
    "confiança via bootstrap do Random Forest para quantificação da incerteza; e " +
    "(vi) desenvolver módulo de previsão sazonal integrado a produtos de previsão climática " +
    "de longo prazo, com horizonte de 3 a 6 meses, ampliando o valor estratégico do " +
    "sistema SojaPredict GO para o agronegócio goiano."
  ),

  pJ(
    "Em síntese, este trabalho demonstrou que o Random Forest, alimentado por variáveis " +
    "climáticas e de balanço hídrico de baixo custo de aquisição, é uma ferramenta " +
    "eficaz e estatisticamente superior ao modelo linear e ao MLP para previsão da " +
    "produtividade de soja em Goiás. O balanço hídrico integrado, e não apenas a precipitação " +
    "isolada, é o principal determinante climático da produtividade, e o sistema SojaPredict GO " +
    "representa contribuição concreta para o desenvolvimento de ferramentas de inteligência " +
    "agrícola aplicadas ao Cerrado brasileiro."
  ),
);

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
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1701, right: 1134, bottom: 1134, left: 1701 },
      },
    },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  const out = path.join(OUTDIR, "conclusao.docx");
  fs.writeFileSync(out, buf);
  console.log(`\nDOCX salvo: ${out}`);
  console.log(`Tamanho: ${(buf.length / 1024).toFixed(0)} KB`);
}).catch(err => {
  console.error("Erro:", err);
  process.exit(1);
});
