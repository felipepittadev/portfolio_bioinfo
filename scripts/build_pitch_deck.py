from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "SafeRNAi_pitch_9slides.pptx"
FIG = ROOT / "docs" / "figures"

NAVY = "102A3A"
NAVY2 = "1A3B4C"
TEAL = "249B91"
CORAL = "E96D52"
GOLD = "D8A645"
INK = "173042"
MUTED = "5E7180"
PALE = "F3F7F8"
PALE_TEAL = "E2F2EF"
WHITE = "FFFFFF"
LINE = "D2DEE2"
FONT = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def rgb(hex_color: str) -> RGBColor:
    return RGBColor.from_string(hex_color)


def rect(slide, x, y, w, h, fill, radius=False, line=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.fill.background() if line is None else None
    if line:
        shape.line.color.rgb = rgb(line)
    if radius:
        try:
            shape.adjustments[0] = 0.08
        except (IndexError, AttributeError):
            pass
    return shape


def line(slide, x1, y1, x2, y2, color=LINE, width=1.2, dash=None):
    sh = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    sh.line.color.rgb = rgb(color)
    sh.line.width = Pt(width)
    if dash:
        sh.line.dash_style = dash
    return sh


def text(slide, value, x, y, w, h, size=18, color=INK, bold=False,
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.02, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for i, raw in enumerate(value.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = raw
        p.alignment = align
        p.space_after = Pt(3)
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = rgb(color)
    return box


def header(slide, title, kicker=None, dark=False):
    title_color = WHITE if dark else NAVY
    if kicker:
        text(slide, kicker.upper(), 0.62, 0.34, 11.9, 0.24, 10, TEAL if not dark else "71D1C3", True)
    text(slide, title, 0.62, 0.66 if kicker else 0.48, 12.0, 0.62, 30, title_color, True)


def footer(slide, number, dark=False, note=None):
    color = "AFC1CA" if dark else MUTED
    line(slide, 0.62, 7.08, 12.72, 7.08, "345161" if dark else LINE, 0.7)
    text(slide, note or "SafeRNAi · projeto pessoal de portfólio", 0.64, 7.15, 10.9, 0.2, 8.5, color)
    text(slide, f"{number:02d} / 09", 11.95, 7.13, 0.75, 0.22, 9, color, align=PP_ALIGN.RIGHT)


def new_slide(bg=PALE):
    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(bg)
    return slide


def bullet(slide, title, detail, x, y, w, color=TEAL, title_size=19, detail_size=15.5, h=0.95):
    rect(slide, x, y + 0.08, 0.07, h - 0.18, color)
    text(slide, title, x + 0.2, y, w - 0.2, 0.32, title_size, NAVY, True)
    text(slide, detail, x + 0.2, y + 0.37, w - 0.2, h - 0.38, detail_size, MUTED)


# 1 — Cover / question
s = new_slide(NAVY)
text(s, "PROJETO DE BIOINFORMÁTICA · 2026", 0.78, 0.62, 5.6, 0.3, 11, "71D1C3", True)
text(s, "SafeRNAi", 0.78, 1.25, 6.5, 0.9, 42, WHITE, True)
text(s, "Triagem exploratória de janelas de dsRNA\npor k-mers exatos em transcriptomas públicos", 0.82, 2.28, 6.0, 1.14, 24, "D9E5E9")
text(s, "Um filtro computacional para priorizar sequências e inspecionar correspondências em referências não-alvo.", 0.82, 4.05, 5.45, 0.82, 16, "B6C7CE")
text(s, "559", 0.82, 5.44, 1.8, 0.75, 38, WHITE, True)
text(s, "janelas analisadas", 0.86, 6.14, 2.4, 0.28, 13, "B6C7CE")
line(s, 2.85, 5.52, 2.85, 6.38, "547281", 1)
text(s, "k = 21", 3.2, 5.61, 1.8, 0.46, 24, "71D1C3", True)
text(s, "baseline", 3.23, 6.14, 1.5, 0.28, 13, "B6C7CE")
# Editable motif illustration: sequence rails and one exact 21-nt window.
rect(s, 7.15, 1.05, 5.45, 5.15, NAVY2, radius=True)
text(s, "MATCH EXATO · k = 21", 7.55, 1.42, 4.7, 0.34, 12, "71D1C3", True)
seq_a = "ATGCCATGACCTGACTACGTA"
seq_b = "TACGTAGTCAGGTCATGGCAT"
for row, seq in enumerate((seq_a, seq_b)):
    y = 2.24 + row * 0.92
    for i, base in enumerate(seq):
        x = 7.55 + i * 0.218
        color = TEAL if 5 <= i < 16 else "B9CDD5"
        text(s, base, x, y, 0.2, 0.32, 11.5, color, True, align=PP_ALIGN.CENTER, margin=0)
for i in range(21):
    x = 7.63 + i * 0.218
    line(s, x, 2.60, x, 3.08, "4C7180" if 5 <= i < 16 else "345565", 0.65)
text(s, "Exemplo gráfico ilustrativo; as análises usam sequências RefSeq reais.", 7.55, 4.54, 4.55, 0.55, 12, "B6C7CE")
footer(s, 1, dark=True, note="SafeRNAi · triagem in silico · não é avaliação de produto")

# 2 — Data and provenance
s = new_slide()
header(s, "Três transcriptomas públicos sustentam a triagem", "Dados e curadoria")
cols = [(0.72, "ALVO", "Spodoptera frugiperda", "GCF_023101765.2\nAGI-APGP_CSIRO_Sfru_2.0\nAnnotation Release 102", TEAL),
        (4.88, "NÃO-ALVO", "Apis mellifera", "GCF_003254395.2\nAmel_HAv3.1\n27.887 registros de RNA", CORAL),
        (9.04, "SEGUNDO ALVO", "Helicoverpa armigera", "GCF_030705265.1\nASM3070526v1\n26.313 registros de RNA", GOLD)]
for x, label, species, meta, accent in cols:
    text(s, label, x, 1.62, 3.4, 0.28, 11, accent, True)
    text(s, species, x, 2.0, 3.65, 0.55, 22, NAVY, True)
    line(s, x, 2.69, x + 3.48, 2.69, accent, 2.0)
    text(s, meta, x, 2.9, 3.58, 1.25, 16, MUTED)
text(s, "6 transcritos de S. frugiperda", 0.72, 4.53, 5.5, 0.42, 20, NAVY, True)
text(s, "Actin-5C · beta-tubulin · chitin synthase B · endochitinase · hemolin · SWEET1", 0.72, 5.1, 11.75, 0.56, 17, INK)
text(s, "Pacotes NCBI Datasets/RefSeq importados e verificados por MD5; hashes SHA-256 e metadados preservados no projeto.", 0.72, 6.18, 11.8, 0.42, 12.5, MUTED)
footer(s, 2, note="Fontes: NCBI Datasets/RefSeq · assemblies e hashes no README e reports/data_manifest.json")

# 3 — Pipeline
s = new_slide()
header(s, "O pipeline leva dados públicos a uma lista auditável de janelas", "Arquitetura")
stages = [
    (0.72, "1", "NCBI", "Pacotes RefSeq\n+ proveniência", TEAL),
    (3.17, "2", "Alvos", "6 transcritos\ncurados", TEAL),
    (5.62, "3", "Janelas", "250 nt\npasso 25 nt", GOLD),
    (8.07, "4", "Busca exata", "k-mers válidos\n2 orientações", CORAL),
    (10.52, "5", "Saídas", "CSV · figuras\ninterface", NAVY2),
]
for x, num, title, detail, accent in stages:
    rect(s, x, 2.35, 2.0, 2.2, WHITE, radius=True, line=LINE)
    rect(s, x + 0.18, 2.56, 0.42, 0.42, accent, radius=True)
    text(s, num, x + 0.18, 2.61, 0.42, 0.26, 13, WHITE, True, align=PP_ALIGN.CENTER, margin=0)
    text(s, title, x + 0.18, 3.18, 1.65, 0.4, 19, NAVY, True)
    text(s, detail, x + 0.18, 3.72, 1.7, 0.62, 14.5, MUTED)
for x in (2.79, 5.24, 7.69, 10.14):
    line(s, x, 3.43, x + 0.3, 3.43, MUTED, 1.4)
text(s, "Referências percorridas registro a registro: os transcriptomas completos não são carregados em memória.", 0.78, 5.25, 11.7, 0.66, 18, INK)
text(s, "A saída mantém accession, coordenadas 0-based semiabertas, score heurístico, contagens, GC, amostra de IDs e sequência.", 0.78, 6.0, 11.7, 0.48, 14, MUTED)
footer(s, 3)

# 4 — Screening method
s = new_slide()
header(s, "O motor compara janelas de 250 nt com k-mers válidos", "Método · baseline k = 21")
# Sliding window illustration.
text(s, "TRANSCRITO-ALVO", 0.78, 1.64, 3.2, 0.28, 11, TEAL, True)
for i in range(25):
    x = 0.82 + i * 0.19
    fill = TEAL if 5 <= i < 17 else "B7C9D0"
    rect(s, x, 2.12, 0.15, 0.24, fill)
rect(s, 1.71, 1.98, 2.28, 0.53, "FFFFFF", line=CORAL)
text(s, "janela 250 nt", 1.8, 2.62, 2.1, 0.26, 12.5, CORAL, True)
line(s, 0.82, 3.1, 1.01, 3.1, MUTED, 1.3)
text(s, "passo = 25 nt", 1.18, 2.95, 2.2, 0.3, 13, MUTED)
# Method facts as two aligned columns.
bullet(s, "Só A/C/G/T", "K-mers com N ou outra base ambígua são descartados.", 5.25, 1.66, 3.2, TEAL, h=1.05)
bullet(s, "Duas orientações", "A busca inclui o reverso-complementar do k-mer.", 8.92, 1.66, 3.55, CORAL, h=1.05)
bullet(s, "Stream por registro", "O índice contém k-mers dos alvos; referências passam uma a uma.", 5.25, 3.02, 3.2, GOLD, h=1.15)
bullet(s, "Score heurístico", "Serve para ordenar janelas; não é probabilidade nem risco clínico/ecológico.", 8.92, 3.02, 3.55, NAVY2, h=1.15)
rect(s, 0.78, 4.67, 11.72, 1.18, PALE_TEAL, radius=True)
text(s, "Unidade de contagem", 1.05, 4.93, 2.25, 0.32, 17, NAVY, True)
text(s, "Cada registro FASTA é contado separadamente. Isoformas do mesmo locus podem aumentar a contagem de transcritos.", 3.45, 4.88, 8.55, 0.62, 16, INK)
text(s, "A análise principal percorre o transcrito inteiro; a classificação CDS/UTR é uma etapa de auditoria regional.", 0.82, 6.17, 11.7, 0.4, 13.5, MUTED)
footer(s, 4)

# 5 — Baseline results
s = new_slide()
header(s, "Em k=21, 80 das 559 janelas tiveram match exato em abelha", "Resultado baseline · 250 nt / passo 25 nt")
# Metrics as large type, separated by rules.
text(s, "80", 0.8, 1.48, 1.7, 0.62, 34, CORAL, True)
text(s, "14,31% com ≥1 hit", 2.18, 1.62, 3.0, 0.34, 16, INK, True)
line(s, 5.34, 1.47, 5.34, 2.04, LINE)
text(s, "479", 5.68, 1.48, 1.9, 0.62, 34, TEAL, True)
text(s, "sem match exato", 7.16, 1.62, 2.7, 0.34, 16, INK, True)
text(s, "Sem match exato não significa ausência de risco.", 9.85, 1.63, 2.5, 0.55, 12.5, MUTED)
s.shapes.add_picture(str(FIG / "fig2_gene_summary.png"), Inches(2.25), Inches(2.3), width=Inches(8.83), height=Inches(3.82))
text(s, "Os dois controles candidatos somam 70/80 janelas com alerta; nos quatro alvos do estudo foram 10/439.", 0.9, 6.34, 11.4, 0.35, 13, NAVY, True)
footer(s, 5, note="Contagens de janelas com pelo menos um k-mer idêntico; A. mellifera GCF_003254395.2")

# 6 — Sensitivity sweep
s = new_slide()
header(s, "A escolha de k muda substancialmente o número de alertas", "Sensibilidade · mesmo conjunto de 559 janelas")
s.shapes.add_picture(str(FIG / "fig4_k_sweep.png"), Inches(0.78), Inches(1.52), width=Inches(7.45))
line(s, 8.5, 1.72, 8.5, 5.91, LINE)
text(s, "k = 19", 8.86, 1.77, 1.3, 0.38, 20, CORAL, True)
text(s, "166 janelas · 29,70%", 8.86, 2.18, 3.4, 0.3, 15, INK)
text(s, "k = 21", 8.86, 2.88, 1.3, 0.38, 20, TEAL, True)
text(s, "80 janelas · 14,31%", 8.86, 3.29, 3.4, 0.3, 15, INK)
text(s, "k = 23", 8.86, 3.98, 1.3, 0.38, 20, NAVY2, True)
text(s, "70 janelas · 12,52%", 8.86, 4.39, 3.4, 0.3, 15, INK)
text(s, "k=19 → 21: −51,8%\nk=21 → 23: −12,5%", 8.86, 5.03, 3.65, 0.75, 16, NAVY, True)
text(s, "k=21 é o baseline operacional, não um ótimo biológico demonstrado.", 0.9, 6.42, 11.5, 0.38, 14, MUTED)
footer(s, 6, note="Match exato · janelas fixas · percentuais dependem dos parâmetros e das referências")

# 7 — Regional audit
s = new_slide()
header(s, "A auditoria RefSeq localizou os alertas de actina em UTRs", "CDS oficial · coordenadas conferidas")
text(s, "ACTIN-5C · XM_035576360.2", 0.78, 1.53, 4.8, 0.32, 12, TEAL, True)
# Gene scale 0–1811 nt, CDS 362–1492; draw relative proportions.
bar_x, bar_w, bar_y, bar_h = 0.82, 7.15, 2.15, 0.36
rect(s, bar_x, bar_y, bar_w, bar_h, "D8E2E5")
cds_x = bar_x + bar_w * 361 / 1811
cds_w = bar_w * (1492 - 361) / 1811
rect(s, cds_x, bar_y, cds_w, bar_h, PALE_TEAL)
# UTR hits positions normalized to whole transcript.
for start, end in [(100,350),(1500,1750),(1525,1775),(1550,1800),(1561,1811)]:
    left=bar_x+bar_w*start/1811
    right=bar_x+bar_w*end/1811
    line(s,left,bar_y-0.12,right,bar_y-0.12,CORAL,3)
text(s,"5′ UTR",bar_x,2.64,1.2,0.25,12,CORAL,True)
text(s,"CDS 362–1492",cds_x+1.45,2.64,2.0,0.25,12,TEAL,True)
text(s,"3′ UTR",bar_x+bar_w-1.2,2.64,1.2,0.25,12,CORAL,True,align=PP_ALIGN.RIGHT)
text(s,"1 janela 5′ UTR",0.82,3.15,2.6,0.34,17,NAVY,True)
text(s,"XM_026445179.1 · provável kinase clkA · LOC113219237",0.82,3.56,6.9,0.45,14,MUTED)
text(s,"4 janelas 3′ UTR",0.82,4.12,2.6,0.34,17,NAVY,True)
text(s,"XM_026442739.1–742.1 · variantes X1–X4 do mesmo LOC107964958\nAnotação: proteína PE-PGRS20-like não caracterizada.",0.82,4.53,7.4,0.69,14,MUTED)
line(s,8.65,1.55,8.65,5.75,LINE)
text(s,"CHITIN SYNTHASE B",9.0,1.73,3.25,0.32,12,CORAL,True)
text(s,"10 janelas com hit\nna CDS anotada",9.0,2.35,3.1,0.78,21,NAVY,True)
text(s,"8 transcritos de referência são variantes do mesmo locus Apis LOC412215 (chs-2).",9.0,3.46,3.05,1.05,15,MUTED)
text(s,"Os IDs vêm dos cabeçalhos RefSeq; não demonstram função, ortologia ou efeito biológico.",0.84,6.25,11.65,0.45,13,MUTED)
footer(s, 7, note="NCBI RefSeq CDS: XM_035576360.2; hits e descrições em reports/alert_inspection.json")

# 8 — Controls, reproducibility, runtime
s = new_slide()
header(s, "Controles e comparação ao baseline confirmaram o comportamento do filtro", "Verificação computacional")
metrics=[(0.85,"0 / 71","negativo aleatório",TEAL),(4.75,"11 / 11","positivo de Apis",CORAL),(8.65,"559 / 559","linhas iguais ao baseline",NAVY2)]
for x,val,label,accent in metrics:
    text(s,val,x,1.7,3.1,0.7,32,accent,True,align=PP_ALIGN.CENTER)
    text(s,label,x,2.42,3.1,0.38,15,INK,True,align=PP_ALIGN.CENTER)
    if x<8:
        line(s,x+3.48,1.77,x+3.48,2.87,LINE)
text(s,"17",0.92,3.57,1.3,0.66,34,TEAL,True)
text(s,"testes automatizados passam",2.04,3.72,3.4,0.38,16,INK,True)
line(s,5.55,3.62,5.55,4.45,LINE)
text(s,"222,47 s",5.9,3.57,2.5,0.66,30,NAVY,True)
text(s,"uma execução k=21",8.35,3.72,3.1,0.38,16,INK,True)
rect(s,0.85,5.02,11.6,0.95,PALE_TEAL,radius=True)
text(s,"Tempo observado nesta máquina; sem repetição estatística e sem perfil de memória.",1.12,5.3,11.0,0.35,15,NAVY,True)
text(s,"O controle positivo é um fragmento de 500 nt retirado de NM_001010975.1; o negativo é aleatório e determinístico (seed 42).",0.88,6.26,11.6,0.45,12.5,MUTED)
footer(s, 8, note="Controles verificam o comportamento computacional, não validam eficácia ou segurança biológica")

# 9 — Limits / close
s = new_slide(NAVY)
header(s, "O resultado é uma triagem; a validação biológica continua necessária", "Limites e próximos passos", dark=True)
left=[("O que o MVP faz","Marca k-mers exatos de 21 nt em referências públicas."),
      ("O que não conclui","Não estima eficácia, segurança, exposição nem toxicidade."),
      ("Limite de similaridade","Não procura alinhamentos com mismatches."),
      ("Limite de unidade","Conta transcritos; não agrega isoformas por gene/locus.")]
for i,(ttl,desc) in enumerate(left):
    bullet(s,ttl,desc,0.82,1.5+i*1.0,5.55,color=TEAL if i%2==0 else CORAL,title_size=17,detail_size=13.5,h=0.85)
line(s,6.9,1.6,6.9,5.8,"345260",1)
text(s,"Próximas etapas",7.35,1.66,4.7,0.46,23,WHITE,True)
text(s,"01  Busca com mismatches\n\n02  Agrupamento por locus\n\n03  Perfil de memória e validação Docker/CI\n\n04  Comparação experimental independente",7.38,2.36,4.65,2.8,17,"D9E5E9")
text(s,"Projeto independente com dados públicos. Não avalia produtos, formulações ou dados proprietários da Evolutta.",0.86,6.12,11.55,0.5,14,"B6C7CE")
footer(s, 9, dark=True, note="SafeRNAi · discussão técnica · limitações deliberadas")

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"Created {OUT} ({len(prs.slides)} slides)")
