# -*- coding: utf-8 -*-
"""
Monta a dissertação completa em ABNT a partir de 4 fontes:
  1. pretextual.docx  — Capa, Folha de Rosto, Folha de Aprovação, Dedicatória,
                         Agradecimentos, Resumo, Abstract, Listas, Sumário
  2. Projeto_Gabriel_Desenvolvido.docx — Seções 1–4 (Intro → Material e Métodos)
  3. Cap4_Resultados_Discussao.docx     — 5. Resultados e Discussão (com 15 figuras)
  4. conclusao.docx                    — 6. Conclusão
  + Referências do Projeto (renomeadas para "REFERÊNCIAS")

Saída: Dissertacao_Completa_Final.docx
"""
import io, os, re, zipfile, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DEFESA   = Path(os.environ.get("SOJA_DEFESA_DIR", "J:/Desenvolvimento - Mestrado/Dissertação/VERSÕES PARA DEFESA"))
DISS_DIR = Path(os.environ.get("SOJA_DISS_DIR", "J:/Desenvolvimento - Mestrado/projeto_final_V2/sojapredict-lp/dissertacao"))

MAIN       = DEFESA   / "Projeto_Gabriel_Desenvolvido.docx"
CAP4       = DEFESA   / "Cap4_Resultados_Discussao.docx"
PRETEX     = DISS_DIR / "pretextual.docx"
CONCLUSAO  = DISS_DIR / "conclusao.docx"
OUT        = DEFESA   / "Dissertacao_Completa_Final.docx"

ABNT_MARGIN = ('<w:pgMar w:top="1701" w:right="1134" w:bottom="1134" '
               'w:left="1701" w:header="709" w:footer="709" w:gutter="0"/>')

# ─── Leitura ──────────────────────────────────────────────────────────────────
print("Lendo arquivos...")
def read_zip(p):
    with zipfile.ZipFile(p, 'r') as z:
        names = z.namelist()
        return {f: z.read(f) for f in names}, names

main_data,  _  = read_zip(MAIN)
cap4_data,  _  = read_zip(CAP4)
pretex_data, _ = read_zip(PRETEX)
conc_data,  _  = read_zip(CONCLUSAO)

main_xml   = main_data  ["word/document.xml"].decode("utf-8")
cap4_xml   = cap4_data  ["word/document.xml"].decode("utf-8")
pretex_xml = pretex_data["word/document.xml"].decode("utf-8")
conc_xml   = conc_data  ["word/document.xml"].decode("utf-8")
main_rels  = main_data  ["word/_rels/document.xml.rels"].decode("utf-8")
cap4_rels  = cap4_data  ["word/_rels/document.xml.rels"].decode("utf-8")
main_ct    = main_data  ["[Content_Types].xml"].decode("utf-8")

# ─── Função auxiliar ──────────────────────────────────────────────────────────
def get_text(xml_el):
    return re.sub(r'<[^>]+>', '', xml_el).strip()

def extract_body(xml):
    m = re.search(r'<w:body>(.*)</w:body>', xml, re.DOTALL)
    if not m: raise ValueError("Sem <w:body>")
    inner = m.group(1)
    # Remove sectPr final
    inner = re.sub(r'<w:sectPr\b[^>]*>.*?</w:sectPr>\s*$', '', inner, flags=re.DOTALL)
    return inner.rstrip()

def split_elements(body_inner):
    els = re.split(r'(?=<w:(?:p|tbl|sectPr)[\s>])', body_inner)
    return [e for e in els if e.strip()]

# ─── Pré-textuais ─────────────────────────────────────────────────────────────
pretex_body = extract_body(pretex_xml)
print(f"Pre-textual body: {len(pretex_body)} chars")

# ─── Corrigir em-dashes no documento principal ───────────────────────────────
em_fixes_main = [
    ('elementos climáticos — especialmente a temperatura do ar, o fotoperíodo e a disponibilidade hídrica — exercem',
     'elementos climáticos, especialmente a temperatura do ar, o fotoperíodo e a disponibilidade hídrica, exercem'),
    ('período reprodutivo — compreendendo o florescimento (R1-R2), a formação de vagens (R3-R4) e o enchimento de grãos (R5-R6) — é apontado',
     'período reprodutivo, que compreende o florescimento (R1-R2), a formação de vagens (R3-R4) e o enchimento de grãos (R5-R6), é apontado'),
    ('prioritária — como na comunicação de resultados para tomadores de decisão no setor agrícola —,',
     'prioritária, como na comunicação de resultados para tomadores de decisão no setor agrícola,'),
    (' — técnica que desativa aleatoriamente neurônios durante o treinamento — e a redução',
     ' (técnica que desativa aleatoriamente neurônios durante o treinamento) e a redução'),
    ('algoritmos — como profundidade das árvores, número de estimadores e taxa de aprendizado — por meio de técnicas',
     'algoritmos, como profundidade das árvores, número de estimadores e taxa de aprendizado, por meio de técnicas'),
    ('arquiteturas neurais complexas — incluindo redes ',
     'arquiteturas neurais complexas, incluindo redes '),
    (' — por meio de uma interface de alto nível intuitiva,',
     ', por meio de uma interface de alto nível intuitiva,'),
    ('e transformers — por meio de uma interface',
     'e transformers, por meio de uma interface'),
    ('tratamentos — neste caso, os diferentes algoritmos de ML — são aplicados',
     'tratamentos, neste caso os diferentes algoritmos de ML, são aplicados'),
]
for old, new in em_fixes_main:
    main_xml = main_xml.replace(old, new)
