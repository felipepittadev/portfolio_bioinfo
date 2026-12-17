# Estrutura do deck SafeRNAi — 9 slides

## 1. Da pergunta ao filtro
- Pergunta: como priorizar janelas de dsRNA e sinalizar matches exatos em referências não-alvo?
- Definir SafeRNAi como protótipo de triagem in silico.
- Nota: não prediz eficácia nem segurança.

## 2. Dados públicos e curadoria
- *S. frugiperda*: 6 transcritos; *A. mellifera*: referência não-alvo; *H. armigera*: segundo organismo-alvo.
- Assemblies, accessions e MD5.
- Fonte NCBI Datasets/RefSeq.

## 3. Pipeline
- Inserir diagrama Mermaid do `paper_safernai.md` ou redesenhar para o tema do deck.
- Destacar streaming de referências e exportação CSV.

## 4. Regras do motor
- Janela 250 nt, passo 25 nt, k=21.
- K-mers A/C/G/T, busca em ambas as orientações.
- Contagem por transcrito; isoformas ainda não agrupadas por locus.

## 5. Resultado baseline
- 559 janelas: 80 com pelo menos um match exato em *A. mellifera*, 479 sem match exato.
- Figura: `fig2_gene_summary.png`.
- Interpretar “sem match exato” como limite do método, não segurança.

## 6. Sensibilidade do limiar
- k=19: 166/559 (29,70%).
- k=21: 80/559 (14,31%).
- k=23: 70/559 (12,52%).
- Figura: `fig4_k_sweep.png`; k=21 é escolha operacional, não ótimo biológico provado.

## 7. Inspeção de UTRs e loci
- CDS confirmadas nos seis records RefSeq.
- Actina: uma janela 5′ UTR coincide com transcript anotado como kinase clkA; quatro janelas 3′ UTR listam X1–X4 de um locus PE-PGRS20-like.
- Figura: `fig3_transcript_profiles.png`; mencionar validação de anotação, sem especular função.

## 8. Verificação computacional e desempenho
- Controle negativo: 0/71; controle positivo de abelha: 11/11.
- Baseline k=21: 559/559 linhas iguais.
- 17 testes; 222,47 s em uma execução, sem perfil de memória.

## 9. Limites e próximos passos
- Sem mismatches, ortologia formal ou eficácia/segurança.
- Implementar análise por locus, profiling de memória, Docker/CI e validar experimentalmente.
- Fechar com interesse em aplicar bioinformática a RNAi agrícola; deixar claro que o projeto não é da Evolutta.
