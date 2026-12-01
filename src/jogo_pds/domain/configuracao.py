from dataclasses import dataclass, fields

from jogo_pds.domain.validacao import validar_inteiro


@dataclass(frozen=True)
class Configuracao:
    """Valores padrão da partida, em créditos inteiros."""

    saldo_inicial: int = 300
    bonus_partida: int = 5
    preco_imovel: int = 80
    aluguel_imovel: int = 40
    preco_empresa: int = 100
    taxa_fixa: int = 40
    multiplicador_variavel: int = 6
    valor_premio: int = 20
    valor_penalidade: int = 70
    preco_avenida_central: int = 100
    aluguel_avenida_central: int = 50

    def __post_init__(self) -> None:
        for campo in fields(self):
            validar_inteiro(getattr(self, campo.name), campo.name)