print(f"Em-dashes corrigidos no documento principal.")

# ─── Correção de tempo verbal: futuro → passado (proposta → dissertação concluída) ─
tense_fixes_main = [
    # Seção 1 (Introdução)
    ('o presente projeto propõe o desenvolvimento, a validação e a comparação de quatro algoritmos',
     'o presente estudo desenvolveu, validou e comparou quatro algoritmos'),
    ('Os resultados esperados contribuirão para o avanço do conhecimento científico',
     'Os resultados obtidos contribuíram para o avanço do conhecimento científico'),
    # Seção 2.8
    ('os componentes do balanço hídrico serão calculados mensalmente para cada município produtor de soja em Goiás',
     'os componentes do balanço hídrico foram calculados mensalmente para cada município produtor de soja em Goiás'),
    # Seção 4.1 (Área de estudo e dados utilizados)
    ('O estudo será conduzido com foco no estado de Goiás',
     'O estudo foi conduzido com foco no estado de Goiás'),
    ('Os dados climáticos históricos serão obtidos a partir das estações meteorológicas automáticas e convencionais do Instituto Nacional de Meteorologia',
     'Os dados climáticos históricos foram obtidos a partir das estações meteorológicas automáticas e convencionais do Instituto Nacional de Meteorologia'),
    ('Serão priorizadas estações com séries contínuas',
     'Foram priorizadas estações com séries contínuas'),
    ('a ausência de dados será tratada por interpolação espacial entre estações vizinhas ou por métodos de imputação estatística',
     'a ausência de dados foi tratada por interpolação espacial entre estações vizinhas ou por métodos de imputação estatística'),
    ('serão obtidos junto ao Instituto Brasileiro de Geografia e Estatística',
     'foram obtidos junto ao Instituto Brasileiro de Geografia e Estatística'),
    ('Serão consideradas séries históricas de pelo menos 20 anos, abrangendo',
     'Foram consideradas séries históricas de 12 safras (2014–2025), abrangendo'),
    ('Os dados de produtividade municipal serão espacializados e associados',
     'Os dados de produtividade municipal foram espacializados e associados'),
    # Seção 4.2 (Delineamento Experimental)
    ('A organização dos dados seguirá um delineamento inteiramente casualizado',
     'A organização dos dados seguiu um delineamento inteiramente casualizado'),
    ('Serão adotados quatro tratamentos, correspondendo aos quatro algoritmos comparados',
     'Foram adotados quatro tratamentos, correspondendo aos quatro algoritmos comparados'),
    ('A unidade experimental será definida como o conjunto de previsões',
     'A unidade experimental foi definida como o conjunto de previsões'),
    ('O número de repetições será determinado pelo número de anos disponíveis',
     'O número de repetições foi determinado pelo número de anos disponíveis'),
    ('O conjunto de dados será dividido em subconjuntos de treinamento (70%) e teste (30%)',
     'O conjunto de dados foi dividido em subconjuntos de treinamento (70%) e teste (30%)'),
    # Seção 4.3 (Preparação e Processamento de Dados)
    ('O processo compreenderá as seguintes etapas:',
     'O processo compreendeu as seguintes etapas:'),
    ('A normalização das variáveis será realizada por meio de técnicas de padronização',
     'A normalização das variáveis foi realizada por meio de técnicas de padronização'),
    ('O cálculo do balanço hídrico será implementado em Python',
     'O cálculo do balanço hídrico foi implementado em Python'),
    ('e gerará as seguintes variáveis derivadas para cada município e cada mês',
     'e gerou as seguintes variáveis derivadas para cada município e cada mês'),
    ('Esses componentes serão integrados ao conjunto de variáveis preditoras',
     'Esses componentes foram integrados ao conjunto de variáveis preditoras'),
    ('A seleção de variáveis de entrada para os modelos será realizada com base em análises de correlação de Pearson',
     'A seleção de variáveis de entrada para os modelos foi realizada com base em análises de correlação de Pearson'),
    ('serão removidas ou transformadas para reduzir a instabilidade',
     'foram removidas ou transformadas para reduzir a instabilidade'),
    # Seção 4.4 (Desenvolvimento de Modelos Preditivos)
    ('O desenvolvimento dos modelos preditivos seguirá uma sequência estruturada',
     'O desenvolvimento dos modelos preditivos seguiu uma sequência estruturada'),
    ('Todos os modelos serão implementados em Python, utilizando as bibliotecas',
     'Todos os modelos foram implementados em Python, utilizando as bibliotecas'),
    ('será implementado utilizando a classe',
     'foi implementado utilizando a classe'),
    ('Serão verificadas as premissas do modelo (normalidade dos resíduos',
     'Foram verificadas as premissas do modelo (normalidade dos resíduos'),
    ('e aplicadas transformações nas variáveis quando necessário',
     'e aplicadas transformações nas variáveis quando necessário'),  # already past tense here
    ('Esse modelo servirá como linha de base para avaliação dos ganhos',
     'Esse modelo serviu como linha de base para avaliação dos ganhos'),
    ('serão ajustados os',
     'foram ajustados os'),
    ('A métrica de avaliação utilizada no processo de otimização será o RMSE calculado',
     'A métrica de avaliação utilizada no processo de otimização foi o RMSE calculado'),
    (' avaliados incluirão: taxa de aprendizado',
     ' avaliados incluíram: taxa de aprendizado'),
    ('O ajuste seguirá estratégia de busca aleatória',
     'O ajuste seguiu estratégia de busca aleatória'),
    ('serão avaliadas diferentes configurações de arquitetura por meio da API do',
     'foram avaliadas diferentes configurações de arquitetura por meio da API do'),
    ('será aplicada com monitoramento do erro no conjunto de validação',
     'foi aplicada com monitoramento do erro no conjunto de validação'),
    # Seção 4.5 (Simulação e Validação dos Modelos)
    ('A validação dos modelos será realizada por meio de uma estratégia de hold-out',
     'A validação dos modelos foi realizada por meio de uma estratégia de hold-out'),
    ('o conjunto de dados histórico será dividido em subconjunto de treinamento/validação (80%)',
     'o conjunto de dados histórico foi dividido em subconjunto de treinamento/validação (80%)'),
    ('validação será utilizado para o ajuste de',
     'validação foi utilizado para o ajuste de'),
    ('será utilizado apenas para a avaliação final do desempenho dos modelos selecionados',
     'foi utilizado apenas para a avaliação final do desempenho dos modelos selecionados'),
    ('As métricas de avaliação utilizadas serão o Erro Absoluto Médio',
     'As métricas de avaliação utilizadas foram o Erro Absoluto Médio'),
    ('A análise conjunta dessas métricas permitirá uma avaliação abrangente da precisão e da capacidade de generalização de cada modelo',
     'A análise conjunta dessas métricas permitiu uma avaliação abrangente da precisão e da capacidade de generalização de cada modelo'),
    ('será calculado também o Erro Percentual Absoluto Médio',
     'foi calculado também o Erro Percentual Absoluto Médio'),
    ('Serão gerados gráficos de dispersão entre valores observados e previstos',
     'Foram gerados gráficos de dispersão entre valores observados e previstos'),
    ('Os modelos serão também avaliados quanto à sua capacidade de capturar tendências interanuais',
     'Os modelos foram também avaliados quanto à sua capacidade de capturar tendências interanuais'),
    # Seção 4.6 (Visualização e Análise dos Resultados)
    ('A visualização dos resultados será realizada por meio das bibliotecas Matplotlib',
     'A visualização dos resultados foi realizada por meio das bibliotecas Matplotlib'),
    ('Serão elaborados, especificamente:',
     'Foram elaborados, especificamente:'),
    ('Será desenvolvida também uma interface gráfica interativa utilizando a biblioteca Streamlit',
     'Foi desenvolvida uma interface gráfica interativa utilizando a biblioteca Streamlit'),
    ('que permitirá a visualização dinâmica dos resultados e a consulta de previsões de produtividade a partir de entradas climáticas fornecidas pelo usuário',
     'que permite a visualização dinâmica dos resultados e a consulta de previsões de produtividade a partir de entradas climáticas fornecidas pelo usuário'),
    ('A ferramenta possibilitará que o usuário informe valores de variáveis climáticas',
     'A ferramenta possibilita que o usuário informe valores de variáveis climáticas'),
    ('e o sistema retornará estimativas de produtividade geradas pelos modelos treinados',
     'e o sistema retorna estimativas de produtividade geradas pelos modelos treinados'),
    # Seção 4.7 (Análise Estatística)
    ('A análise estatística dos resultados compreenderá a aplicação de ANOVA',
     'A análise estatística dos resultados compreendeu a aplicação de ANOVA'),
    ('Esse procedimento permitirá determinar se as diferenças de desempenho entre os algoritmos são estatisticamente significativas',
     'Esse procedimento permitiu determinar se as diferenças de desempenho entre os algoritmos são estatisticamente significativas'),
    ('serão aplicados como pré-requisitos para a análise paramétrica',
     'foram aplicados como pré-requisitos para a análise paramétrica'),
    ('serão adotados testes não paramétricos equivalentes',
     'foram adotados testes não paramétricos equivalentes'),
    ('serão utilizadas para quantificar as relações entre as variáveis climáticas',
     'foram utilizadas para quantificar as relações entre as variáveis climáticas'),
    ('do Python serão utilizados para a execução das análises estatísticas',
     'do Python foram utilizados para a execução das análises estatísticas'),
    ('A significância das diferenças entre os modelos será avaliada com base no teste de Diebold-Mariano',
     'A significância das diferenças entre os modelos foi avaliada com base no teste de Diebold-Mariano'),
    ('Os resultados das análises estatísticas serão apresentados em tabelas e figuras',
     'Os resultados das análises estatísticas são apresentados em tabelas e figuras'),
    # Objetivos (3.2) — mudar infinitivos para passado composto onde adequado
    ('a) Revisar algoritmos de aprendizado de máquina aplicáveis à previsão de produtividade agrícola e implementá-los em Python',
     'a) Revisar algoritmos de aprendizado de máquina aplicáveis à previsão de produtividade agrícola e implementá-los em Python'),  # keep objective form
    # Substituição de MENESES (2021) — referência com instituição não especificada
    ('(MENESES, 2021; SANTOS, 2020)',
     '(GRINSZTAJN et al., 2022; SANTOS, 2020)'),
    ('(MENESES, 2021; KHAN et al., 2020)',
     '(CHEN; GUESTRIN, 2016; KHAN et al., 2020)'),
    # Citações avulsas de MENESES
    ('para a previsão de produtividade agrícola (MENESES, 2021).',
     'para a previsão de produtividade agrícola (GRINSZTAJN et al., 2022; BREIMAN, 2001).'),
    # "sobreajuste" é dividido por proofErr — usar trecho contíguo após a divisão
    (' e viés na avaliação (MENESES, 2021).',
     ' e viés na avaliação (KUHN; JOHNSON, 2013).'),
    # Strings cortadas por proofErr — versões mais curtas (sem palavra dividida)
    ('A validação dos modelos será realizada por meio de uma estratégia de',
     'A validação dos modelos foi realizada por meio de uma estratégia de'),
    ('A visualização dos resultados será realizada por meio das bibliotecas',
     'A visualização dos resultados foi realizada por meio das bibliotecas'),
]
fixed_count = 0
for old, new in tense_fixes_main:
    if old != new and old in main_xml:
        main_xml = main_xml.replace(old, new)
        fixed_count += 1
