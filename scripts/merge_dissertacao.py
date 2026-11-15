# -*- coding: utf-8 -*-
"""
Funde Projeto_Gabriel_Desenvolvido.docx com Cap4_Resultados_Discussao.docx.

Estratégia:
  - Mantém seções 1-4 do documento principal (Intro → Material e Métodos)
  - Insere Cap4 como seção 5 (renumerando o título)
  - Remove seções "5. Resultados Esperados" e "6. Cronograma" (proposta)
  - Mantém "7. Referências" ao final
  - Copia 15 imagens do Cap4 com rIds remapeados (rId100+)
  - Ajusta margem ABNT: superior/esquerda 3 cm, inferior/direita 2 cm
"""
import io, os, re, shutil, sys, zipfile
from pathlib import Path
from lxml import etree

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DEFESA = Path(os.environ.get("SOJA_DEFESA_DIR", "J:/Desenvolvimento - Mestrado/Dissertação/VERSÕES PARA DEFESA"))
MAIN   = DEFESA / "Projeto_Gabriel_Desenvolvido.docx"
CAP4   = DEFESA / "Cap4_Resultados_Discussao.docx"
OUT    = DEFESA / "Dissertacao_Completa_Final.docx"

ABNT_MARGIN = """<w:pgMar w:top="1701" w:right="1134" w:bottom="1134" w:left="1701" w:header="709" w:footer="709" w:gutter="0"/>"""
# ABNT: top=3cm=1701, left=3cm=1701, bottom=2cm=1134, right=2cm=1134 (1cm=567 dxa)

NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

# ──────────────────────────────────────────────────────────────────────────────
print("Lendo arquivos...")
with zipfile.ZipFile(MAIN, 'r') as z:
    main_xml      = z.read("word/document.xml").decode("utf-8")
    main_rels     = z.read("word/_rels/document.xml.rels").decode("utf-8")
    main_ct       = z.read("[Content_Types].xml").decode("utf-8")
    main_styles   = z.read("word/styles.xml").decode("utf-8")
    main_settings = z.read("word/settings.xml").decode("utf-8")
    main_files    = z.namelist()
    main_data     = {f: z.read(f) for f in main_files}

with zipfile.ZipFile(CAP4, 'r') as z:
    cap4_xml  = z.read("word/document.xml").decode("utf-8")
    cap4_rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
    cap4_files = z.namelist()
    cap4_data  = {f: z.read(f) for f in cap4_files}

print(f"Main: {len(main_xml)} chars | Cap4: {len(cap4_xml)} chars")

# ──────────────────────────────────────────────────────────────────────────────
# 1. Extrair imagens e rIds do Cap4
# ──────────────────────────────────────────────────────────────────────────────
img_rels_cap4 = re.findall(
    r'<Relationship Id="(rId\d+)"[^>]+/relationships/image"[^>]+Target="([^"]+)"',
    cap4_rels
)
print(f"Imagens no Cap4: {len(img_rels_cap4)}")
for rid, tgt in img_rels_cap4:
    print(f"  {rid} → {tgt}")

# Mapeamento de rIds antigos → novos (rId100, rId101, ...)
rid_map = {}
for i, (old_rid, tgt) in enumerate(img_rels_cap4):
    new_rid = f"rId{100 + i}"
    rid_map[old_rid] = (new_rid, tgt)

print(f"\nMapeamento de rIds: {rid_map}")

# ──────────────────────────────────────────────────────────────────────────────
# 2. Substituir rIds no XML do Cap4
# ──────────────────────────────────────────────────────────────────────────────
cap4_xml_patched = cap4_xml
for old_rid, (new_rid, _) in rid_map.items():
    # substituir todas as ocorrências do rId antigo no XML
    cap4_xml_patched = cap4_xml_patched.replace(f'r:embed="{old_rid}"', f'r:embed="{new_rid}"')
    cap4_xml_patched = cap4_xml_patched.replace(f'r:id="{old_rid}"', f'r:id="{new_rid}"')

# ──────────────────────────────────────────────────────────────────────────────
# 3. Renomear "4 RESULTADOS E DISCUSSÃO" para "5 RESULTADOS E DISCUSSÃO"
# ──────────────────────────────────────────────────────────────────────────────
cap4_xml_patched = cap4_xml_patched.replace(
    "4 RESULTADOS E DISCUSS",
    "5 RESULTADOS E DISCUSS"
)
cap4_xml_patched = cap4_xml_patched.replace(
    "4. RESULTADOS E DISCUSS",
    "5. RESULTADOS E DISCUSS"
)

