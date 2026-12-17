# SafeRNAi

[![SafeRNAi CI](https://github.com/felipepittadev/portfolio_bioinfo/actions/workflows/ci.yml/badge.svg)](https://github.com/felipepittadev/portfolio_bioinfo/actions/workflows/ci.yml)

Triagem em lote de janelas candidatas de dsRNA e sinalização de k-mers exatos em referências de organismos não-alvo. Projeto pessoal de portfólio em bioinformática.

> **Limite científico:** um match exato indica um hazard potencial de sequência. Não prediz eficácia, exposição, silenciamento ou dano, e não substitui validação experimental nem busca de alinhamentos com mismatches.

## Dados e proveniência

O fluxo principal usa sequências biológicas reais, disponibilizadas publicamente pelo NCBI Datasets/RefSeq. Os FASTAs foram importados dos pacotes ZIP e conferidos com os MD5 fornecidos nos próprios pacotes. O manifesto local registra a data de importação e os hashes dos arquivos utilizados.

Os pacotes foram importados e verificados neste projeto em **17 de dezembro de 2026**. A data original de download dos ZIPs não estava registrada e, portanto, não é presumida aqui. Os metadados originais, incluindo README, data_summary.tsv, assembly_data_report.jsonl, dataset_catalog.json e md5sum.txt, estão em downloads/sf, downloads/ha e downloads/am.

| Espécie / uso | Assembly | Assembly accession | FASTA | Bytes | MD5 |
| --- | --- | --- | --- | ---: | --- |
| Spodoptera frugiperda / alvo | AGI-APGP_CSIRO_Sfru_2.0 | GCF_023101765.2 | RNA FASTA local | 121072616 | c93d04a88ab94de9f4ef4721bbbc6556 |
| Helicoverpa armigera / segundo alvo | ASM3070526v1 | GCF_030705265.1 | RNA FASTA local | 84669989 | 76559fab47a88349b60210fdbf29e369 |
| Apis mellifera / não-alvo | Amel_HAv3.1 | GCF_003254395.2 | RNA FASTA local | 102943247 | 4d67e40e4d03eebb3e51be0f96817b33 |

Registros públicos dos assemblies: [S. frugiperda](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_023101765.2/), [H. armigera](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_030705265.1/) e [A. mellifera](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_003254395.2/). A referência de S. frugiperda usa NCBI Annotation Release 102.

Os FASTAs completos ficam fora do controle de versão e da imagem Docker por causa do tamanho. Eles são públicos e podem ser obtidos novamente no NCBI Datasets. O código e os manifestos de proveniência permanecem no projeto.

### Transcritos de S. frugiperda

Os quatro genes de estudo foram descritos no [artigo sobre RNAi em S. frugiperda](https://pmc.ncbi.nlm.nih.gov/articles/PMC8477382/). Para cada um, o projeto usa o transcrito RefSeq anotado no assembly acima e registra o accession GenBank relacionado.

| Uso | GenBank relacionado | RefSeq em data/targets | Descrição no FASTA | Tamanho |
| --- | --- | --- | --- | ---: |
| Chitinase (Sf-CHI) | MZ364351.1 | XM_035597059.2 | Cht5 / endochitinase | 2887 nt |
| Chitin synthase B (Sf-CHSB) | MZ364352.1 | XM_050696839.1 | chitin synthase chs-2-like | 4956 nt |
| Sugar transporter SWEET1 (Sf-ST) | MZ364350.1 | XM_035581014.2 | sugar transporter SWEET1 | 2510 nt |
| Hemolin (Sf-HEM) | MZ364353.1 | XM_035598428.2 | hemolin | 1468 nt |
| Controle candidato | — | XM_035574848.2 | tubulin beta chain | 1618 nt |
| Controle candidato | — | XM_035576360.2 | actin-5C | 1811 nt |

Descrições, accessions, tamanhos e associações GenBank/RefSeq foram conferidos no manifesto downloads/sf/selected_targets.tsv e nos registros de assembly incluídos pelo NCBI. Os controles são candidatos para triagem, não controles experimentais validados.

## Estrutura

~~~text
portfolio_bioinfo/
├── app.py
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── data/
│   ├── targets/       # 4 transcritos-alvo e 2 controles extraídos
│   ├── offtarget/     # RNA FASTA de A. mellifera
│   └── secondary/     # RNA FASTA de H. armigera
├── downloads/         # RNA de S. frugiperda e metadados; ignorado pelo Git/Docker
├── outputs/           # CSVs gerados pela interface; ignorado pelo Git
├── reports/           # CSVs, sweep k, proveniência, estatísticas e resultados experimentais
├── docs/
│   ├── paper_safernai.md
│   ├── pitch_evolutta.md
│   ├── deck_outline.md
│   ├── release_v1.0.0.md
│   ├── SafeRNAi_pitch_9slides.pptx
│   └── figures/           # figuras incluídas no artigo e na apresentação
├── .github/workflows/ci.yml  # testes, build Docker e smoke test HTTP no GitHub
├── scripts/
│   ├── extract_targets.py
│   ├── generate_mock_data.py
│   ├── import_ncbi_packages.py
│   ├── collect_manifest.py
│   ├── analyze_results.py
│   ├── run_controls.py
│   ├── run_experiments.py
│   └── build_pitch_deck.py  # reproduz a apresentação editável
├── tests/              # testes de regressão do motor
└── src/
    ├── analyzer.py
    └── plotting.py
~~~

## Preparar os dados no Windows

Crie o ambiente e instale as dependências:

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
~~~

Se precisar reconstruir os dados locais a partir dos ZIPs do NCBI, ajuste o diretório abaixo ao local onde estão os pacotes e rode na raiz do projeto:

~~~powershell
$zipDir = "E:\NCBI_Datasets"
python -m scripts.import_ncbi_packages --sf-zip "$zipDir\sfrugiperda_GCF_023101765.2.zip" --ha-zip "$zipDir\harmigera_GCF_030705265.1.zip" --am-zip "$zipDir\amellifera_GCF_003254395.2.zip"
python -m scripts.extract_targets
~~~

O importador extrai apenas os RNA FASTAs necessários, compara seus MD5 com o manifesto do pacote e guarda os metadados e proveniência. O extrator grava um FASTA individual por accession em data/targets/. Não é preciso descompactar os assemblies genômicos completos.

## Executar a aplicação

Com os dados preparados, inicie a interface:

~~~powershell
python app.py
~~~

Abra http://127.0.0.1:7860. A interface oferece os FASTAs locais em listas e também permite enviar arquivos FASTA. Se importar ou trocar arquivos com a aplicação aberta, reinicie-a para atualizar as opções locais.

## CLI com os dados reais

~~~powershell
python -m src.analyzer --target data/targets --offtarget data/offtarget --secondary data/secondary --window 250 --step 25 --kmer 21 --out reports/reference_screen_2026-12-17.csv
~~~

Os argumentos target, offtarget e secondary aceitam um FASTA ou uma pasta com FASTAs. O CSV identifica o alvo, registra coordenadas base 0 em intervalos semiabertos, score, contagens, GC, até 25 IDs de referência para inspeção e a sequência completa. O analisador indexa os k-mers do alvo e percorre as referências registro a registro.

### Testes automatizados

Instale as dependências de desenvolvimento e rode a suíte:

~~~powershell
pip install -r requirements-dev.txt
python -m pytest -v
~~~

A suíte cobre normalização, descarte de k-mers com bases ambíguas, orientação reverso-complementar, quebra de homopolímero por `N`, janela terminal, score sem k-mers válidos, exportação CSV, FASTAs vazios/malformados, limites de parâmetros e leitura incremental de registros.

### Execução integrada de referência

Em 17 de dezembro de 2026, a CLI foi executada com os seis FASTAs de `data/targets`, o transcriptoma de *A. mellifera* como referência não-alvo e o transcriptoma de *H. armigera* como segundo alvo. Parâmetros: janela de 250 nt, passo de 25 nt e k-mer de 21 nt. O CSV completo desta execução está versionado em [`reports/reference_screen_2026-12-17.csv`](reports/reference_screen_2026-12-17.csv); novas saídas da interface continuam em `outputs/`.

| Transcrito | Janelas | Sem match exato em *A. mellifera* | Com ao menos um match exato em *H. armigera* |
| --- | ---: | ---: | ---: |
| Actin-5C (controle candidato) | 64 | 11 | 64 |
| Chitinase / Cht5 | 107 | 107 | 79 |
| Beta-tubulin (controle candidato) | 56 | 39 | 47 |
| SWEET1 | 92 | 92 | 28 |
| Chitin synthase B | 190 | 180 | 48 |
| Hemolin | 50 | 50 | 19 |
| **Total** | **559** | **479** | **285** |

### Sensibilidade ao tamanho do k-mer

O sweep reutiliza o CSV baseline k=21 e executa novas varreduras para k=19 e k=23. A execução k=21 otimizada reproduziu exatamente as 559 linhas do baseline. Os tempos abaixo são observações únicas nesta máquina, não benchmark estatístico. Para reproduzir: `python scripts/run_experiments.py` executa duas varreduras adicionais (k=19/23), e `python scripts/run_controls.py` executa uma única rodada combinada para os controles positivo/negativo e os seis alvos; ambos mostram progresso por lote de registros.

| k | Janelas com ≥1 match exato em *A. mellifera* | Percentual | Match exato médio em *H. armigera* | Tempo observado |
| ---: | ---: | ---: | ---: | ---: |
| 19 | 166/559 | 29,70% | 10,52% | 227,70 s |
| 21 | 80/559 | 14,31% | 9,07% | 222,47 s |
| 23 | 70/559 | 12,52% | 8,09% | 224,21 s |

O controle negativo aleatório determinístico (seed 42) gerou 0/71 janelas com match exato; o controle positivo, um segmento de 500 nt de *A. mellifera* (NM_001010975.1), gerou 11/11 janelas com match. Os seis FASTAs de referência reproduziram exatamente o baseline dentro da mesma rodada combinada. Os detalhes estão em `reports/controls_summary.json` e `reports/controls_k21_combined.csv`.

![Resumo por transcrito](docs/figures/fig2_gene_summary.png)

![Perfis posicionais](docs/figures/fig3_transcript_profiles.png)

![Sensibilidade ao tamanho de k](docs/figures/fig4_k_sweep.png)

A comparação demonstra sensibilidade dos alertas ao comprimento do k-mer; não identifica um k biologicamente “correto”. Os tempos e a comparação exata estão registrados em [`reports/benchmark.json`](reports/benchmark.json), e os dados completos estão em [`reports/sweep_k19.csv`](reports/sweep_k19.csv), [`reports/sweep_k21.csv`](reports/sweep_k21.csv) e [`reports/sweep_k23.csv`](reports/sweep_k23.csv). A Figura 4 abaixo resume o sweep; a metodologia detalhada e as outras figuras estão no [artigo técnico](docs/paper_safernai.md).

Essas contagens representam apenas a triagem implementada: presença de k-mers de 21 nt idênticos, considerando também a orientação reverso-complementar, nos transcriptomas fornecidos. Match em *H. armigera* não comprova ortologia ou conservação funcional; ausência de match exato não exclui similaridade com mismatches. O score é uma heurística de priorização, não uma probabilidade de eficácia ou segurança. As coordenadas se referem ao transcrito completo. Cada registro FASTA é tratado separadamente: isoformas do mesmo gene não são agrupadas e podem contribuir como registros distintos para as contagens. As coordenadas CDS usadas na tabela regional foram consultadas nos seis registros GenBank/RefSeq e estão arquivadas em `reports/refseq_cds_features.json`; a análise principal ainda varre o transcrito inteiro, sem filtrar janelas por região.

## Fechamento do MVP e roadmap

As coordenadas CDS oficiais dos seis transcritos foram consultadas no NCBI e arquivadas em `reports/refseq_cds_features.json`. Cinco janelas de actin-5C com alerta ficam em UTR (uma na 5′ UTR e quatro na 3′ UTR); as dez janelas de chitin synthase B com alerta ficam dentro da CDS segundo essas coordenadas. Os IDs de referência estão em `reports/alert_inspection.json`.

A suíte local cobre os casos de regressão documentados acima. O workflow [`.github/workflows/ci.yml`](.github/workflows/ci.yml) está ativo no [repositório público](https://github.com/felipepittadev/portfolio_bioinfo) e executa pytest, build da imagem Docker e verificação HTTP do container. O commit `bffbe48` teve execução aprovada; a execução do commit `35ce03e` e dos commits seguintes deve ser conferida na aba [Actions](https://github.com/felipepittadev/portfolio_bioinfo/actions/workflows/ci.yml).

As extensões abaixo ficam para uma versão posterior e não bloqueiam o MVP de triagem por k-mers exatos:

- Avaliar similaridade com alinhamentos que aceitem mismatches.
- Agrupar ou contextualizar correspondências por gene/locus e estudar ortologia formal.
- Delimitar CDS e UTR e avaliar filtros de região para transcritos com UTRs longas.
- Adaptar o pitch técnico ao contexto e às competências de uma oportunidade específica.

## Dados sintéticos opcionais

Para uma demonstração sem os arquivos reais, gere FASTAs sintéticos determinísticos:

~~~powershell
python -m scripts.generate_mock_data
~~~

Os arquivos demo_* são artificiais e servem apenas para demonstrar a aplicação e os casos de controle do algoritmo. Não são sequências biológicas e não devem ser apresentados como resultados reais.

## Docker

O Dockerfile não inclui FASTAs locais, ambientes virtuais ou downloads no contexto da imagem. Monte data/ e outputs/ ao iniciar o container:

~~~powershell
docker build -t safernai .
docker run --rm -p 7860:7860 -v "$(Get-Location)/data:/app/data" -v "$(Get-Location)/outputs:/app/outputs" safernai
~~~

## Apresentação

A apresentação editável de 9 slides está disponível em [SafeRNAi_pitch_9slides.pptx](docs/SafeRNAi_pitch_9slides.pptx). Para reconstruí-la a partir das figuras do projeto, instale as dependências de desenvolvimento e rode:

~~~powershell
pip install -r requirements-dev.txt
python scripts/build_pitch_deck.py
~~~

As notas preparadas para a primeira release estão em [Release v1.0.0](docs/release_v1.0.0.md).

## Próximos passos

1. Conferir a execução CI/Docker do commit mais recente na aba [GitHub Actions](https://github.com/felipepittadev/portfolio_bioinfo/actions/workflows/ci.yml).
2. Repetir o benchmark e medir memória antes de publicar alegações gerais de desempenho.
3. Para uma versão posterior, avaliar mismatches, expressão por estágio e agrupamento por gene/locus.

## Créditos

Dados de referência: NCBI Datasets e NCBI RefSeq, pelos assemblies GCF_023101765.2, GCF_030705265.1 e GCF_003254395.2. Os quatro alvos de S. frugiperda seguem o estudo citado acima. Projeto e curadoria: Felipe Pitta, Informática Biomédica, USP Ribeirão Preto.

## Transparência no uso de IA

*Ferramentas de IA foram usadas como apoio na estruturação inicial do código e da documentação. A definição do problema biológico, a curadoria das referências NCBI, a auditoria algorítmica, as correções técnicas e a validação dos resultados foram conduzidas pelo autor.*
