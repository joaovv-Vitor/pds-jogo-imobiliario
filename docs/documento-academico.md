# Relatório técnico — Jogo Imobiliário de PDS

> Preencher os campos da capa com os dados institucionais e os nomes dos
> integrantes antes da entrega.

## Capa

**[NOME DA INSTITUIÇÃO]**

**[CURSO]**

**Projeto e Desenvolvimento de Software — [TURMA / PERÍODO]**

**Jogo de tabuleiro para dois jogadores: arquitetura orientada a objetos e
aplicação de padrões GoF em Python**

Integrantes:

- [NOME COMPLETO DO INTEGRANTE 1 — MATRÍCULA, SE EXIGIDA]
- [NOME COMPLETO DO INTEGRANTE 2 — MATRÍCULA, SE EXIGIDA]
- [ACRESCENTAR TODOS OS DEMAIS INTEGRANTES]

Docente: [NOME DA PROFESSORA]

[CIDADE]

[DATA / ANO]

---

## 1. Introdução

O Jogo Imobiliário de PDS é um jogo de tabuleiro para dois participantes no
mesmo terminal. Cada turno começa com a entrada manual dos resultados de
dois dados de seis lados. A soma move o jogador por um percurso circular
de 12 casas. No destino, o jogador pode receber uma oferta de compra, pagar
uma cobrança ou sofrer o efeito de uma casa especial.

A proposta acadêmica é aplicar arquitetura em camadas e os padrões Strategy,
State, Command e Observer em um sistema com regras de turno, propriedade e
saldo. O projeto usa Python 3.11 ou superior e a biblioteca padrão.

### 1.1 Escopo e regras

O terminal atende à dispensa da interface gráfica registrada nos requisitos.
A partida e o histórico ficam em memória. A interface apresenta a posição e
o portfólio de cada jogador, além de ofertas, cobranças e demais efeitos.

Uma compra recusada ou impagável deixa o bem disponível. Se uma cobrança
obrigatória exceder o saldo, o jogador é eliminado e o adversário vence. O
bônus pela Partida entra antes da resolução da casa de destino. O
teletransporte ativa a casa de destino com os mesmos dados da jogada.

