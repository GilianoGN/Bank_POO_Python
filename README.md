# 🏦 Sistema Bancário em Python (POO + Persistência JSON)

Aplicação de linha de comando (CLI) desenvolvida em Python que simula operações bancárias essenciais utilizando **Programação Orientada a Objetos (POO)**, **Iteradores**, **Geradores**, **Decoradores** e **persistência local em JSON**.

---

## 📋 Funcionalidades

* **Cadastro de Clientes (`[nu]`):** Registro de Pessoa Física (nome completo, CPF, data de nascimento e endereço) com validação de duplicidade por CPF.
* **Abertura de Conta Corrente (`[nc]`):** Criação de contas vinculadas a clientes cadastrados, com numeração sequencial e escolha de agência (padrão `0001`).
* **Depósito (`[d]`):** Adição de valores positivos ao saldo da conta com registro no histórico.
* **Saque (`[s]`):** Retirada de valores respeitando saldo disponível, limite por saque (`R$ 500,00`), limite diário de saques (`3`) e limite de transações diárias (`2`).
* **Extrato (`[e]`):** Exibição detalhada de todas as movimentações (data/hora, tipo e valor) e saldo atual utilizando gerador (`yield`).
* **Listagem de Contas (`[lc]`):** Percorre todas as contas cadastradas por meio de um iterador customizado (`ContasIterador`).
* **Persistência Automática:** Os dados de clientes, contas e históricos são salvos automaticamente em `dados_banco.json` e recarregados ao iniciar o sistema.
* **Auditoria de Operações:** Decorador `@log_transacao` registra data, hora, nome da função e parâmetros executados no arquivo `log.txt`.

---

## 🏗️ Arquitetura e Conceitos Aplicados

| Componente | Responsabilidade | Conceito Python / POO |
| :--- | :--- | :--- |
| `Cliente` / `PessoaFisica` | Representa o titular e gerencia suas contas e transações | Herança, Encapsulamento |
| `Conta` / `ContaCorrente` | Controla saldo, agência, número, saques e depósitos | Herança, Polimorfismo, `@property` |
| `Transacao` (`Saque`, `Deposito`) | Modela operações financeiras e atualiza o histórico | Classes Abstratas (`ABC`, `@abstractmethod`) |
| `Historico` | Armazena movimentações e filtra transações do dia | Geradores (`yield`), Manipulação de Datas |
| `ContasIterador` | Itera sobre a coleção de contas cadastradas | Protocolo Iterador (`__iter__`, `__next__`) |
| `@log_transacao` | Registra logs de execução das funções de interface | Decoradores, Manipulação de Arquivos |
| `salvar_dados` / `carregar_dados` | Serializa e desserializa objetos para JSON | Persistência de Dados (`json`, `pathlib`) |

---

## 📂 Estrutura de Arquivos

```text
├── desafio_V2.py       # Código-fonte principal da aplicação
├── dados_banco.json    # Arquivo gerado automaticamente com clientes, contas e extratos
├── log.txt             # Arquivo gerado automaticamente com o histórico de chamadas
└── README.md           # Documentação do projeto