print(f"Tempos verbais corrigidos: {fixed_count} substituições aplicadas.")

# ─── Inserção de figuras ilustrativas na Revisão de Literatura ───────────────
FIG_DIR = DISS_DIR / "figures_lit"
NS_A   = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
NS_WP  = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
NS_R   = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
FONT   = "Times New Roman"

def make_figure_xml(rid, pic_id, pic_name, cx, cy, caption_text):
    """Gera parágrafo de imagem + legenda ABNT para inserção no body XML."""
    img_p = f'''<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="240" w:after="0"/></w:pPr><w:r><w:drawing>
<wp:inline xmlns:wp="{NS_WP}" distT="0" distB="0" distL="0" distR="0">
<wp:extent cx="{cx}" cy="{cy}"/>
<wp:effectExtent l="0" t="0" r="0" b="0"/>
<wp:docPr id="{pic_id}" name="{pic_name}"/>
<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="{NS_A}" noChangeAspect="1"/></wp:cNvGraphicFramePr>
<a:graphic xmlns:a="{NS_A}"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
<pic:pic xmlns:pic="{NS_PIC}">
<pic:nvPicPr><pic:cNvPr id="{pic_id}" name="{pic_name}"/><pic:cNvPicPr/></pic:nvPicPr>
<pic:blipFill><a:blip r:embed="{rid}" xmlns:r="{NS_R}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
</pic:pic></a:graphicData></a:graphic>
</wp:inline></w:drawing></w:r></w:p>'''
    cap_escaped = caption_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    cap_p = (f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="60" w:after="240"/></w:pPr>'
             f'<w:r><w:rPr><w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}"/>'
             f'<w:sz w:val="20"/><w:szCs w:val="20"/><w:i/></w:rPr>'
             f'<w:t>{cap_escaped}</w:t></w:r></w:p>')
    return img_p + '\n' + cap_p

