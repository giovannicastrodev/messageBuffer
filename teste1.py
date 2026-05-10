import time
from Node import Node

print("--- INICIANDO TESTE 1: Roteamento e Lamport ---")

# Instanciando os nós
nodeA = Node('A')
nodeB = Node('B')
nodeC = Node('C')

time.sleep(1) # Aguarda as conexões com o Buffer

# Nó A envia uma mensagem segura para o Nó B
texto_a_para_b = "Fala B, aqui é o A. Tudo limpo?"
nodeA.send_secure_unicast('B', texto_a_para_b, nodeB.pub_key)

time.sleep(1) # Dá um tempo para o relógio lógico atualizar

# Nó B responde ao Nó C (repare como o relógio do B já estará maior por ter recebido a msg de A)
texto_b_para_c = "Avisando o C que o A mandou mensagem."
nodeB.send_secure_unicast('C', texto_b_para_c, nodeC.pub_key)

time.sleep(2) # Aguarda as threads finalizarem a gravação no log
print("--- FIM DO TESTE 1 ---")