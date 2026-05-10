# ==============================================================================
# MessageBuffer.py (Servidor / Roteamento)
# ==============================================================================

import socket
import threading
import json
import time

class MessageBuffer:
    def __init__(self, host='localhost', port=25000):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((host, port))
        self.server.listen(10)
        
        self.clients = {}
        self.channels = {}
        
        # lock local do servidor para evitar que duas threads de rede 
        # tentem gravar no arquivo de log no mesmo exato milissegundo.
        # (exclusão mútua distribuída).
        self.log_file_lock = threading.Lock()
        
        print(f"[Buffer] Inicializado em {host}:{port}")

    def handle_client(self, conn, addr):
        node_id = None
        try:
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                
                msg = json.loads(data.decode('utf-8'))
                msg_type = msg.get('type')
                
                # 1. registro de cliente
                if msg_type == 'REGISTER':
                    node_id = msg['node_id']
                    self.clients[node_id] = conn
                    print(f"[Buffer] Nó registrado: {node_id}")
                
                # 2. inscrição em canais (multicast)
                elif msg_type == 'SUBSCRIBE':
                    channel = msg['channel']
                    if channel not in self.channels:
                        self.channels[channel] = []
                    if node_id not in self.channels[channel]:
                        self.channels[channel].append(node_id)
                    print(f"[Buffer] {node_id} inscrito no canal {channel}")
                
                # 3. roteamento: UNICAST
                elif msg_type == 'UNICAST':
                    target = msg.get('target')
                    if target in self.clients:
                        self.clients[target].send(data)
                
                # 4. roteamento: MULTICAST
                elif msg_type == 'MULTICAST':
                    channel = msg.get('channel')
                    if channel in self.channels:
                        for sub in self.channels[channel]:
                            if sub != node_id and sub in self.clients:
                                self.clients[sub].send(data)
                
                # 5. roteamento: BROADCAST
                elif msg_type in ['BROADCAST', 'REQUEST_MUTEX', 'REPLY_MUTEX']:
                    for client_id, client_conn in self.clients.items():
                        # ao fazer broadcast de exclusão mútua, não envia para si mesmo
                        if client_id != node_id or msg_type == 'REPLY_MUTEX':
                            # se for REPLY, envia apenas para o alvo específicado
                            if msg_type == 'REPLY_MUTEX' and client_id != msg['target']:
                                continue
                            client_conn.send(data)

                # 6. gravação do log de auditoria
                elif msg_type == 'WRITE_LOG':
                    with self.log_file_lock:
                        with open('log.txt', 'a') as f:
                            log_entry = (
                                f"PRODUTOR: {msg['producer']} (T:{msg['t_prod']}) -> "
                                f"CONSUMIDOR: {msg['consumer']} (T:{msg['t_cons']}) | "
                                f"HASH_VERIFICADO: {msg['hash_ok']}\n"
                            )
                            f.write(log_entry)
                        print(f"[Buffer] Log registrado: {log_entry.strip()}")

        except Exception as e:
            print(f"[Buffer] Erro na conexão com {node_id}: {e}")
        finally:
            if node_id in self.clients:
                del self.clients[node_id]
            conn.close()

    def start(self):
        while True:
            conn, addr = self.server.accept()
            threading.Thread(target=self.handle_client, args=(conn, addr)).start()

if __name__ == "__main__":
    buffer = MessageBuffer()
    buffer.start()