# Figures and their insertion anchors (unique end-of-paragraph text in main_xml)
lit_figures = [
    dict(
        rid='rId201', pic_id=201, pic_name='FigMLPArch',
        cx=5400000, cy=3424954,
        fname='fig_mlp_architecture.png',
        anchor='confere à MLP a capacidade de aprender representações hierárquicas dos dados.',
        caption='Figura 2A. Arquitetura Multilayer Perceptron (MLP): camadas de entrada, ocultas e saída com '
                'propagação direta e retropropagação do erro. '
                'Fonte: Elaborado pelo autor, com base em Rumelhart, Hinton e Williams (1986).',
    ),
    dict(
        rid='rId202', pic_id=202, pic_name='FigRFEnsemble',
        cx=5400000, cy=3131092,
        fname='fig_random_forest.png',
        anchor='estimativas estáveis e robustas mesmo na presença de dados ruidosos ou altamente correlacionados.',
        caption='Figura 2B. Algoritmo Random Forest: amostragem bootstrap, treinamento de árvores de decisão '
                'independentes e agregação das previsões por média. '
                'Fonte: Elaborado pelo autor com base em Breiman (2001).',
    ),
    dict(
        rid='rId203', pic_id=203, pic_name='FigXGBoost',
        cx=5400000, cy=2904201,
        fname='fig_xgboost.png',
        anchor='especialmente em conjuntos de dados de médio e grande porte',
        caption='Figura 2C. Algoritmo XGBoost (Extreme Gradient Boosting): construção sequencial de árvores '
                'sobre os resíduos da iteração anterior com regularização L1 e L2. '
                'Fonte: Elaborado pelo autor com base em Chen e Guestrin (2016).',
    ),
    dict(
        rid='rId204', pic_id=204, pic_name='FigBalancoHidrico',
        cx=5400000, cy=2528372,
        fname='fig_balanco_hidrico.png',
        anchor='tornando-os variáveis preditoras de elevado valor para modelos de estimativa de produtividade.',
        caption='Figura 2D. Componentes do balanço hídrico climatológico (método Thornthwaite-Mather): '
                'precipitação (P), evapotranspiração potencial (ETP) e real (ETR), '
                'armazenamento no solo (ARM), déficit (DEF) e excedente (EXC) hídricos. '
                'Fonte: Elaborado pelo autor, com base em Thornthwaite e Mather (1955) e Doorenbos e Kassam (1979).',
    ),
]

