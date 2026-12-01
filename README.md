# Jogo Imobiliário de PDS

Jogo de tabuleiro para **dois jogadores no mesmo terminal**, desenvolvido na
disciplina de Projeto e Desenvolvimento de Software. Os jogadores informam os
resultados de dois dados de seis lados, compram imóveis e empresas e recebem
pagamentos quando o adversário visita suas propriedades.

O [tabuleiro circular](docs/documento-academico.md#catálogo-do-tabuleiro) tem 12 casas, com bônus de
passagem pela Partida, prêmio, penalidades e teletransporte. Uma cobrança
obrigatória impagável encerra a partida com a vitória do outro jogador.

## Tecnologias utilizadas

- **Python 3.11 ou superior** e biblioteca padrão para execução.
- **`unittest`** para testes de regras e integração com o terminal.
- **Markdown e Mermaid** para documentação e diagramas.

## Arquitetura

| Camada | Responsabilidade |
| --- | --- |
| Apresentação | Interpreta os comandos do terminal e exibe o tabuleiro, os portfólios e o histórico. |
| Aplicação | Encaminha cada comando ao jogo e acumula os eventos para exibição. |
| Domínio | Resolve turnos, movimentos, compras, cobranças e efeitos das casas especiais. |

A aplicação usa **Strategy** para as taxas das empresas, **State** para as fases
da partida, **Command** para as ações do terminal e **Observer** para registrar
os acontecimentos. A [visão da arquitetura](docs/documento-academico.md#2-arquitetura-do-projeto) detalha as
dependências e a estrutura do código.

## Como executar

Na raiz do repositório, com Python instalado:

```sh
PYTHONPATH=src python3 -m jogo_pds
```

| Comando | Ação |
| --- | --- |
| `dados 2 3` | Informa os dois resultados e avança pela soma. |
| `comprar` | Aceita a oferta da casa atual, se houver saldo. |
| `recusar` | Encerra o turno sem adquirir a propriedade oferecida. |
| `ajuda` | Mostra os comandos disponíveis. |
| `sair` | Encerra a sessão antes do fim da partida. |

Uma tentativa de compra sem saldo mantém a oferta aberta. O terminal mostra
quem joga, a posição e o portfólio de cada participante e as mudanças de saldo.

<details>
<summary>Instalação opcional em ambiente virtual</summary>

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e .
jogo-pds
```

A instalação usa `setuptools` para empacotamento. O comando com
`PYTHONPATH=src` roda diretamente a partir do código-fonte.

</details>

## Testes e demonstração

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

O [roteiro de oito turnos](docs/documento-academico.md#roteiro-de-demonstração)
mostra compra, pagamento ao adversário, passagem pela Partida, efeitos de
lugares especiais e eliminação. O relatório também registra os valores e
os resultados da calibração.

## Objetivo acadêmico

O projeto exercita arquitetura em camadas, injeção de dependências e padrões
GoF em um jogo local. O relatório apresenta exemplos retirados do código,
discute os princípios SOLID e registra evidências dos cenários testados.

- [Relatório técnico e divisão do trabalho](docs/documento-academico.md)
- [Diagrama de classes](docs/diagrama-classes.md) e [diagramas de sequência](docs/diagramas/fluxos-da-partida.md)
- [Requisitos e rastreabilidade](docs/documento-academico.md#11-rastreabilidade-dos-requisitos)

## Contribuição

A equipe usa mensagens no formato `tipo(escopo): descrição`, com escopo
opcional. Escolha um tipo em inglês, como `feat`, `fix`, `docs`, `refactor`,
`test`, `style`, `build` ou `chore`. Escreva a descrição em português com
um verbo de ação, como `fix(domain): impede saldo negativo em cobranças`.
Ao alterar o código, rode os testes acima. Ao editar a documentação, confira
os links e os diagramas com a implementação.
