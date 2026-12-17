# Pitch técnico — SafeRNAi

## Apresentação de 60 segundos

A Evolutta Agro descreve publicamente o desenvolvimento de produtos agrícolas pulverizáveis à base de dsRNA. Como projeto independente de portfólio, desenvolvi o SafeRNAi para explorar uma etapa computacional anterior à validação experimental: a triagem de sequências candidatas e de correspondências exatas em transcriptomas não-alvo.

O protótipo analisa seis transcritos RefSeq de *Spodoptera frugiperda* em janelas de 250 nucleotídeos, com passo de 25, e busca k-mers exatos nas duas orientações. No baseline k=21, foram examinadas 559 janelas: 80 tiveram ao menos um match em *Apis mellifera* e 479 não tiveram match exato. O sweep k=19/21/23 resultou em 166/80/70 janelas com alerta, mostrando que o parâmetro muda bastante o resultado. Também validei o filtro com controles computacionais: 0/71 janelas de uma sequência aleatória tiveram match, e 11/11 janelas de um fragmento de abelha tiveram match contra o transcriptoma de origem.

O motor usa streaming, a execução k=21 reproduziu exatamente as 559 linhas do baseline e os 17 testes passaram. O tempo observado foi 222,47 segundos em uma única execução; não medi memória nem repetições estatísticas. O SafeRNAi é uma ferramenta de priorização exploratória, não prevê eficácia ou segurança e não avalia formulações da Evolutta. Os próximos passos técnicos são alinhamento com mismatches e agrupamento por locus.

## Demonstração técnica em 3 minutos

1. Mostrar a proveniência NCBI, assemblies, hashes e os seis CDS confirmados nos registros RefSeq.
2. Abrir a interface Gradio e escolher um transcrito e referências locais.
3. Explicar parâmetros: janela 250 nt, passo 25 nt, k=21.
4. Mostrar o resultado por janela e a Figura 2; baixar CSV.
5. Usar a Figura 4 para mostrar a sensibilidade ao k: 166 → 80 → 70 alertas para k=19/21/23.
6. Mostrar a Figura 3 e os cinco hits de actina em UTR, explicando que quatro IDs 3′ UTR são variantes do mesmo locus de abelha (LOC107964958).
7. Reforçar limites: exact-match apenas, transcriptos completos, isoformas contadas separadamente e sem inferência de eficácia/segurança.

## Evidência auditável

- Execução real: 559 janelas; 80 com ≥1 hit exato (k=21) e 479 sem hit exato.
- Sensibilidade: k=19: 166/559 (29,70%); k=21: 80/559 (14,31%); k=23: 70/559 (12,52%).
- Controles computacionais combinados: negativo 0/71; positivo de *A. mellifera* 11/11.
- Reprodutibilidade: 559/559 linhas iguais ao CSV baseline; 17 testes passam.
- Desempenho: 222,47 s para uma execução k=21 nesta máquina; uma medição, sem memória perfilada.
- Auditoria CDS: seis coordenadas confirmadas nos registros RefSeq; cinco janelas de actina fora da CDS.

## Perguntas que podem surgir

**k=21 foi escolhido por ser biologicamente ótimo?**
Não. É o parâmetro operacional do baseline. O sweep mostra que as contagens são sensíveis a k, mas não estabelece um ótimo biológico.

**Quatro matches 3′ de actina são quatro alvos independentes?**
Os quatro IDs são variantes X1–X4 anotadas no mesmo locus LOC107964958 no FASTA de referência. O resultado conta transcritos, não loci.

**O score é uma probabilidade?**
Não. É uma heurística de priorização sem calibração probabilística.

**O projeto avalia um produto da Evolutta?**
Não. É uma demonstração independente com dados públicos e não usa moléculas, formulações nem dados proprietários da empresa.

## Roteiro do deck — 9 slides

1. **Problema e escopo:** triagem in silico como etapa de priorização; limites do exact-match.
2. **Pergunta biológica e dados:** seis transcritos de *S. frugiperda* e três assemblies públicos.
3. **Pipeline:** NCBI → importação/hashes → janelas → busca exata → CSV/UI; reutilizar Mermaid Figura 1.
4. **Implementação:** streaming, descarte de bases ambíguas, orientação reverso-complementar, testes.
5. **Resultado baseline:** 559 janelas; 80 alertas e 479 sem match exato; Figura 2.
6. **Sensibilidade:** k19=166, k21=80, k23=70; Figura 4 e ressalva de que não prova k ótimo.
7. **Auditoria regional:** CDS confirmadas; actina 5′ kinase e quatro variantes 3′ em um locus; figura 3.
8. **Reprodutibilidade:** controles 0/71 e 11/11; igualdade baseline 559/559; 17 testes; 222,47 s de execução única.
9. **Limites e próximos passos:** mismatches, loci/isoformas, memória, Docker/CI e validação biológica; fit com bioinformática agrícola sem alegar parceria.

## Referência e independência

A contextualização da empresa vem do [site oficial da Evolutta Agro](https://evolutta-agro.com.br/), consultado em 17 de dezembro de 2026. O SafeRNAi é independente e não implica parceria, validação ou endosso da empresa.
