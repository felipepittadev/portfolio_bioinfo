# SafeRNAi v1.0.0

Primeira versão pública do MVP de triagem exploratória por k-mers exatos.

## Incluído

- Pipeline Python para analisar janelas de transcritos e buscar k-mers exatos nas duas orientações.
- Interface Gradio e execução local ou via Docker.
- Proveniência NCBI Datasets/RefSeq, resultados reproduzíveis, figuras e artigo técnico em `docs/`.
- Sweep de k=19/21/23, controles computacionais e suíte com 17 testes.
- Apresentação de portfólio em [SafeRNAi_pitch_9slides.pptx](SafeRNAi_pitch_9slides.pptx).

## Resultado de referência

Com janela de 250 nt, passo de 25 nt e k=21, foram analisadas 559 janelas: 80 tiveram ao menos um match exato em *Apis mellifera* e 479 não tiveram match exato. Os resultados são sinais para inspeção, não previsões de eficácia ou segurança.

## Limites

A versão não busca mismatches, não agrupa isoformas por gene/locus e não substitui validação biológica. O benchmark de 222,47 s corresponde a uma execução local, sem repetição estatística ou perfil de memória.

## Verificação

O workflow [SafeRNAi CI](https://github.com/felipepittadev/portfolio_bioinfo/actions/workflows/ci.yml) executa os testes, constrói a imagem Docker e verifica uma resposta HTTP do container.

## Proveniência

Dados públicos NCBI Datasets/RefSeq; ver assemblies, accessions e hashes no README principal e em `reports/`. Projeto pessoal independente, sem parceria ou endosso de terceiros.
