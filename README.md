# Solução de Mensageria Distribuída Segura

Este projeto consiste em um middleware de mensageria distribuída que implementa conceitos fundamentais de coordenação, sincronização e segurança. A solução foi projetada para garantir a ordenação causal de mensagens em um ambiente assíncrono, exclusão mútua distribuída para recursos compartilhados e proteção de dados ponta a ponta.

## 🚀 Objetivo
Desenvolver um sistema distribuído robusto baseado nas lições do livro **Deitel (Capítulo 17)**, integrando mecanismos de segurança para troca de mensagens em rede.

## 🛠️ Tecnologias Utilizadas
- **Python 3**: Linguagem base para a implementação dos nós e do servidor.
- **Sockets (TCP/IP)**: Comunicação entre os componentes.
- **JSON**: Estruturação dos pacotes de dados e metadados.
- **Biblioteca Cryptography**: Implementação de criptografia híbrida (AES + RSA) e hashing (SHA-256).

## 🧠 Conceitos Implementados (Base Deitel)
O sistema foi construído sobre três pilares principais de sistemas distribuídos:

1.  **Ordenação Total e Causal (Cap 17.4)**: Utilização de **Relógios Lógicos de Lamport** para carimbar cada evento, permitindo que o sistema ordene as mensagens corretamente independentemente de atrasos na rede.
2.  **Exclusão Mútua Distribuída (Cap 17.5)**: Implementação do **Algoritmo de Agrawala e Ricart** para coordenar o acesso ao log de auditoria, garantindo que as escritas sejam sequenciais e livres de condições de corrida.
3.  **Prevenção de Deadlocks (Cap 17.6)**: Uso da estratégia **Wait-Die (Esperar-Morrer)** baseada na idade do processo para identificar e quebrar esperas circulares automaticamente.

## 🔒 Segurança
O sistema reaproveita módulos de segurança de alto nível para garantir:
- **Confidencialidade**: Payload cifrado com AES.
- **Privacidade**: Chaves AES protegidas via RSA.
- **Integridade**: Verificação via Hash SHA-256 para cada mensagem consumida.

## 📂 Estrutura do Projeto
- `messageBuffer.py`: O hub central responsável pelo roteamento e log de auditoria.
- `Node.py`: A classe principal que representa os clientes (Produtores e Consumidores).
- `criptografia.py`: Módulo auxiliar com as funções de cifragem e hash.
- `log.txt`: Arquivo simples onde as transações são registradas para conferência.

## 📖 Como Executar
1. Certifique-se de ter a biblioteca necessária: `pip install cryptography`
2. Inicie o servidor: `python messageBuffer.py`
3. Inicie as instâncias dos nós conforme os roteiros de teste disponibilizados.
