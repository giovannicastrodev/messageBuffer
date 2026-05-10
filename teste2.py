import time
import threading
from Node import Node

print("--- INICIANDO TESTE 2: Exclusão Mútua ---")

nodeA = Node('A')
nodeB = Node('B')
time.sleep(1)

# Função que simula a requisição concorrente
def disputar_sc(node):
    print(f"-> Disparando requisição simultânea do nó {node.node_id}")
    node.request_critical_section(total_nodes_in_network=2)
    
    # Mantém a Seção Crítica ocupada por 3 segundos simulando uma escrita pesada
    print(f"+++ [{node.node_id}] GRAVANDO DADOS EXCLUSIVOS +++")
    time.sleep(3) 
    
    node.release_critical_section()

# Dispara as threads exatamente ao mesmo tempo
t1 = threading.Thread(target=disputar_sc, args=(nodeA,))
t2 = threading.Thread(target=disputar_sc, args=(nodeB,))

t1.start()
t2.start()

t1.join()
t2.join()
print("--- FIM DO TESTE 2 ---")