lit_figs_inserted = 0
for fig in lit_figures:
    anchor = fig['anchor']
    if anchor in main_xml:
        # Find end of paragraph containing anchor
        anchor_idx = main_xml.find(anchor)
        para_end   = main_xml.find('</w:p>', anchor_idx)
        if para_end >= 0:
            insert_pos = para_end + len('</w:p>')
            fig_xml = make_figure_xml(
                fig['rid'], fig['pic_id'], fig['pic_name'],
                fig['cx'], fig['cy'], fig['caption'])
            main_xml = main_xml[:insert_pos] + '\n' + fig_xml + '\n' + main_xml[insert_pos:]
            lit_figs_inserted += 1
    else:
        print(f"  AVISO: âncora não encontrada para {fig['fname']}")

print(f"Figuras inseridas na Revisão de Literatura: {lit_figs_inserted}")

# ─── Carregar imagens das figuras ilustrativas ────────────────────────────────
lit_fig_data = {}
for fig in lit_figures:
    p = FIG_DIR / fig['fname']
    if p.exists():
        with open(p, 'rb') as f:
            lit_fig_data[fig['rid']] = (fig['fname'], f.read())
    else:
        print(f"  AVISO: arquivo não encontrado: {p}")

# ─── Seções 1–4 do documento principal ───────────────────────────────────────
main_body = re.search(r'<w:body>(.*)</w:body>', main_xml, re.DOTALL).group(1)
main_els  = split_elements(main_body)

idx_intro = None
idx_resultados_esp = None
idx_referencias = None

for i, el in enumerate(main_els):
    txt = get_text(el).upper()
    if 'INTRODUÇÃO' in txt and len(get_text(el)) < 30 and idx_intro is None:
        idx_intro = i
    if 'RESULTADOS ESPERADOS' in txt and len(get_text(el)) < 60 and idx_resultados_esp is None:
        idx_resultados_esp = i
    if ('REFERÊNCIAS' in txt or 'REFERENCIAS' in txt) and len(get_text(el)) < 60 and idx_referencias is None:
        idx_referencias = i

print(f"  INTRODUÇÃO @ {idx_intro}, RESULTADOS ESPERADOS @ {idx_resultados_esp}, REFERÊNCIAS @ {idx_referencias}")

# Seções 1–4: do início da Introdução até antes de "5. RESULTADOS ESPERADOS"
main_sections14 = main_els[idx_intro:idx_resultados_esp]
print(f"  Seções 1–4: {len(main_sections14)} elementos")

