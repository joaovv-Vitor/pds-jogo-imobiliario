# Fluxos da partida

Os diagramas acompanham os turnos 2, 7 e 8 do
[roteiro de demonstração](../documento-academico.md#roteiro-de-demonstração).
O [diagrama de classes](../diagrama-classes.md) mostra as relações entre os
participantes.

## Estados de um turno

O turno começa em `AguardandoDados`. Uma oferta de compra mantém a vez
até a compra ou a recusa. Uma cobrança obrigatória impagável leva à
finalização da partida.

```mermaid
stateDiagram-v2
    [*] --> AguardandoDados
    AguardandoDados --> AguardandoCompra: visita sem dono
    AguardandoCompra --> AguardandoCompra: compra sem saldo
    AguardandoCompra --> AguardandoDados: compra ou recusa / próxima vez
    AguardandoDados --> AguardandoDados: visita própria, Partida, prêmio ou débito pago / próxima vez
    AguardandoDados --> Finalizada: cobrança ou penalidade impagável
    Finalizada --> [*]
```

## Compra de um imóvel

No segundo turno, o Jogador 2 informa `dados 5 1` e chega à Rua do Sol.
A visita abre uma oferta de 80 créditos. O comando `comprar` debita o
preço, registra o proprietário e passa a vez ao Jogador 1.

```mermaid
sequenceDiagram
    actor J2 as Jogador 2
    participant CLI as Terminal
    participant C as ControladorPartida
    participant A as Comando concreto
    participant J as Jogo
    participant P as Propriedade
    participant S as Jogador

    J2->>CLI: dados 5 1
    CLI->>C: executar(InformarDados)
    C->>A: executar(jogo)
    A->>J: informar_dados(dados)
    Note over J: AguardandoDados resolve o movimento
    J->>P: receber_visita(jogo, dados)
    P->>J: oferecer_compra(propriedade)
    Note over J: Estado muda para AguardandoCompra
    CLI-->>J2: Oferta da Rua do Sol por 80 créditos
    J2->>CLI: comprar
    CLI->>C: executar(Comprar)
    C->>A: executar(jogo)
    A->>J: comprar()
    Note over J: AguardandoCompra encaminha a aquisição
    J->>P: comprar(comprador)
    P->>S: debitar(80)
    P->>P: atribui a propriedade ao Jogador 2
    J->>J: registra a compra e conclui o turno
    CLI-->>J2: Portfólio atualizado e vez do Jogador 1
```

## Teletransporte e cobrança de uma empresa

No sétimo turno, o Jogador 1 informa `dados 1 4` e chega ao Atalho
Metropolitano. O atalho leva à Companhia de Energia, que pertence ao
Jogador 2. A taxa usa os dados informados no início do turno e corresponde
a 5 × 6 = 30 créditos.

```mermaid
sequenceDiagram
    actor J1 as Jogador 1
    participant CLI as Terminal
    participant J as Jogo
    participant T as Teletransporte
    participant E as Empresa
    participant V as TaxaVariavel
    participant S as Jogador visitante

    J1->>CLI: dados 1 4
    Note over CLI,J: InformarDados chega ao jogo pelo controlador
    J->>T: receber_visita(jogo, dados)
    T->>J: deslocar_especial(7, origem, dados)
    J->>S: mover_para(7)
    J->>E: receber_visita(jogo, dados)
    E->>E: calcular_cobranca(dados)
    E->>V: calcular(dados)
    V-->>E: 30 créditos
    E->>J: cobrar(proprietario, 30, origem)
    J->>S: pagar_para(proprietario, 30)
    Note over S: Debita o visitante e credita o Jogador 2
    J->>J: registra o pagamento e conclui o turno
    CLI-->>J1: Mostra o deslocamento, o pagamento e os saldos
```

## Penalidade impagável

No oitavo turno, o Jogador 2 informa `dados 2 2` e chega à Taxa Municipal
com saldo de 55 créditos. A penalidade custa 70 créditos. O débito é recusado,
o saldo é preservado e o Jogador 1 vence.

```mermaid
sequenceDiagram
    actor J2 as Jogador 2
    participant CLI as Terminal
    participant J as Jogo
    participant P as Penalidade
    participant S as Jogador visitante
    participant E as Publicador
    participant H as HistoricoTextual

    J2->>CLI: dados 2 2
    Note over CLI,J: InformarDados chega ao jogo pelo controlador
    J->>P: receber_visita(jogo, dados)
    P->>J: aplicar_penalidade(70, origem)
    J->>S: debitar(70)
    S-->>J: SaldoInsuficiente
    J->>S: eliminar()
    Note over J: Estado muda para Finalizada e o Jogador 1 vence
    loop Eventos de eliminação e vitória
        J->>E: publicar(evento)
        E->>H: atualizar(evento)
    end
    CLI->>H: consulta linhas
    H-->>CLI: histórico atualizado
    CLI-->>J2: Vencedor Jogador 1
```
