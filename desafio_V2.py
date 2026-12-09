# Imports:
import json
import os
import textwrap
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path

ROOT_PATH = Path(__file__).parent


def pausar_e_limpar():
    input("\nPressione ENTER para continuar...")
    os.system("cls" if os.name == 'nt' else "clear")


# Classes de Infraestrutura e Abstração:
class ContasIterador:
    def __init__(self, contas):
        self.contas = contas
        self._indice = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._indice < len(self.contas):
            conta = self.contas[self._indice]
            self._indice += 1
            return conta
        raise StopIteration


class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            }
        )

    def gerar_relatorio(self, tipo_transacao=None):
        for transacao in self._transacoes:
            if tipo_transacao is None or transacao["tipo"].lower(
            ) == tipo_transacao.lower():
                yield transacao

    def transacoes_do_dia(self):
        data_atual = datetime.now(timezone.utc).date()
        return [
            transacao
            for transacao in self._transacoes
            if datetime.strptime(transacao["data"], "%d-%m-%Y %H:%M:%S").date(
            ) == data_atual
        ]

    def to_dict(self):
        return {"transacoes": self._transacoes}

    @classmethod
    def from_dict(cls, data):
        historico = cls()
        historico._transacoes = data.get("transacoes", [])
        return historico


class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass


class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)


class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)


# Classes de Modelo (Domínio):
class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        if len(conta.historico.transacoes_do_dia()) >= 2:
            print("\n@@@ Excedeu o número de transações para hoje! @@@")
            return
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)


class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf

    def to_dict(self):
        return {
            "nome": self.nome,
            "cpf": self.cpf,
            "endereco": self.endereco,
            "data_nascimento": self.data_nascimento,
            "contas": [conta.to_dict() for conta in self.contas]
        }

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}: ({self.cpf})>"


class Conta:
    def __init__(self, numero, cliente, agencia="0001"):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = agencia
        self._cliente = cliente
        self._historico = Historico()

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico

    def sacar(self, valor):
        if valor > self._saldo:
            print("\n@@@ Operação falhou! Vocâo não tem saldo suficiente. @@@")
        elif valor > 0:
            self._saldo -= valor
            print("\n=== Saque realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! Valor informando é inválido. @@@")
        return False

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print("\n=== Depósito realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! Valor informado é inválido. @@@")
        return False

    def to_dict(self):
        return {
            "numero": self._numero,
            "agencia": self._agencia,
            "saldo": self._saldo,
            "cpf_cliente": self._cliente.cpf,
            "historico": self._historico.to_dict()
        }

    @classmethod
    def from_dict(cls, data, cliente):
        conta = cls(
            numero=data["numero"],
            cliente=cliente,
            agencia=data.get("agencia", "0001"),
        )
        conta._saldo = data["saldo"]
        conta._historico = Historico.from_dict(data.get("historico", {}))
        return conta


class ContaCorrente(Conta):
    def __init__(
            self,
            numero,
            cliente,
            agencia="0001",
            limite=500,
            limite_saques=3):
        super().__init__(numero, cliente, agencia=agencia)
        self._limite = limite
        self._limite_saques = limite_saques

    def sacar(self, valor):
        numero_saques = len(
            [
                transacao
                for transacao in self.historico.transacoes
                if transacao["tipo"] == Saque.__name__
            ]
        )

        if valor > self._limite:
            print("\n@@@ Operação falhou! Valor do saque excede o limite. @@@")
        elif numero_saques >= self._limite_saques:
            print("\n@@@ Operação falhou! Número de saques excedido. @@@")
        else:
            return super().sacar(valor)
        return False

    @classmethod
    def nova_conta(cls, cliente, numero, agencia="0001"):
        return cls(numero, cliente, agencia=agencia)

    def __repre__(self):
        return f"""\
            <{self.__class__.__name__}:
            ('{self.agencia}',
            '{self.numero}',
            '{self.cliente.nome}')>
        """

    def __str__(self):
        return f"""\
            Agência:\t{self.agencia}
            C/C:\t\t{self.numero}
            Titular:\t{self.cliente.nome}
        """


# Decoradores:
def log_transacao(func):
    def envelope(*args, **kwargs):
        resultado = func(*args, **kwargs)
        data_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(ROOT_PATH / "log.txt", "a", encoding="utf-8") as arquivo:
            arquivo.write(
                f"[{data_hora}] Função '{
                    func.__name__}' executada com argumentos {
                        args} e {kwargs}. "
                f"Retornou {resultado}\n"
            )
        return resultado
    return envelope


# Funções de Apoio (Lógica de Negócio):
def filtrar_cliente(cpf, clientes):
    clientes_filtrados = [
        cliente for cliente in clientes if cliente.cpf == cpf]
    return clientes_filtrados[0] if clientes_filtrados else None


def recuperar_conta_cliente(cliente):
    if not cliente.contas:
        print("\n@@@ Cliente não possui conta cadastrada! @@@")
        return None
    return cliente.contas[0]


def salvar_dados(clientes, nome_arquivo="dados_banco.json"):
    dados = [cliente.to_dict() for cliente in clientes]
    with open(nome_arquivo, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)