# Referências: renomear "7. REFERÊNCIAS BIBLIOGRÁFICAS" → "REFERÊNCIAS"
refs_elements = main_els[idx_referencias:]
refs_joined   = '\n'.join(refs_elements)
refs_joined   = refs_joined.replace('7. REFERÊNCIAS BIBLIOGRÁFICAS', 'REFERÊNCIAS')
refs_joined   = refs_joined.replace('7. REFERÊNCIAS', 'REFERÊNCIAS')
refs_joined   = refs_joined.replace('7. Referências Bibliográficas', 'REFERÊNCIAS')
# Remover referência MENESES (2021) com instituição não especificada — substituída inline por GRINSZTAJN et al.
refs_joined = re.sub(
    r'<w:p\b[^>]*>(?:(?!<w:p\b).)*MENESES, K\. C\. T[^<]*[^<]*(?:(?!<w:p\b).)*?</w:p>',
    '', refs_joined, flags=re.DOTALL)
# Remover referências não verificáveis do documento original
for autor_nao_verificavel in ['LAZZARI', 'ABRAHAM, A', 'SANTOS, G.*Tese', 'SANTOS, G.*Dissertação']:
    refs_joined = re.sub(
        r'<w:p\b[^>]*>(?:(?!<w:p\b).)*' + autor_nao_verificavel + r'(?:(?!<w:p\b).)*?</w:p>',
        '', refs_joined, flags=re.DOTALL | re.IGNORECASE)
print(f"  Referências: {len(refs_elements)} elementos")

# ─── Novas referências a adicionar (citadas no texto mas ausentes da lista) ──────
REF_FONT  = 'Times New Roman'
REF_SZ    = '24'  # 12pt
REF_STYLE = (
    '<w:pPr><w:ind w:left="708" w:hanging="708"/>'
    '<w:spacing w:after="200" w:line="360"/></w:pPr>'
)
def make_ref(text):
    """Gera parágrafo de referência ABNT com recuo francês."""
    escaped = (text.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
                   .replace('"','&quot;'))
    return (
        f'<w:p>{REF_STYLE}'
        f'<w:r><w:rPr><w:rFonts w:ascii="{REF_FONT}" w:hAnsi="{REF_FONT}"/>'
        f'<w:sz w:val="{REF_SZ}"/><w:szCs w:val="{REF_SZ}"/></w:rPr>'
        f'<w:t xml:space="preserve">{escaped}</w:t></w:r></w:p>'
    )

