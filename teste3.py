import time
import threading
from Node import Node

print("--- INICIANDO TESTE 3: Prevenção de Deadlock (Wait-Die) ---")

# A idade do processo é definida pela ordem de criação.
node_velho = Node('VELHO')
time.sleep(2) # Garante que este nó tem um timestamp temporal menor (é mais velho)
node_novo = Node('NOVO')

time.sleep(1)

def segurar_sc_velho(node):
    node.request_critical_section(2)
    print(f"[{node.node_id}] Pegou a Seção Crítica. Segurando por 5 segundos...")
    time.sleep(5)
    node.release_critical_section()

def tentar_sc_novo(node):
    print(f"[{node.node_id}] Tentando acessar a SC enquanto o VELHO segura...")
    node.request_critical_section(2)
    node.release_critical_section()

# O nó mais velho domina o recurso primeiro
t1 = threading.Thread(target=segurar_sc_velho, args=(node_velho,))
t1.start()

time.sleep(1) # Garante que o velho já dominou a SC

# O nó mais novo tenta pedir a SC para o velho
t2 = threading.Thread(target=tentar_sc_novo, args=(node_novo,))
t2.start()

t1.join()
t2.join()
print("--- FIM DO TESTE 3 ---")