# ──────────────────────────────────────────────────────────────────────────────
# 4. Extrair corpo do Cap4 (parágrafos, sem sectPr e sem o wrapper body)
# ──────────────────────────────────────────────────────────────────────────────
# Pegar tudo entre <w:body> e </w:body>, remover o <w:sectPr>...</w:sectPr> final
body_match = re.search(r'<w:body>(.*)</w:body>', cap4_xml_patched, re.DOTALL)
if not body_match:
    raise ValueError("Não encontrou <w:body> no Cap4")

cap4_body_inner = body_match.group(1)
# Remover sectPr final do Cap4 (vem antes de </w:body>)
cap4_body_inner = re.sub(r'<w:sectPr\b[^>]*>.*?</w:sectPr>\s*$', '', cap4_body_inner, flags=re.DOTALL)
cap4_body_inner = cap4_body_inner.rstrip()
print(f"\nCap4 body inner: {len(cap4_body_inner)} chars")

# ──────────────────────────────────────────────────────────────────────────────
# 5. Dividir documento principal em partes
# ──────────────────────────────────────────────────────────────────────────────
# Extrair todos os parágrafos individuais do body principal
main_body_match = re.search(r'<w:body>(.*)</w:body>', main_xml, re.DOTALL)
main_body_inner = main_body_match.group(1)

# Encontrar a posição do parágrafo "5. RESULTADOS ESPERADOS" e "7. REFERÊNCIAS"
# Usamos a divisão por parágrafos <w:p> para encontrar a posição certa

# Estratégia: encontrar índice do parágrafo que contém "RESULTADOS ESPERADOS"
# e do que contém "REFERÊNCIAS BIBLIOGRÁFICAS"

# Dividir o body em tokens (parágrafos e tabelas e sectPr)
# Usamos re.split com grupos de captura para manter os delimitadores
elements = re.split(r'(?=<w:(?:p|tbl|sectPr)[\s>])', main_body_inner)
elements = [e for e in elements if e.strip()]

print(f"\nElementos no body principal: {len(elements)}")

def get_text(xml_el):
    return re.sub(r'<[^>]+>', '', xml_el).strip()

# Encontrar índices dos marcos
idx_resultados_esp = None
idx_referencias = None
idx_cronograma = None

for i, el in enumerate(elements):
    txt = get_text(el)
    # Use short-text threshold to match section headings, not body text
    if 'RESULTADOS ESPERADOS' in txt.upper() and len(txt) < 60 and idx_resultados_esp is None:
        idx_resultados_esp = i
        print(f"  [RESULTADOS ESPERADOS] @ idx {i}: {txt[:60]}")
    if 'CRONOGRAMA' in txt.upper() and len(txt) < 60 and idx_cronograma is None:
        idx_cronograma = i
        print(f"  [CRONOGRAMA] @ idx {i}: {txt[:60]}")
    if ('REFERÊNCIAS' in txt.upper() or 'REFERENCIAS' in txt.upper()) and len(txt) < 60 and idx_referencias is None:
        idx_referencias = i
        print(f"  [REFERENCIAS] @ idx {i}: {txt[:60]}")

if idx_resultados_esp is None:
    print("AVISO: Parágrafo 'RESULTADOS ESPERADOS' não encontrado — inserindo Cap4 antes de REFERÊNCIAS")
    idx_resultados_esp = idx_referencias

print(f"\nDivisão: seções 1-4 = elementos 0..{idx_resultados_esp-1}, "
      f"Cap4 = novo, refs = elementos {idx_referencias}..end")

# Parte 1: seções 1-4 (inclusive Material e Métodos)
part1_elements = elements[:idx_resultados_esp]

# Parte 2: Referências (último sectPr incluído)
part2_elements = elements[idx_referencias:]

# ──────────────────────────────────────────────────────────────────────────────
# 6. Montar o novo body XML
# ──────────────────────────────────────────────────────────────────────────────
PAGE_BREAK_XML = (
    '<w:p><w:pPr><w:pageBreakBefore/></w:pPr>'
    '<w:r><w:br w:type="page"/></w:r></w:p>'
)

# Verificar se part2 contém sectPr (para usar como sectPr final)
has_sectpr_in_part2 = any('<w:sectPr' in e for e in part2_elements)
print(f"SectPr em part2: {has_sectpr_in_part2}")

# Construir body
new_body_parts = []
new_body_parts.extend(part1_elements)
new_body_parts.append(PAGE_BREAK_XML)
new_body_parts.append(cap4_body_inner)
new_body_parts.append(PAGE_BREAK_XML)
new_body_parts.extend(part2_elements)

new_body_inner = '\n'.join(new_body_parts)

