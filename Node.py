import socket
import threading
import json
import time
import os
# importando as funções do criptografia.py do projeto criado na matéria de sgi
from criptografia import gerar_chaves, criptografar_mensagem, descriptografar_mensagem, criptografar_chave, descriptografar_chave, gerar_hash

class Node:
    def __init__(self, node_id, host='localhost', port=25000):
        self.node_id = node_id
        
        # deitel 17.6: prevenção de deadlock (wait-die)
        # process_age atua como a idade do processo para prioridade
        self.process_age = time.time() 
        
        # deitel 17.4: relógio lógico escalar de lamport
        self.logical_clock = 0
        self.clock_lock = threading.Lock()
        
        # deitel 17.5: variáveis de estado do agrawala-ricart
        self.requesting_mutex = False
        self.mutex_timestamp = 0
        self.replies_needed = 0
        self.deferred_replies = []
        self.mutex_condition = threading.Condition()
        
        self.priv_key, self.pub_key = gerar_chaves()
        self.known_public_keys = {}
        
        self.conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.conn.connect((host, port))
        
        self.send_msg({'type': 'REGISTER', 'node_id': self.node_id})
        threading.Thread(target=self.listen_buffer, daemon=True).start()

    def tick(self):
        """incrementa o relógio lógico local para eventos internos."""
        with self.clock_lock:
            self.logical_clock += 1
            return self.logical_clock

    def sync_clock(self, received_timestamp):
        """deitel 17.4: max(relógio local, relógio recebido) + 1"""
        with self.clock_lock:
            self.logical_clock = max(self.logical_clock, received_timestamp) + 1
            return self.logical_clock

    def send_msg(self, payload):
        self.conn.send(json.dumps(payload).encode('utf-8'))

    # módulo de exclusão mútua (agrawala-ricart)
    def request_critical_section(self, total_nodes_in_network):
        """solicita acesso exclusivo para escrever no log"""
        with self.mutex_condition:
            self.requesting_mutex = True
            self.mutex_timestamp = self.tick()
            self.replies_needed = total_nodes_in_network - 1 
            
            print(f"[{self.node_id}] solicitando sc (timestamp: {self.mutex_timestamp})")
            
            req = {
                'type': 'REQUEST_MUTEX',
                'node_id': self.node_id,
                'timestamp': self.mutex_timestamp,
                'process_age': self.process_age
            }
            self.send_msg(req)
            
            # trava a thread até receber todos os replies
            while self.replies_needed > 0:
                self.mutex_condition.wait()
                
            print(f"[{self.node_id}] permissão concedida. entrando na sc.")

    def release_critical_section(self):
        """libera a seção crítica e envia os replies adiados"""
        with self.mutex_condition:
            self.requesting_mutex = False
            for target in self.deferred_replies:
                self.send_msg({
                    'type': 'REPLY_MUTEX',
                    'node_id': self.node_id,
                    'target': target
                })
            self.deferred_replies.clear()
            print(f"[{self.node_id}] saiu da sc e liberou requisições pendentes.")

    def listen_buffer(self):
        while True:
            data = self.conn.recv(4096)
            if not data:
                break
            
            msg = json.loads(data.decode('utf-8'))
            msg_type = msg.get('type')
            
            if 'timestamp' in msg:
                self.sync_clock(msg['timestamp'])

            # lógica agrawala-ricart
            if msg_type == 'REQUEST_MUTEX':
                req_ts = msg['timestamp']
                req_id = msg['node_id']
                req_age = msg['process_age']
                
                with self.mutex_condition:
                    # deitel 17.6: prevenção de deadlock (wait-die)
                    # se o requisitante for mais novo, ele morre (espera)
                    if self.requesting_mutex and req_age > self.process_age:
                        print(f"[{self.node_id}] deadlock evitado (wait-die). atrasando nó {req_id}")
                        self.deferred_replies.append(req_id)
                        continue

                    # agrawala-ricart clássico
                    if not self.requesting_mutex:
                        self.send_msg({'type': 'REPLY_MUTEX', 'target': req_id, 'node_id': self.node_id})
                    else:
                        # empate na sc: vence o menor timestamp
                        if req_ts < self.mutex_timestamp or (req_ts == self.mutex_timestamp and req_id < self.node_id):
                            self.send_msg({'type': 'REPLY_MUTEX', 'target': req_id, 'node_id': self.node_id})
                        else:
                            self.deferred_replies.append(req_id)
            
            elif msg_type == 'REPLY_MUTEX':
                if msg.get('target') == self.node_id:
                    with self.mutex_condition:
                        self.replies_needed -= 1
                        if self.replies_needed == 0:
                            self.mutex_condition.notify()

            elif msg_type == 'UNICAST':
                print(f"\n[{self.node_id}] recebeu mensagem de {msg['producer']}")
                
                # etapa de descriptografia e validação (nadine)
                chave_simetrica = descriptografar_chave(msg['enc_key'].encode('latin-1'), self.priv_key)
                texto_claro = descriptografar_mensagem(msg['iv'].encode('latin-1'), msg['enc_msg'].encode('latin-1'), chave_simetrica)
                
                hash_recebido = gerar_hash(texto_claro)
                hash_ok = (hash_recebido == msg['hash_original'].encode('latin-1'))
                
                # carimbo lógico do consumo
                t_cons = self.tick() 
                print(f"[{self.node_id}] decifrada: '{texto_claro}' | integridade: {hash_ok}")
                
                self.request_critical_section(total_nodes_in_network=3)
                
                self.send_msg({
                    'type': 'WRITE_LOG',
                    'producer': msg['producer'],
                    't_prod': msg['timestamp'],
                    'consumer': self.node_id,
                    't_cons': t_cons,
                    'hash_ok': hash_ok
                })
                
                self.release_critical_section()

    def send_secure_unicast(self, target_id, plain_text, target_pub_key):
        """processo de criptografia e roteamento unicast"""
        t_prod = self.tick()
        
        chave_simetrica = os.urandom(32)
        iv, enc_msg = criptografar_mensagem(plain_text, chave_simetrica)
        enc_key = criptografar_chave(chave_simetrica, target_pub_key)
        hash_original = gerar_hash(plain_text)
        
        payload = {
            'type': 'UNICAST',
            'target': target_id,
            'producer': self.node_id,
            'timestamp': t_prod,
            # encoding em latin-1 necessário pois json não suporta bytes crus
            'enc_msg': enc_msg.decode('latin-1'),
            'iv': iv.decode('latin-1'),
            'enc_key': enc_key.decode('latin-1'),
            'hash_original': hash_original.decode('latin-1')
        }
        
        self.send_msg(payload)
        print(f"[{self.node_id}] mensagem enviada para {target_id} (timestamp: {t_prod})")