# SafeRNAi: triagem exploratória de janelas de dsRNA por k-mers exatos em transcriptomas públicos

> **Rascunho técnico de portfólio.** Os resultados são computacionais e não constituem avaliação de eficácia, segurança, exposição, toxicidade ou risco ambiental. As coordenadas regionais usam CDS anotadas pelo NCBI; a triagem principal percorre o transcrito inteiro.

## Resumo

O SafeRNAi é um protótipo para priorizar janelas de transcritos candidatos a dsRNA por correspondência exata de k-mers em referências transcriptômicas. Foram usados seis transcritos de *Spodoptera frugiperda*, o transcriptoma de *Apis mellifera* como referência não-alvo e o de *Helicoverpa armigera* como segundo alvo. Com janela de 250 nt, passo de 25 nt e k=21, foram analisadas 559 janelas: 80 (14,31%) apresentaram ao menos um k-mer exato em *A. mellifera* e 479 (85,69%) não apresentaram match exato. O sweep k=19/21/23 produziu 166/80/70 janelas com alerta, respectivamente. O resultado confirma a sensibilidade do número de alertas ao parâmetro k e deve ser interpretado como triagem, não como previsão biológica.

## Introdução

A seleção de sequências candidatas a RNAi requer avaliar similaridade com sequências de organismos não-alvo. O SafeRNAi implementa um filtro inicial, reproduzível e baseado em dados públicos, para tornar visíveis matches exatos de pequenos segmentos. O projeto não modela mismatches, expressão, acessibilidade, processamento de dsRNA, exposição nem resposta biológica.

## Figura 1 — Pipeline do SafeRNAi

```mermaid
flowchart LR
    A[NCBI Datasets / RefSeq] --> B[Importação e hashes MD5]
    B --> C[Transcritos-alvo de S. frugiperda]
    C --> D[Janelas deslizantes: 250 nt / passo 25 nt]
    D --> E[K-mers exatos: k = 19, 21, 23]
    F[Transcriptoma de A. mellifera] --> G[Busca de hits off-target]
    H[Transcriptoma de H. armigera] --> I[Busca de matches no segundo alvo]
    E --> G
    E --> I
    G --> J[CSV, estatísticas e figuras]
    I --> J
    J --> K[Gradio / inspeção manual]
```

## Métodos

### Dados

Os transcriptomas foram obtidos do NCBI Datasets/RefSeq: *S. frugiperda* GCF_023101765.2 (AGI-APGP_CSIRO_Sfru_2.0; Annotation Release 102), *H. armigera* GCF_030705265.1 (ASM3070526v1) e *A. mellifera* GCF_003254395.2 (Amel_HAv3.1). Os seis transcritos de *S. frugiperda* são XM_035576360.2 (actin-5C), XM_035574848.2 (beta-tubulin), XM_050696839.1 (chitin synthase chs-2-like), XM_035597059.2 (endochitinase/Cht5), XM_035598428.2 (hemolin) e XM_035581014.2 (SWEET1). Proveniência, tamanhos, hashes e coordenadas CDS estão em `reports/data_manifest.json` e `reports/refseq_cds_features.json`.

### Algoritmo e parâmetros

O motor percorre cada transcrito-alvo em janelas de 250 nt com passo de 25 nt. Para cada janela, procura k-mers válidos (apenas A/C/G/T) em ambas as orientações nas referências. Os resultados contam ocorrências por posição-alvo e transcritos de referência; isoformas não são agrupadas por gene. A análise posicional de CDS/UTR classifica as janelas após a triagem e usa coordenadas CDS GenBank 1-based inclusivas convertidas para intervalos 0-based semiabertos.

### Reprodutibilidade e desempenho

O baseline k=21 foi executado com Python 3.13.7 em Windows 11 e comparado linha a linha com o CSV de referência: 559/559 linhas idênticas. Tempo observado: 222,47 s (uma execução). Para reduzir alocações, a validação de bases ambíguas usa contador deslizante. O sweep k=19 e k=23 levou 227,70 s e 224,21 s, respectivamente. Não foram realizadas repetições estatísticas nem perfil de memória; tempos dependem da máquina.

## Resultados

| Transcrito | Janelas | Sem match exato em *A. mellifera* | Com match exato |
| --- | ---: | ---: | ---: |
| Actin-5C (controle candidato) | 64 | 11 | 53 |
| Beta-tubulin (controle candidato) | 56 | 39 | 17 |
| Chitin synthase B | 190 | 180 | 10 |
| Endochitinase/Cht5 | 107 | 107 | 0 |
| Hemolin | 50 | 50 | 0 |
| SWEET1 | 92 | 92 | 0 |
| **Total** | **559** | **479** | **80** |

