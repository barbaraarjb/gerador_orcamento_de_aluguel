import csv
import os
from datetime import datetime
from abc import ABC, abstractmethod

class Locacao(ABC):
    DESCONTO_SEM_FILHOS = 0.05
    VALOR_CONTRATO = 2_000.0
    MAX_PARCELAS = 5

    @abstractmethod
    def calcular_aluguel(self, sem_filhos: bool = False) -> float:
        ...
    def resumo(self, sem_filhos: bool, parcelas: int):
        aluguel = self.calcular_aluguel(sem_filhos)
        parcela_contrato = self.VALOR_CONTRATO / parcelas
        total_1_mes = aluguel + parcela_contrato

        print("\n-------- Orçamento --------")
        print(f"Aluguel mensal   : {brl(aluguel)}")
        print(f"Contrato ({parcelas}x)    : {brl(parcela_contrato)}")
        print(f"Total (1º mês)   : {brl(total_1_mes)}")
        print("---------------------------\n")

        return aluguel, parcela_contrato


class Casa(Locacao):
    def __init__(self, segundo_quarto: bool, vaga_garagem: bool):
        self.preco = 900.0
        self.quartos = 2 if segundo_quarto else 1
        self.valor_quarto = 250.0
        self.vagas = 1 if vaga_garagem else 0
        self.valor_vaga = 300.0

    def calcular_aluguel(self, sem_filhos: bool = False) -> float:
        quartos_extra = (self.quartos - 1) * self.valor_quarto
        total = self.preco + quartos_extra + self.vagas * self.valor_vaga
        return total


class Apartamento(Locacao):
    def __init__(self, segundo_quarto: bool, vaga_garagem: bool, tem_filhos: bool):
        self.preco = 700.0
        self.quartos = 2 if segundo_quarto else 1
        self.valor_quarto = 200.0
        self.vagas = 1 if vaga_garagem else 0
        self.valor_vaga = 300.0
        self.tem_filhos = tem_filhos

    def calcular_aluguel(self, sem_filhos: bool = False) -> float:
        quartos_extra = (self.quartos - 1) * self.valor_quarto
        total = self.preco + quartos_extra + self.vagas * self.valor_vaga
        if not self.tem_filhos:
            total *= (1 - self.DESCONTO_SEM_FILHOS)
        return total


class Estudio(Locacao):
    VAGA_PADRAO = 250.0
    VAGA_EXTRA  = 60.0

    def __init__(self, vagas_extras: int):
        self.preco = 1_200.0
        self.vagas = 0

        if vagas_extras >= 0:
            self.preco += self.VAGA_PADRAO
            self.vagas += 2
        if vagas_extras > 0:
            self.preco += vagas_extras * self.VAGA_EXTRA
            self.vagas += vagas_extras

    def calcular_aluguel(self, sem_filhos: bool = False) -> float:
        return self.preco


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def ler_opcao(prompt: str, validas: list) -> str:
    while True:
        resp = input(prompt).strip()
        if resp in validas:
            return resp
        print(f"  Opção inválida. Digite: {' / '.join(validas)}")


def ler_inteiro(prompt: str, minimo: int, maximo: int) -> int:
    while True:
        try:
            v = int(input(prompt).strip())
            if minimo <= v <= maximo:
                return v
            print(f"  Digite um número entre {minimo} e {maximo}.")
        except ValueError:
            print("  Entrada inválida. Digite um número.")


def perguntar_parcelas() -> int:
    print(f"\nValor do contrato imobiliário: {brl(Locacao.VALOR_CONTRATO)}")
    print(f"Pode ser parcelado em até {Locacao.MAX_PARCELAS}x")
    return ler_inteiro(
        f"Em quantas parcelas? (1 a {Locacao.MAX_PARCELAS}): ",
        1, Locacao.MAX_PARCELAS
    )


def gerar_csv(aluguel: float, parcela_contrato: float, parcelas: int):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome = f"orcamento_{timestamp}.csv"
    with open(nome, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Mês", "Aluguel (R$)", "Parcela Contrato (R$)", "Total (R$)"])
        for mes in range(1, 13):
            parc  = parcela_contrato if mes <= parcelas else 0.0
            total = aluguel + parc
            writer.writerow([f"Mês {mes:02d}", f"{aluguel:.2f}", f"{parc:.2f}", f"{total:.2f}"])
    print(f"  Arquivo salvo: {os.path.abspath(nome)}")


def preparar_casa():
    print("\n--- Casa ---")
    quarto = ler_opcao(
        "Deseja adicionar um 2º quarto? (+R$ 250,00/mês)\n  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )
    vaga = ler_opcao(
        "Deseja adicionar uma vaga de garagem? (+R$ 300,00/mês)\n  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )
    parcelas = perguntar_parcelas()

    locacao = Casa(segundo_quarto=(quarto == "1"), vaga_garagem=(vaga == "1"))
    aluguel, parcela = locacao.resumo(sem_filhos=False, parcelas=parcelas)
    perguntar_csv(aluguel, parcela, parcelas)


def preparar_apartamento():
    print("\n--- Apartamento ---")
    quarto = ler_opcao(
        "Deseja adicionar um 2º quarto? (+R$ 200,00/mês)\n  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )
    vaga = ler_opcao(
        "Deseja adicionar uma vaga de garagem? (+R$ 300,00/mês)\n  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )
    filhos = ler_opcao(
        "Possui filhos? (sem filhos = desconto de 5%)\n  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )
    parcelas = perguntar_parcelas()

    locacao = Apartamento(
        segundo_quarto=(quarto == "1"),
        vaga_garagem=(vaga == "1"),
        tem_filhos=(filhos == "1"),
    )
    aluguel, parcela = locacao.resumo(sem_filhos=False, parcelas=parcelas)
    perguntar_csv(aluguel, parcela, parcelas)


def preparar_estudio():
    print("\n--- Estúdio ---")
    pacote = ler_opcao(
        f"Deseja adicionar o pacote de estacionamento? (2 vagas por {brl(Estudio.VAGA_PADRAO)})\n"
        "  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )

    vagas_extras = -1
    if pacote == "1":
        vagas_extras = 0
        adicional = ler_opcao(
            f"Deseja adicionar vagas extras? ({brl(Estudio.VAGA_EXTRA)} cada)\n"
            "  1 - Sim  2 - Não\n> ",
            ["1", "2"]
        )
        if adicional == "1":
            vagas_extras = ler_inteiro("Quantas vagas extras? ", 1, 20)

    parcelas = perguntar_parcelas()

    locacao  = Estudio(vagas_extras=vagas_extras)
    aluguel, parcela = locacao.resumo(sem_filhos=False, parcelas=parcelas)
    perguntar_csv(aluguel, parcela, parcelas)


def perguntar_csv(aluguel: float, parcela: float, parcelas: int):
    resp = ler_opcao(
        "Deseja exportar o orçamento de 12 meses para CSV?\n  1 - Sim  2 - Não\n> ",
        ["1", "2"]
    )
    if resp == "1":
        gerar_csv(aluguel, parcela, parcelas)

def main():
    while True:
        print("\n--- Gerador de Orçamento de Aluguel ---")
        print("Registrar nova locação\n")
        print("Que é o tipo de imóvel?")
        print("  1 - Casa")
        print("  2 - Apartamento")
        print("  3 - Estúdio")
        print("  0 - Sair")

        opcao = ler_opcao("> ", ["0", "1", "2", "3"])

        match opcao:
            case "1": preparar_casa()
            case "2": preparar_apartamento()
            case "3": preparar_estudio()
            case "0":
                break

main()