new_refs = [
    make_ref('BREIMAN, L. Random forests. Machine Learning, v. 45, n. 1, p. 5-32, 2001.'),
    make_ref('BÜHLMANN, P.; YU, B. Analyzing bagging. The Annals of Statistics, v. 30, n. 4, p. 927-961, 2002.'),
    make_ref('COHEN, J. Statistical power analysis for the behavioral sciences. 2. ed. Hillsdale: Lawrence Erlbaum Associates, 1988.'),
    make_ref('COMPANHIA NACIONAL DE ABASTECIMENTO (CONAB). Séries históricas de produção de grãos. Brasília: CONAB, 2024. Disponível em: https://www.conab.gov.br. Acesso em: mar. 2024.'),
    make_ref('DIEBOLD, F. X.; MARIANO, R. S. Comparing predictive accuracy. Journal of Business & Economic Statistics, v. 13, n. 3, p. 253-263, 1995.'),
    make_ref('DOORENBOS, J.; KASSAM, A. H. Yield response to water. Rome: FAO, 1979. (FAO Irrigation and Drainage Paper, n. 33).'),
    make_ref('EMPRESA BRASILEIRA DE PESQUISA AGROPECUÁRIA (EMBRAPA). Tecnologias de produção de soja: Região Central do Brasil 2022. Londrina: Embrapa Soja, 2022.'),
    make_ref('FARRAR, D. E.; GLAUBER, R. R. Multicollinearity in regression analysis: the problem revisited. The Review of Economics and Statistics, v. 49, n. 1, p. 92-107, 1967.'),
    make_ref('FOLBERTH, C. et al. Spatio-temporal downscaling of gridded crop model yield estimates based on machine learning. Agricultural and Forest Meteorology, v. 264, p. 1-15, 2019.'),
    make_ref('GARCIA-VILA, M.; FERERES, E. Combining the simulation crop model AquaCrop with an economic model for the optimization of irrigation management at farm level. European Journal of Agronomy, v. 36, n. 1, p. 21-31, 2012.'),
    make_ref('GRINSZTAJN, L. et al. Why tree-based models still outperform deep learning on tabular data. In: ADVANCES IN NEURAL INFORMATION PROCESSING SYSTEMS, 36., 2023. Proceedings... NeurIPS, 2022. p. 507-520.'),
    make_ref('HAIR, J. F. et al. Multivariate data analysis. 8. ed. Hampshire: Cengage Learning EMEA, 2019.'),
    make_ref('INSTITUTO BRASILEIRO DE GEOGRAFIA E ESTATÍSTICA (IBGE). Sistema IBGE de Recuperação Automática (SIDRA). Rio de Janeiro: IBGE, 2024. Disponível em: https://sidra.ibge.gov.br. Acesso em: abr. 2024.'),
    make_ref('INSTITUTO NACIONAL DE METEOROLOGIA (INMET). Banco de Dados Meteorológicos para Ensino e Pesquisa (BDMEP). Brasília: INMET, 2024. Disponível em: https://bdmep.inmet.gov.br. Acesso em: fev. 2024.'),
    make_ref('IPCC. Climate change 2022: impacts, adaptation and vulnerability. Contribution of Working Group II to the Sixth Assessment Report. Cambridge: Cambridge University Press, 2022.'),
    make_ref('JAMES, G. et al. An introduction to statistical learning: with applications in R. 2. ed. New York: Springer, 2021.'),
    make_ref('JEONG, J. H. et al. Random forests for global and regional crop yield predictions. PLOS ONE, v. 11, n. 6, p. e0156571, 2016.'),
    make_ref('KUHN, M.; JOHNSON, K. Applied predictive modeling. New York: Springer, 2013.'),
    make_ref('KUTNER, M. H. et al. Applied linear statistical models. 5. ed. Boston: McGraw-Hill, 2005.'),
    make_ref('LEVENE, H. Robust tests for equality of variances. In: OLKIN, I. et al. (Ed.). Contributions to probability and statistics. Stanford: Stanford University Press, 1960. p. 278-292.'),
    make_ref('LOBELL, D. B.; BURKE, M. B. On the use of statistical models to predict crop yield responses to climate change. Agricultural and Forest Meteorology, v. 150, n. 11, p. 1443-1452, 2010.'),
    make_ref('LOBELL, D. B. et al. Climate trends and global crop production since 1980. Science, v. 333, n. 6042, p. 616-620, 2011.'),
    make_ref('LORENA, A. C. et al. How complex is your classification problem? A survey on measuring classification complexity. ACM Computing Surveys, v. 52, n. 5, p. 1-34, 2019.'),
    make_ref('CHEN, T.; GUESTRIN, C. XGBoost: a scalable tree boosting system. In: ACM SIGKDD INTERNATIONAL CONFERENCE ON KNOWLEDGE DISCOVERY AND DATA MINING, 22., 2016. Proceedings... New York: ACM, 2016. p. 785-794.'),
    make_ref('MORIASI, D. N. et al. Model evaluation guidelines for systematic quantification of accuracy in watershed simulations. Transactions of the ASABE, v. 50, n. 3, p. 885-900, 2007.'),
    make_ref('NEWEY, W. K.; WEST, K. D. A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica, v. 55, n. 3, p. 703-708, 1987.'),
    make_ref('RUMELHART, D. E.; HINTON, G. E.; WILLIAMS, R. J. Learning representations by back-propagating errors. Nature, v. 323, n. 6088, p. 533-536, 1986.'),
    make_ref('SINCLAIR, T. R.; RUFTY, T. W. Nitrogen and water resources commonly limit crop yield increases, not necessarily plant genetics. Global Food Security, v. 1, n. 2, p. 94-98, 2012.'),
    make_ref('SIVAKUMAR, M. V. K.; MOTHA, R. P. (Eds.). Managing weather and climate risks in agriculture. Heidelberg: Springer, 2007.'),
]
refs_joined += '\n' + '\n'.join(new_refs)
print(f"  Novas referências adicionadas: {len(new_refs)}")

# ─── Cap4 (5. Resultados e Discussão) ────────────────────────────────────────
img_rels = re.findall(
    r'<Relationship Id="(rId\d+)"[^>]+/relationships/image"[^>]+Target="([^"]+)"',
    cap4_rels
)
rid_map = {old: (f"rId{100+i}", tgt) for i, (old, tgt) in enumerate(img_rels)}
print(f"Cap4 imagens: {len(rid_map)}")

cap4_body = extract_body(cap4_xml)
for old, (new, _) in rid_map.items():
    cap4_body = cap4_body.replace(f'r:embed="{old}"', f'r:embed="{new}"')
    cap4_body = cap4_body.replace(f'r:id="{old}"',    f'r:id="{new}"')
# Garante que o título está numerado como 5
cap4_body = cap4_body.replace("4 RESULTADOS E DISCUSS", "5 RESULTADOS E DISCUSS")
cap4_body = cap4_body.replace("4. RESULTADOS E DISCUSS","5. RESULTADOS E DISCUSS")
print(f"Cap4 body: {len(cap4_body)} chars")

# ─── Conclusão (6. Conclusão) ─────────────────────────────────────────────────
conc_body = extract_body(conc_xml)
print(f"Conclusão body: {len(conc_body)} chars")

# ─── Quebra de página ─────────────────────────────────────────────────────────
PB = ('<w:p><w:pPr><w:pageBreakBefore/></w:pPr>'
      '<w:r><w:br w:type="page"/></w:r></w:p>')