Os dois controles candidatos representam 120/559 janelas (21,5%) e concentram 70/80 janelas com match (87,5%). Nos quatro alvos do estudo há 10/439 janelas com match (2,28%), todas atribuídas a chitin synthase B nesta triagem. Isso descreve este conjunto e estes parâmetros; não constitui validação de controles experimentais.

Segundo as CDS RefSeq consultadas, as cinco janelas de actin-5C com match classificadas fora da CDS estão distribuídas em uma janela 5′ UTR e quatro janelas 3′ UTR. A janela 5′ (100–350) lista XM_026445179.1, anotado no FASTA como kinase clkA (LOC113219237). As quatro janelas 3′ (1500–1750, 1525–1775, 1550–1800 e 1561–1811) listam XM_026442739.1–XM_026442742.1, variantes X1–X4 de um único locus anotado LOC107964958 como proteína PE-PGRS20-like não caracterizada. Assim, quatro IDs de transcrito não equivalem a quatro loci independentes. As dez janelas de chitin synthase B caem na CDS e listam oito variantes de transcrito do mesmo locus de *A. mellifera* LOC412215 (chitin synthase chs-2). Esses nomes refletem as anotações previstas nos cabeçalhos do FASTA, não validação funcional. Os IDs e descrições estão em `reports/alert_inspection.json`. Endochitinase apresentou máximo de correspondência exata em *H. armigera* de 28,70%, acima do máximo de beta-tubulin (25,22%); suas médias foram 8,02% e 9,60%, respectivamente.

| k | Janelas com match em *A. mellifera* | Percentual | Match médio em *H. armigera* |
| ---: | ---: | ---: | ---: |
| 19 | 166/559 | 29,70% | 10,52% |
| 21 | 80/559 | 14,31% | 9,07% |
| 23 | 70/559 | 12,52% | 8,09% |

![Resumo por transcrito](figures/fig2_gene_summary.png)

![Perfil posicional](figures/fig3_transcript_profiles.png)

![Sensibilidade a k](figures/fig4_k_sweep.png)

## Discussão

A queda de 166 alertas em k=19 para 80 em k=21 corresponde a −51,8% (−15,39 pontos percentuais); de k=21 para k=23, a queda é de 10 janelas (−12,5%; −1,79 ponto percentual). Esse padrão é não linear neste conjunto. k=21 é o parâmetro operacional escolhido para o baseline, não um ótimo biológico demonstrado pelos dados; confirmar a escolha exige validação externa. O controle aleatório determinístico teve 0/71 janelas com hits, e o trecho positivo retirado de *A. mellifera* teve 11/11; são controles computacionais do pipeline, não controles experimentais biológicos. Os matches nos controles candidatos podem funcionar como verificações exploratórias, mas não como controles experimentais. As UTRs de actin-5C contêm matches segundo a anotação CDS consultada; isso merece inspeção biológica adicional e comparação de contexto, sem descartar os hits por estarem em regiões não traduzidas.

A comparação em *H. armigera* é uma contagem de k-mers iguais, não uma medida de ortologia ou conservação funcional. A contagem por transcrito pode inflar o número de referências quando há isoformas. A busca não detecta similaridade com mismatches, e a triagem do transcrito completo inclui UTRs. A heurística de score não é uma probabilidade. Os resultados não demonstram ausência de risco biológico.

## Conclusão

O protótipo processa os dados públicos de forma reproduzível e encontra matches exatos nas janelas candidatas. O resultado mais robusto do estudo é metodológico: as contagens dependem do k e devem ser interpretadas como alertas para priorização e inspeção, não como evidência de eficácia ou segurança. Próximos passos incluem avaliação com mismatches, tratamento por gene/locus, perfil de memória e validação experimental independente.

## Artefatos

- CSV baseline: `../reports/reference_screen_2026-12-17.csv`
- CSVs do sweep: `../reports/sweep_k19.csv`, `../reports/sweep_k21.csv`, `../reports/sweep_k23.csv`
- Estatísticas: `../reports/summary_stats.json`, `../reports/summary_table.md`
- Inspeção de IDs: `../reports/alert_inspection.json`
- Proveniência: `../reports/data_manifest.json`, `../reports/refseq_cds_features.json`
- Execução/tempos: `../reports/benchmark.json`

## Créditos e transparência

Dados públicos NCBI Datasets/RefSeq; assemblies e accessions descritos em `../README.md`. Ferramentas de IA foram usadas como apoio na estruturação inicial do código e da documentação; problema, curadoria, auditoria e validação são de responsabilidade do autor.
