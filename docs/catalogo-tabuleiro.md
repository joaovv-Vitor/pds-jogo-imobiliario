# Catálogo do tabuleiro

O tabuleiro atual é uma base para definir o percurso final. As posições e os
valores abaixo correspondem à configuração padrão do jogo executável.

| Posição | Casa | Categoria | Preço | Cobrança |
| --- | --- | --- | --- | --- |
| 0 | Partida | Lugar especial | — | — |
| 1 | Rua das Flores | Imóvel | 80 | Aluguel de 40 |
| 2 | Companhia de Água | Empresa | 100 | Taxa fixa de 40 |
| 3 | Avenida Central | Imóvel | 80 | Aluguel de 40 |
| 4 | Rua do Sol | Imóvel | 80 | Aluguel de 40 |
| 5 | Companhia de Energia | Empresa | 100 | Soma dos dados multiplicada por 6 |
| 6 | Rua da Praça | Imóvel | 80 | Aluguel de 40 |
| 7 | Alameda Verde | Imóvel | 80 | Aluguel de 40 |

Os valores estão em créditos e podem ser alterados em
`src/jogo_pds/domain/configuracao.py`. Cada jogador começa com 300 créditos
e recebe 5 por passagem pela Partida no movimento comum. A empresa de taxa
variável cobra de 12 a 72 créditos, conforme os dados da jogada.

## Calibração inicial

Em 100 simulações por cenário, com dados pseudoaleatórios e limite de 200
turnos, ambos comprando sempre que possível, 97 partidas terminaram, com
mediana de 24 turnos entre as encerradas. Quando somente um jogador comprou,
as 100 partidas terminaram, com medianas de 38 e 39 turnos conforme o comprador.
Quando ambos recusaram todas as ofertas, nenhuma terminou: as cobranças
dependem de propriedades adquiridas. Os valores são iniciais e devem ser
revistos após a integração das casas especiais e em partidas com pessoas.

## Definições para o tabuleiro final

- Combinar com a Pessoa 1 as casas especiais, seus efeitos e suas posições.
- Definir o número final de casas e a ordem do percurso com essas casas.
- Calibrar preços, cobranças, saldo inicial e bônus em partidas, considerando
  os efeitos especiais e a duração desejada.
- Atualizar este catálogo junto da montagem do tabuleiro em
  `src/jogo_pds/main.py`.