A [matriz de rastreabilidade](#11-rastreabilidade-dos-requisitos) associa
cada exigência à implementação e registra as interpretações adotadas.

### Catálogo do tabuleiro

O percurso circular tem 12 casas. As posições e os valores abaixo correspondem
à configuração padrão do jogo.

| Posição | Casa | Categoria | Preço | Cobrança ou efeito |
| --- | --- | --- | --- | --- |
| 0 | Partida | Lugar especial | — | Bônus de 5 por passagem ou chegada |
| 1 | Rua das Flores | Imóvel | 80 | Aluguel de 40 |
| 2 | Companhia de Água | Empresa | 100 | Taxa fixa de 40 |
| 3 | Restituição Fiscal | Lugar especial | — | Prêmio de 20 |
| 4 | Avenida Central | Imóvel | 100 | Aluguel de 50 |
| 5 | Imposto Predial | Lugar especial | — | Penalidade de 70 |
| 6 | Rua do Sol | Imóvel | 80 | Aluguel de 40 |
| 7 | Companhia de Energia | Empresa | 100 | Soma dos dados multiplicada por 6 |
| 8 | Atalho Metropolitano | Lugar especial | — | Desloca para a Companhia de Energia (posição 7) |
| 9 | Rua da Praça | Imóvel | 80 | Aluguel de 40 |
| 10 | Alameda Verde | Imóvel | 80 | Aluguel de 40 |
| 11 | Taxa Municipal | Lugar especial | — | Penalidade de 70 |

Os valores estão em créditos e podem ser alterados em
[`configuracao.py`](../src/jogo_pds/domain/configuracao.py). Cada jogador começa
com 300 créditos. A taxa da Companhia de Energia varia de 12 a 72 créditos. O
atalho ativa a casa de destino usando os dados da jogada e não conta como
passagem pela Partida. Uma penalidade impagável elimina o visitante e dá a
vitória ao adversário.

## 2. Arquitetura do projeto

| Camada | Responsabilidade no jogo |
| --- | --- |
| Apresentação | `Terminal` interpreta dados e ações digitadas e mostra a vez, o tabuleiro, os portfólios e os eventos. |
| Aplicação | `ControladorPartida` invoca objetos `Comando`. `HistoricoTextual` recebe os eventos e prepara o texto para exibição. |
| Domínio | `Jogo` coordena turnos e transições. `Tabuleiro` organiza o percurso. Cada `Logradouro` resolve a visita conforme sua categoria. |

O saldo fica protegido em `Jogador` e o vínculo de aquisição fica em
`Propriedade`. O portfólio de cada participante é obtido consultando o
tabuleiro. As setas mostram as dependências entre as camadas.

```mermaid
flowchart LR
    Main["main.py"] --> CLI["Apresentação · Terminal"]
    Main --> Aplicacao["Aplicação · comandos, controlador e histórico"]
    Main --> Dominio["Domínio · jogo, tabuleiro e regras"]
    CLI -->|encaminha comandos e consulta o histórico| Aplicacao
    CLI -->|consulta situação da partida| Dominio
    Aplicacao -->|invoca ações e implementa o contrato de observação| Dominio
```

### Estrutura de pastas

```text
.
├── src/jogo_pds/
│   ├── presentation/cli/   # Entrada, tabuleiro, portfólios e histórico
│   ├── application/
│   │   ├── commands/       # Objetos de comando para dados, compra e recusa
│   │   ├── controllers/    # Invocação de comandos
│   │   └── historico.py    # Observador que acumula os acontecimentos
│   ├── domain/
│   │   ├── estados/        # Fases da partida e ações permitidas
│   │   ├── eventos/        # Contrato de observação e publicação
│   │   ├── taxas/          # Estratégias de cobrança de empresas
│   │   ├── configuracao.py # Valores da economia
│   │   ├── jogo.py        # Coordenação das regras e do turno
│   │   ├── logradouros.py  # Propriedades e lugares especiais
│   │   └── tabuleiro.py    # Percurso e consulta ao portfólio
│   ├── __main__.py         # Entrada de python -m jogo_pds
│   └── main.py             # Montagem das dependências
├── docs/                  # Relatório técnico e diagramas
└── tests/                 # Testes do domínio e do terminal
```

## 3. Injeção de dependências

A montagem acontece em [`main.py`](../src/jogo_pds/main.py). A função
`criar_jogo_demo` instancia as estratégias, monta o tabuleiro, inscreve
`HistoricoTextual` em `Publicador` e entrega o publicador ao `Jogo`. O
controlador recebe o jogo pelo construtor. A função `main` monta o terminal
com o controlador e o histórico.

| Classe que recebe | Dependência fornecida | Efeito |
| --- | --- | --- |
| `Empresa` | `EstrategiaTaxa` | Água usa taxa fixa. Energia usa a soma dos dados multiplicada por um fator. |
| `Jogo` | `Tabuleiro`, jogadores, `Publicador` e bônus | Os testes podem montar percursos menores e isolar os efeitos das casas. |
| `Terminal` | Controlador, histórico e funções de entrada e saída | Os testes fornecem comandos e capturam as mensagens sem digitação interativa. |

Os testes do [domínio](../tests/test_lugares_especiais.py) e do
[terminal](../tests/test_terminal.py) exercitam essas combinações.

## 4. Aplicação dos padrões

Cada diagrama desta seção destaca as classes e as relações ligadas ao padrão
discutido. A seção 5 reúne a visão geral do projeto.

### 4.1 Strategy

**Motivação:** variar o cálculo de cobrança das empresas sem adicionar
condicionais de algoritmo em `Empresa`.

**Participantes:** `Empresa` (contexto), `EstrategiaTaxa` (contrato),
`TaxaFixa` e `TaxaVariavel` (estratégias concretas).

```mermaid
classDiagram
    class Empresa {
        +calcular_cobranca(dados) int
    }
    class EstrategiaTaxa {
        <<abstract>>
        +calcular(dados) int
    }
    class TaxaFixa {
        +valor int
        +calcular(dados) int
    }
    class TaxaVariavel {
        +multiplicador int
        +calcular(dados) int
    }

    Empresa --> EstrategiaTaxa : delega o cálculo
    EstrategiaTaxa <|-- TaxaFixa
    EstrategiaTaxa <|-- TaxaVariavel
```

A empresa delega o cálculo à estratégia que recebe no construtor. A taxa
fixa devolve o valor configurado. A variável multiplica a soma dos dados da
jogada pelo multiplicador da empresa.

**Localização:**
[`domain/taxas/estrategias.py`](../src/jogo_pds/domain/taxas/estrategias.py) e
[`domain/logradouros.py`](../src/jogo_pds/domain/logradouros.py).

**Trechos correspondentes:**

```python
# Empresa.calcular_cobranca
valor = self._estrategia.calcular(dados)
validar_inteiro(valor, "Taxa calculada")
return valor

# TaxaFixa.calcular
return self.valor

# TaxaVariavel.calcular
return self.multiplicador * dados.soma
```

**Decisão e consequência:** a estratégia é recebida no construtor de
`Empresa`; novas fórmulas podem ser introduzidas por uma nova implementação
de `EstrategiaTaxa`. Não há requisito atual de trocar a fórmula pelo terminal.

### 4.2 State

**Motivação:** permitir ações diferentes ao aguardar dados, aguardar uma
decisão de compra ou encerrar a partida.

**Participantes:** `Jogo` (contexto), `EstadoPartida` (contrato),
`AguardandoDados`, `AguardandoCompra` e `Finalizada` (estados concretos).

```mermaid
classDiagram
    class Jogo {
        +informar_dados(dados)
        +comprar()
        +recusar_compra()
    }
    class EstadoPartida {
        <<abstract>>
        +informar_dados(jogo, dados)
        +comprar(jogo)
        +recusar_compra(jogo)
    }
    class AguardandoDados {
        +informar_dados(jogo, dados)
    }
    class AguardandoCompra {
        +comprar(jogo)
        +recusar_compra(jogo)
    }
    class Finalizada

    Jogo --> "1" EstadoPartida : delega ao estado atual
    EstadoPartida <|-- AguardandoDados
    EstadoPartida <|-- AguardandoCompra
    EstadoPartida <|-- Finalizada
```

`Jogo` encaminha cada ação ao estado atual. Por exemplo, informar os dados
move o jogador em `AguardandoDados` e é rejeitado em `AguardandoCompra`.
`Finalizada` herda as rejeições de todas as ações.

**Localização:**
[`domain/estados/partida.py`](../src/jogo_pds/domain/estados/partida.py) e
[`domain/jogo.py`](../src/jogo_pds/domain/jogo.py).

**Trechos correspondentes:**

```python
# Jogo.informar_dados
self.estado.informar_dados(self, dados)

# AguardandoDados.informar_dados
jogo.mover_e_resolver(dados)

# AguardandoCompra.comprar
jogo.adquirir(self.propriedade)

# EstadoPartida.comprar: rejeição padrão de uma ação não permitida
raise AcaoInvalida(f"Não é permitido comprar no estado {self.nome}.")
```

**Decisão e consequência:** estados sobrescrevem apenas as ações permitidas;
as demais são rejeitadas explicitamente. O domínio coordena as transições.
O controlador e a CLI não precisam duplicar a tabela de permissões.

### 4.3 Command

**Motivação:** transformar solicitações em objetos, separando interpretação
textual e execução sobre a partida.

**Participantes:** `Comando` (contrato), `InformarDados`, `Comprar` e
`RecusarCompra` (comandos concretos), `ControladorPartida` (invocador),
`Jogo` (receptor) e `interpretar_comando` (cliente na apresentação).

```mermaid
classDiagram
    class Terminal
    class ControladorPartida {
        +executar(comando)
    }
    class Comando {
        <<abstract>>
        +executar(jogo)
    }
    class InformarDados {
        +dados Dados
    }
    class Comprar
    class RecusarCompra
    class Jogo {
        +informar_dados(dados)
        +comprar()
        +recusar_compra()
    }

    Terminal --> ControladorPartida : encaminha o comando
    Terminal ..> Comando : obtém de interpretar_comando
    ControladorPartida ..> Comando : invoca
    ControladorPartida --> Jogo : fornece o receptor
    Comando ..> Jogo : recebe na execução
    Comando <|-- InformarDados
    Comando <|-- Comprar
    Comando <|-- RecusarCompra
```

Ao receber `dados 2 3`, o terminal usa a função `interpretar_comando` para
obter um `InformarDados`. O controlador chama `executar(jogo)`, e o comando
encaminha os dados ao método `Jogo.informar_dados`.

**Localização:**
[`application/commands/acoes.py`](../src/jogo_pds/application/commands/acoes.py),
[`application/controllers/partida.py`](../src/jogo_pds/application/controllers/partida.py) e
[`presentation/cli/terminal.py`](../src/jogo_pds/presentation/cli/terminal.py).

**Trechos correspondentes:**

```python
# ControladorPartida.executar
comando.executar(self.jogo)

# InformarDados.executar
jogo.informar_dados(self.dados)

# RecusarCompra.executar
jogo.recusar_compra()
```

**Decisão e consequência:** o controlador aceita o contrato `Comando`, sem
selecionar tipos concretos. A validação da etapa fica no domínio. Não foram
incluídos desfazer, filas ou gravação de comandos.

### 4.4 Observer

**Motivação:** alimentar um histórico de acontecimentos sem acoplar as regras
a chamadas de saída pelo terminal.

**Participantes:** `Publicador` (sujeito explícito), `Observador` (contrato),
`HistoricoTextual` (observador concreto), `Evento` (informação publicada) e
`Jogo` (produtor dos fatos).

```mermaid
classDiagram
    class Jogo {
        +registrar(tipo, descricao)
    }
    class Evento {
        +tipo str
        +descricao str
    }
    class Publicador {
        +inscrever(observador)
        +remover(observador)
        +publicar(evento)
    }
    class Observador {
        <<abstract>>
        +atualizar(evento)
    }
    class HistoricoTextual {
        +atualizar(evento)
    }

    Jogo --> Publicador : publica acontecimentos
    Publicador --> "0..*" Observador : notifica inscritos
    Publicador ..> Evento : distribui
    Observador ..> Evento : recebe
    Observador <|-- HistoricoTextual
```

Quando ocorre uma compra, `Jogo` registra um `Evento`. O `Publicador` entrega
o evento aos observadores inscritos e `HistoricoTextual` acrescenta uma linha
ao histórico em memória.

**Localização:**
[`domain/eventos/observacao.py`](../src/jogo_pds/domain/eventos/observacao.py),
[`application/historico.py`](../src/jogo_pds/application/historico.py) e
[`main.py`](../src/jogo_pds/main.py).

**Trechos correspondentes:**

```python
# Composição em criar_jogo_demo
publicador = Publicador()
historico = HistoricoTextual()
publicador.inscrever(historico)
jogo = Jogo(jogadores, tabuleiro, publicador, config.bonus_partida)

# Publicador.publicar
for observador in tuple(self._observadores):
    observador.atualizar(evento)

# HistoricoTextual.atualizar
self._linhas.append(f"[{evento.tipo}] {evento.descricao}")
```

**Decisão e consequência:** a publicação suporta vários observadores e
remoção de inscrições. O histórico acumula texto em memória; o terminal o
consulta e imprime. Não há persistência ou mecanismo de mensagens externo.

## 5. Diagramas do sistema

- [Diagrama de classes](diagrama-classes.md) com as entidades do domínio e
  os participantes dos quatro padrões.
- [Fluxos da partida](diagramas/fluxos-da-partida.md) com o diagrama de estados
  do turno e as sequências de compra, cobrança e eliminação.

## 6. Aplicação dos princípios SOLID

| Princípio | Exemplo no projeto |
| --- | --- |
| Responsabilidade única (SRP) | `Terminal` cuida da interface, `ControladorPartida` invoca comandos e `Jogador` protege as operações sobre o saldo e a posição. |
| Aberto/fechado (OCP) | Uma nova fórmula pode implementar `EstrategiaTaxa` e ser fornecida a `Empresa` na composição. O método de cobrança da empresa continua delegando ao mesmo contrato. |
| Substituição de Liskov (LSP) | `TaxaFixa` e `TaxaVariavel` aceitam o mesmo objeto `Dados` e retornam um inteiro não negativo. `Empresa` usa as duas pelo mesmo contrato. |
| Segregação de interfaces (ISP) | Um observador recebe apenas `atualizar(evento)`. A inscrição, a remoção e a distribuição dos eventos pertencem ao `Publicador`. |
| Inversão de dependência (DIP) | `Publicador` notifica implementações de `Observador`. A ligação com o observador concreto `HistoricoTextual` acontece na montagem do jogo. |

## 7. Verificação

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Os 38 testes passaram com Python 3.15.2. A suíte cobre dados inválidos, etapas
do turno, compra, taxas, pagamentos com saldo exato, eliminação, bônus,
lugares especiais, publicação de eventos e integração com o terminal.

### Calibração

O saldo inicial cobre a soma dos preços da Avenida Central e das duas
empresas. A Avenida Central custa 25% a mais do que os demais imóveis e rende
25% a mais de aluguel. O bônus de volta e o prêmio são menores que os aluguéis
e as penalidades. As duas casas de penalidade criam uma possibilidade de fim de
jogo mesmo quando todas as ofertas são recusadas.

Foram simuladas 500 partidas por cenário com a configuração padrão, dois dados
uniformes gerados com `random.Random` e sementes de 0 a 499 em cada cenário.
Cada turno corresponde a uma jogada de dados, com resolução da oferta quando
houver. As ofertas foram aceitas pelos compradores sempre que havia saldo.

| Quem compra | Encerradas até 40 turnos | Encerradas até 150 turnos | Mediana entre as encerradas |
| --- | ---: | ---: | ---: |
| Ambos | 499/500 | 500/500 | 15 turnos |
| Só o Jogador 1 | 471/500 | 500/500 | 22 turnos |
| Só o Jogador 2 | 466/500 | 500/500 | 23 turnos |
| Nenhum | 115/500 | 494/500 | 57,5 turnos |

### Roteiro de demonstração

Na raiz do projeto, execute a sequência abaixo para jogar oito turnos com a
configuração padrão.

```sh
PYTHONPATH=src python3 -m jogo_pds <<'COMANDOS'
dados 6 5
dados 5 1
comprar
dados 6 4
comprar
dados 5 3
comprar
dados 3 3
dados 4 2
comprar
dados 1 4
dados 2 2
COMANDOS
```

- No primeiro turno, o Jogador 1 paga a Taxa Municipal de 70. No segundo,
  o Jogador 2 compra a Rua do Sol por 80.
- No terceiro turno, o Jogador 1 recebe o bônus de 5 por passar pela Partida
  e chegar à Rua da Praça. No quinto, recebe o prêmio de 20.
- No sexto turno, o Jogador 2 cai no atalho e compra a Companhia de Energia.
  No sétimo, o Jogador 1 cai no mesmo atalho e paga 30 ao Jogador 2.
- No oitavo turno, o Jogador 2 chega à Taxa Municipal com saldo 55.
  A penalidade de 70 elimina o Jogador 2 e o terminal anuncia o Jogador 1
  como vencedor.

## 8. Referências

- Enunciado do trabalho e dispensa da interface gráfica registrados na
  [matriz de rastreabilidade](#11-rastreabilidade-dos-requisitos).
- [PREENCHER AS REFERÊNCIAS BIBLIOGRÁFICAS SOBRE GoF E ORIENTAÇÃO A OBJETOS
  REALMENTE CONSULTADAS PELA EQUIPE, NO FORMATO EXIGIDO PELA DISCIPLINA.]

## 9. Divisão do trabalho

Cada pessoa fica responsável por uma parte da implementação, pela documentação
correspondente e por uma demonstração na apresentação da disciplina.

### Pessoa 1 — Casas especiais e resolução do turno

- Implementar casas que alteram o saldo ou a posição. Integrar os efeitos ao
  turno, aplicar as regras de passagem pela Partida e registrar os acontecimentos
  no histórico.
- Demonstrar uma visita a uma casa especial e mostrar como o efeito altera a
  posição ou o saldo antes de o turno terminar.
- Explicar **State** e **Observer** a partir do fluxo do turno e do histórico.

### Pessoa 2 — Economia e tabuleiro final

- Montar o catálogo e a ordem das casas. Calibrar o saldo inicial, os preços,
  os aluguéis, as taxas e o bônus. Ajustar o terminal para exibir o custo da
  compra e o portfólio dos jogadores.
- Demonstrar uma compra, uma cobrança ao adversário e o encerramento da partida
  por falta de saldo, usando os valores do tabuleiro final.
- Explicar **Strategy** e **Command** a partir do cálculo das taxas e das ações
  do terminal.

A dupla define quais casas especiais entram no jogo e como afetam o
deslocamento. A Pessoa 1 implementa os efeitos e a Pessoa 2 integra as casas
ao tabuleiro. As duas revisam o diagrama e montam o ZIP da entrega.

## 10. Preparação da entrega final

| ID | Item | Preparação |
| --- | --- | --- |
| ENT-01 | ZIP com código-fonte. | Empacotar o código, o relatório e os diagramas. Excluir o ambiente virtual, caches e arquivos locais de trabalho. |
| ENT-02 | Diagramas coerentes com o código entregue. | Conferir o [diagrama de classes](diagrama-classes.md), os [fluxos](diagramas/fluxos-da-partida.md) e os quatro diagramas dos padrões. |
| ENT-03 | Relatório com decisões, classes e trechos de código. | Revisar os exemplos e atualizar os resultados dos testes. Confirmar com a disciplina se o relatório deve incluir alternativas de padrões avaliadas (PEN-07). |
| ENT-04 | Capa com os dados da equipe. | Preencher os nomes e os dados institucionais e confirmar o formato da entrega (PEN-08). |

## 11. Rastreabilidade dos requisitos

A matriz inclui a dispensa da interface gráfica registrada pela equipe. Os códigos EX identificam exigências e os códigos INT identificam interpretações do projeto. As evidências de teste estão na suíte de [regras](../tests/test_regras.py), de [lugares especiais](../tests/test_lugares_especiais.py) e de [terminal](../tests/test_terminal.py).

### Exigências funcionais
| ID | Exigência | Situação nesta etapa / evidência |
| --- | --- | --- |
| EX-01 | Exatamente dois jogadores, com ações por turnos. | Implementado: `Jogo` valida a dupla; estados delimitam as ações e alternam a vez. Testes de quantidade, alternância e bloqueio de ações. |
| EX-02 | Tabuleiro circular com ponto de partida. | Implementado: `Tabuleiro.avancar`; `PontoPartida` na posição zero. |
| EX-03 | Entrada manual de dois dados de seis lados. | Implementado: comando `dados`; `Dados` valida cada inteiro entre 1 e 6. |
| EX-04 | Mostrar jogador da vez, posição e portfólio dos dois jogadores. | Implementado: `Terminal._mostrar_situacao`; saldo, imóveis e empresas separados. |
| EX-05 | Portfólio contém saldo, imóveis e empresas adquiridos. | Implementado: saldo em `Jogador`; aquisições consultadas em `Tabuleiro.adquiridos_por`. |
| EX-06 | Três categorias: imóvel, empresa e lugar especial. | As três categorias compõem o [tabuleiro padrão](#catálogo-do-tabuleiro). |
| EX-07 | Imóveis e empresas sem dono podem ser comprados pelo visitante; compra opcional. | Implementado: `Propriedade.receber_visita`, `AguardandoCompra`, `Comprar` e `RecusarCompra`. |
| EX-08 | Logradouro sem proprietário não cobra taxa. | Implementado: a visita apenas abre uma oferta, sem debitar. |
| EX-09 | Imóvel adversário cobra aluguel. | Implementado: `Imovel.calcular_cobranca` e `Jogo.cobrar`. |
| EX-10 | Empresa adversária cobra taxa fixa ou dependente dos dados. | Implementado: `Empresa`, `TaxaFixa` e `TaxaVariavel`; fórmula variável é INT-02. |
| EX-11 | Pagamentos são creditados ao proprietário. | Implementado: `Jogador.pagar_para`; testes de aluguel e dos dois tipos de empresa. |
| EX-12 | Visita à própria propriedade não gera pagamento. | Implementado em `Propriedade.receber_visita`. |
| EX-13 | Imóveis e empresas adquiridos não podem ser transferidos. | Implementado: proprietário somente pode ser definido na primeira compra; nova compra é rejeitada antes de debitar. Não há comando de transferência. |
| EX-14 | Lugares especiais não são compráveis e podem alterar posição ou saldo. | `Premio`, `Penalidade` e `Teletransporte` integram o tabuleiro padrão e seus efeitos aparecem no histórico do terminal. Coberto em `tests/test_lugares_especiais.py` e `tests/test_terminal.py`. |
| EX-15 | Passar pela Partida gera crédito, mesmo sem parar. | Implementado para avanço comum pelos dados; testes de passagem, parada e múltiplas voltas. Ver INT-04 e INT-12. |
| EX-16 | Nenhum saldo pode ser negativo. | Implementado em `Jogador.debitar`; créditos, preços, taxas e valores especiais também são validados. |
| EX-17 | Cobrança obrigatória sem saldo elimina; o outro jogador vence. | Implementado: `Jogo.cobrar`, `Jogo.aplicar_penalidade` e `Finalizada`; novas ações são rejeitadas. |
| EX-18 | Saldo igual à cobrança permite pagamento e saldo final zero. | Implementado e testado para cobranças e penalidades; zero sozinho não causa eliminação. |
| EX-19 | Falta de saldo para compra impede aquisição, sem eliminar. | Implementado e testado; a oferta permanece aberta (INT-06). |
| EX-20 | Valores de compra, taxas, saldo inicial, bônus e lugares especiais devem permitir calibração para partidas rápidas. | Centralizados em `Configuracao`. O [catálogo](#catálogo-do-tabuleiro) registra os valores. A [calibração](#calibração) registra os resultados das simulações. |
| EX-21 | Interação pelo terminal, dispensada a interface gráfica. | Implementado; não há frontend, servidor HTTP ou API. |

### Exigências de arquitetura e escopo

| ID | Exigência | Evidência |
| --- | --- | --- |
| EX-22 | Pelo menos quatro padrões GoF. | Strategy, State, Command e Observer descritos na [seção de padrões](#4-aplicação-dos-padrões). |
| EX-23 | Separação entre apresentação, controladores e lógica. | Pacotes `presentation`, `application/controllers` e `domain`. |
| EX-24 | Polimorfismo, responsabilidades claras e baixo acoplamento. | Contratos abstratos de taxas, estados, comandos, logradouros e observadores; composição em `main.py`. |
| EX-25 | Observer com publicador e observadores explícitos; domínio sem conhecimento do terminal. | `Publicador`, `Observador` e `HistoricoTextual`; não há imports de aplicação/apresentação no domínio. |
| EX-26 | Não incluir banco, autenticação, rede ou persistência nesta etapa. | Dados e histórico somente em memória; nenhuma dependência externa em execução. |
| EX-27 | Não simular regras ausentes com métodos vazios. | Contratos abstratos lançam `NotImplementedError`; ações inválidas lançam `AcaoInvalida`; nenhum efeito especial fictício foi criado. |

### Interpretações adotadas

Estas escolhas **não foram dadas como texto explícito do enunciado**.

| ID | Interpretação adotada | Consequência |
| --- | --- | --- |
| INT-01 | Movimento normal avança pela soma dos dois dados, em um único sentido. | `Dados.soma` alimenta `Tabuleiro.avancar`. Não há recuo ou sorteio automático. |
| INT-02 | Taxa variável = multiplicador configurável × soma dos dados da jogada atual. | `TaxaVariavel.calcular`; não se informam dados novos para a cobrança. |
| INT-03 | Valores em créditos inteiros não negativos. | Sem centavos, juros ou arredondamentos. A configuração aceita zero para facilitar cenários de teste. |
| INT-04 | Cada passagem na movimentação comum credita um bônus, inclusive ao chegar exatamente à Partida; iniciar na casa zero não gera crédito. | Em tabuleiro curto pode haver mais de um bônus por jogada. Parar na Partida não gera um segundo crédito. |
| INT-05 | O bônus do movimento comum é creditado antes de resolver a casa de destino. | Pode compor o saldo usado para pagar uma cobrança ou realizar compra. |
| INT-06 | Compra sem saldo mantém a oferta aberta e permite recusá-la. | Não elimina nem alterna automaticamente o turno. |
| INT-07 | Cobrança impagável não faz pagamento parcial. | O jogador é eliminado com saldo preservado; o credor só recebe cobranças integralmente pagas. Não há liquidação de bens nesta base. |
| INT-08 | Jogador 1 inicia; ambos começam na Partida. Dados iguais mantêm a alternância normal. | A vez muda após a resolução de cada turno. |
| INT-09 | Compra concluída, recusa, visita própria, pagamento, prêmio, penalidade pagável ou parada na Partida encerram o turno. | A resolução de uma oferta ou lugar especial integra o mesmo turno do movimento. |
| INT-10 | Preço de compra e penalidades especiais são debitados e saem da circulação; não há entidade “banco”. | Apenas cobranças entre jogadores geram crédito ao adversário. |
| INT-11 | Penalidade especial com saldo insuficiente elimina o jogador e declara o adversário vencedor. | O saldo do jogador é preservado quando a penalidade é impagável (EX-17). |
| INT-12 | Deslocamento especial (`Teletransporte`) move diretamente para a posição alvo sem conceder bônus da Partida. | Evita geração artificial de crédito fora do avanço comum pelos dados. |
| INT-13 | Deslocamento especial ativa a casa de destino, mas não pode apontar para a própria casa nem encadear outro `Teletransporte`. | Permite ofertas ou cobranças no destino (usando os dados da jogada) e impede ciclos infinitos na validação do `Tabuleiro`. |