# ─── Montagem do body ─────────────────────────────────────────────────────────
parts = []
parts.append(pretex_body)                     # pré-textuais
parts.append(PB)
parts.extend(main_sections14)                  # seções 1–4
parts.append(PB)
parts.append(cap4_body)                        # seção 5
parts.append(PB)
parts.append(conc_body)                        # seção 6
parts.append(PB)
parts.append(refs_joined)                      # referências

new_body_inner = '\n'.join(parts)

# Aplicar margem ABNT
if '<w:sectPr' not in new_body_inner:
    new_body_inner += (
        '\n<w:sectPr>'
        '<w:pgSz w:w="11906" w:h="16838"/>'
        + ABNT_MARGIN + '</w:sectPr>'
    )
else:
    new_body_inner = re.sub(r'<w:pgMar[^/]*/?>',  ABNT_MARGIN, new_body_inner)

new_xml = re.sub(
    r'<w:body>.*</w:body>',
    '<w:body>' + new_body_inner + '</w:body>',
    main_xml, flags=re.DOTALL
)
print(f"Novo XML: {len(new_xml)} chars")

# ─── Relacionamentos (imagens do Cap4 + figuras da revisão de literatura) ────
new_img_rels = [
    f'<Relationship Id="{new_rid}" '
    f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
    f'Target="media/{Path(tgt).name}"/>'
    for _, (new_rid, tgt) in rid_map.items()
]
# Add relationships for lit review figures
for rid, (fname, _) in lit_fig_data.items():
    new_img_rels.append(
        f'<Relationship Id="{rid}" '
        f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        f'Target="media/{fname}"/>'
    )
new_rels = main_rels.replace('</Relationships>', '\n'.join(new_img_rels) + '\n</Relationships>')

# ─── Content-Types ───────────────────────────────────────────────────────────
new_ct = main_ct
for ext, ct in [("png","image/png"), ("jpeg","image/jpeg")]:
    if f'Extension="{ext}"' not in new_ct:
        new_ct = new_ct.replace('</Types>', f'<Default Extension="{ext}" ContentType="{ct}"/>\n</Types>')

# ─── Escrever DOCX final ─────────────────────────────────────────────────────
print(f"\nEscrevendo {OUT}...")
skip_main = {"word/document.xml", "word/_rels/document.xml.rels", "[Content_Types].xml"}

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    # Base: arquivos do documento principal
    for fname, data in main_data.items():
        if fname not in skip_main:
            zout.writestr(fname, data)

    # Arquivos modificados
    zout.writestr("word/document.xml",            new_xml.encode("utf-8"))
    zout.writestr("word/_rels/document.xml.rels", new_rels.encode("utf-8"))
    zout.writestr("[Content_Types].xml",           new_ct.encode("utf-8"))

    # Imagens do Cap4
    img_copied = 0
    for fname in cap4_data:
        if "word/media/" in fname and fname != "word/media/":
            zout.writestr(fname, cap4_data[fname])
            img_copied += 1

    # Figuras da Revisão de Literatura
    for rid, (fname, data) in lit_fig_data.items():
        zout.writestr(f"word/media/{fname}", data)
        img_copied += 1

print(f"Imagens copiadas: {img_copied} ({len(lit_fig_data)} figuras da revisão)")

# ─── Verificação ─────────────────────────────────────────────────────────────
with zipfile.ZipFile(OUT, 'r') as z:
    doc = z.read("word/document.xml").decode("utf-8")
    media = [f for f in z.namelist() if "media/" in f and f != "word/media/"]

body_v = re.search(r'<w:body>(.*)</w:body>', doc, re.DOTALL).group(1)
els_v  = [e for e in re.split(r'(?=<w:(?:p|tbl|sectPr)[\s>])', body_v) if e.strip()]

print(f"\n=== VERIFICAÇÃO ===")
print(f"Arquivos no ZIP: {len(z.namelist())}")
print(f"Parágrafos aprox: {doc.count('<w:p ') + doc.count('<w:p>')}")
print(f"Tabelas: {doc.count('<w:tbl>')}")
print(f"Imagens: {len(media)}")
print(f"Em-dashes em texto: {doc.count(chr(0x2014))}")
print(f"Total elementos: {len(els_v)}")

print("\n=== ESTRUTURA ===")
for i, el in enumerate(els_v):
    t = get_text(el)
    if len(t) < 100 and any(k in t.upper() for k in
       ['CAPA','APROVAÇÃO','DEDICAT','AGRADEC','RESUMO','ABSTRACT','LISTA DE',
        'SUMÁRIO','INTRODUÇÃO','REVISÃO','OBJETIV','MATERIAL',
        'RESULTADOS','CONCLUS','REFERÊN']):
        print(f"  [{i:4d}] {t[:90]}")

print(f"\n{'='*60}")
print(f"CONCLUIDO: {OUT}")
print(f"Tamanho: {OUT.stat().st_size / 1024 / 1024:.2f} MB")