def carregar_dados(nome_arquivo="dados_banco.json"):
    try:
        with open(nome_arquivo, "r", encoding="utf-8") as f:
            lista_dados = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return [], []

    clientes = []
    contas = []

    for d_cliente in lista_dados:
        cliente = PessoaFisica(
            d_cliente['nome'],
            d_cliente['data_nascimento'],
            d_cliente['cpf'],
            d_cliente['endereco'],
            )
        clientes.append(cliente)

        for d_conta in d_cliente.get('contas', []):
            conta = ContaCorrente.from_dict(d_conta, cliente)
            contas.append(conta)
            cliente.adicionar_conta(conta)

    return clientes, contas


# Funções de Interface de Usuário:
@log_transacao
def depositar(clientes):
    cpf = input("Informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não encontrado! @@@")
        return

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return

    valor = float(input("Informe o valor do depósito: "))
    cliente.realizar_transacao(conta, Deposito(valor))


@log_transacao
def sacar(clientes):
    cpf = input("Informe o CPF do cliente: ").strip()
    cliente = filtrar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não encontrado! @@@")
        return

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return

    valor = float(input("Informe o valor do saque: "))
    cliente.realizar_transacao(conta, Saque(valor))


@log_transacao
def exibir_extrato(clientes):
    cpf = input("Informe o CPF do cliente: ")
    cliente = filtrar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não encontrado! @@@")
        return

    conta = recuperar_conta_cliente(cliente)
    if not conta:
        return

    print("\n================= Extrato ==============")
    extrato = ""
    tem_transacao = False
    for transacao in conta.historico.gerar_relatorio():
        tem_transacao = True
        extrato += f"\n{transacao['data']}\n{
            transacao['tipo']}:\n\tR$ {transacao['valor']:.2f}"

    if not tem_transacao:
        extrato = "Não foram realizadas movimentações"

    print(extrato)
    print(f"\nSaldo:\n\tR$ {conta.saldo:.2f}")
    print("\n========================================")


@log_transacao
def criar_cliente(clientes):
    cpf = input("Informe o CPF (somente números): ").strip()
    if filtrar_cliente(cpf, clientes):
        print("\n@@@ Já existe cliente com esse CPF! @@@")
        return

    nome = input("Informe o nome completo: ").strip()
    data_nascimento = input(
        "Informe a data de nascimento (dd-mm-aaaa): ").strip()
    endereco = input(
        "Informe o endereço (logradouro, nro - bairro - cidade / estado: "
        ).strip()

    cliente = PessoaFisica(
        nome=nome,
        data_nascimento=data_nascimento,
        cpf=cpf,
        endereco=endereco
        )
    clientes.append(cliente)
    print("\n=== Cliente criado com sucesso! ===")


@log_transacao
def criar_conta(numero_conta, clientes, contas):
    cpf = input("Informe o CPF do cliente: ").strip()
    cliente = filtrar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não encontrado, fluxo de criação encerrado! @@@")
        return

    agencia = input("Informe a agência (ENTER para '0001'): ").strip or "0001"
    conta = ContaCorrente.nova_conta(
        cliente=cliente,
        numero=numero_conta,
        agencia=agencia,
    )
    contas.append(conta)
    cliente.adicionar_conta(conta)

    print("\n=== Conta criada com sucesso! ===")


def listar_contas(contas):
    # TODO: alterar implementação, para utilizar a classe ContaIterador
    if not contas:
        print("\n@@@ Nenhuma conta cadastrada até o momento! @@@")
        return

    for conta in ContasIterador(contas):
        print("=" * 100)
        print(textwrap.dedent(str(conta)))


def menu():
    menu_texto = """\n
    ============== MENU =============
    [d]\tDepositar
    [s]\tSacar
    [e]\tExtrato
    [nc]\tNova Conta
    [nu]\tNovo Usuário
    [lc]\tListar Contas
    [q]\tSair
    =>
    """
    return input(textwrap.dedent(menu_texto)).strip().lower()


# Ponto de Entrada:
def main():
    clientes, contas = carregar_dados()

    while True:
        opcao = menu()

        if opcao == "d":
            depositar(clientes)
            salvar_dados(clientes)
            pausar_e_limpar()
        elif opcao == "s":
            sacar(clientes)
            salvar_dados(clientes)
            pausar_e_limpar()
        elif opcao == "e":
            exibir_extrato(clientes)
            pausar_e_limpar()
        elif opcao == "nu":
            criar_cliente(clientes)
            salvar_dados(clientes)
            pausar_e_limpar()
        elif opcao == "nc":
            numero_conta = len(contas) + 1
            criar_conta(numero_conta, clientes, contas)
            salvar_dados(clientes)
            pausar_e_limpar()
        elif opcao == "lc":
            listar_contas(contas)
            pausar_e_limpar()
        elif opcao == "q":
            print("\n=== encerrando o sistema. Até logo! ===")
            break
        else:
            print("\n@@@ Operação inválida, favor selecione uma operacao. @@@")
            pausar_e_limpar()


main()