# Se não tiver sectPr, adicionar um básico ABNT
if '<w:sectPr' not in new_body_inner:
    new_body_inner += (
        '\n<w:sectPr>'
        '<w:pgSz w:w="11906" w:h="16838"/>'
        + ABNT_MARGIN +
        '</w:sectPr>'
    )
else:
    # Substituir margem na sectPr existente para ABNT
    new_body_inner = re.sub(
        r'<w:pgMar[^/]*/?>',
        ABNT_MARGIN,
        new_body_inner
    )

new_xml = re.sub(
    r'<w:body>.*</w:body>',
    '<w:body>' + new_body_inner + '</w:body>',
    main_xml,
    flags=re.DOTALL
)

print(f"\nNovo XML: {len(new_xml)} chars")

# ──────────────────────────────────────────────────────────────────────────────
# 7. Atualizar relacionamentos do documento principal
# ──────────────────────────────────────────────────────────────────────────────
# Adicionar as imagens do Cap4 (com novos rIds)
new_img_rels = []
for old_rid, (new_rid, tgt) in rid_map.items():
    # O target precisa apontar para o arquivo dentro de word/media/
    fname = Path(tgt).name
    new_img_rels.append(
        f'<Relationship Id="{new_rid}" '
        f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        f'Target="media/{fname}"/>'
    )

new_rels = main_rels.replace(
    '</Relationships>',
    '\n'.join(new_img_rels) + '\n</Relationships>'
)
print(f"Relacionamentos adicionados: {len(new_img_rels)}")

# ──────────────────────────────────────────────────────────────────────────────
# 8. Atualizar Content_Types para incluir PNG se não existir
# ──────────────────────────────────────────────────────────────────────────────
new_ct = main_ct
if 'Extension="png"' not in new_ct:
    new_ct = new_ct.replace(
        '</Types>',
        '<Default Extension="png" ContentType="image/png"/>\n</Types>'
    )
if 'Extension="jpeg"' not in new_ct:
    new_ct = new_ct.replace(
        '</Types>',
        '<Default Extension="jpeg" ContentType="image/jpeg"/>\n</Types>'
    )

# ──────────────────────────────────────────────────────────────────────────────
# 9. Escrever DOCX final
# ──────────────────────────────────────────────────────────────────────────────
print(f"\nEscrevendo {OUT}...")

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    # Copiar todos os arquivos do documento principal (exceto os que serão substituídos)
    skip_main = {"word/document.xml", "word/_rels/document.xml.rels", "[Content_Types].xml"}
    for fname, data in main_data.items():
        if fname not in skip_main:
            zout.writestr(fname, data)

    # Arquivos modificados do principal
    zout.writestr("word/document.xml",               new_xml.encode("utf-8"))
    zout.writestr("word/_rels/document.xml.rels",    new_rels.encode("utf-8"))
    zout.writestr("[Content_Types].xml",              new_ct.encode("utf-8"))

    # Copiar imagens do Cap4
    img_files_copied = 0
    for fname in cap4_files:
        if "word/media/" in fname and fname != "word/media/":
            img_data = cap4_data[fname]
            zout.writestr(fname, img_data)
            img_files_copied += 1

print(f"Imagens copiadas: {img_files_copied}")

# Verificar o arquivo gerado
with zipfile.ZipFile(OUT, 'r') as z:
    zfiles = z.namelist()
    doc_xml = z.read("word/document.xml").decode("utf-8")
    media = [f for f in zfiles if "media/" in f and f != "word/media/"]
    print(f"\nVerificação do arquivo final:")
    print(f"  Arquivos no ZIP: {len(zfiles)}")
    print(f"  Tamanho document.xml: {len(doc_xml)} chars")
    print(f"  Imagens incorporadas: {len(media)}")
    print(f"  Referências a imagens no XML: {doc_xml.count('r:embed=')}")

    # Contar parágrafos
    n_paras = doc_xml.count('<w:p ') + doc_xml.count('<w:p>')
    n_tbls  = doc_xml.count('<w:tbl>')
    print(f"  Parágrafos aprox: {n_paras}")
    print(f"  Tabelas aprox: {n_tbls}")

    # Verificar texto do início e do fim
    import re as re2
    txt = re2.sub(r'<[^>]+>', ' ', doc_xml)
    txt = re2.sub(r'\s+', ' ', txt).strip()
    print(f"\n  INICIO: {txt[:200]}")
    print(f"\n  FIM: {txt[-500:]}")

print(f"\n{'='*60}")
print(f"CONCLUIDO: {OUT}")
print(f"Tamanho: {OUT.stat().st_size / 1024 / 1024:.2f} MB")
