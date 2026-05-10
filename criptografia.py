from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.backends import default_backend
import os

# ==============================
# 1. GERAR CHAVES (RSA)
# ==============================

def gerar_chaves():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()
    return private_key, public_key


# ==============================
# 2. CRIPTOGRAFIA SIMÉTRICA (AES)
# ==============================

def criptografar_mensagem(mensagem, chave):
    iv = os.urandom(16)

    padder = sym_padding.PKCS7(128).padder()
    mensagem_padded = padder.update(mensagem.encode()) + padder.finalize()

    cipher = Cipher(algorithms.AES(chave), modes.CBC(iv))
    encryptor = cipher.encryptor()
    criptografado = encryptor.update(mensagem_padded) + encryptor.finalize()

    return iv, criptografado


def descriptografar_mensagem(iv, criptografado, chave):
    cipher = Cipher(algorithms.AES(chave), modes.CBC(iv))
    decryptor = cipher.decryptor()
    mensagem_padded = decryptor.update(criptografado) + decryptor.finalize()

    unpadder = sym_padding.PKCS7(128).unpadder()
    mensagem = unpadder.update(mensagem_padded) + unpadder.finalize()

    return mensagem.decode()


# ==============================
# 3. CRIPTOGRAFAR CHAVE (RSA)
# ==============================

def criptografar_chave(chave, public_key):
    return public_key.encrypt(
        chave,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )


def descriptografar_chave(chave_criptografada, private_key):
    return private_key.decrypt(
        chave_criptografada,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )


# ==============================
# 4. HASH (INTEGRIDADE)
# ==============================

def gerar_hash(mensagem):
    digest = hashes.Hash(hashes.SHA256())
    digest.update(mensagem.encode())
    return digest.finalize()


# ==============================
# 5. SIMULAÇÃO DO ENVIO
# ==============================

# Usuário A e B geram chaves
priv_A, pub_A = gerar_chaves()
priv_B, pub_B = gerar_chaves()

mensagem_original = "Oi, isso é uma mensagem secreta!"

# Gera chave simétrica
chave_simetrica = os.urandom(32)

# Criptografa mensagem
iv, mensagem_criptografada = criptografar_mensagem(mensagem_original, chave_simetrica)

# Criptografa chave com chave pública do destinatário
chave_criptografada = criptografar_chave(chave_simetrica, pub_B)

# Gera hash
hash_original = gerar_hash(mensagem_original)

print("Mensagem enviada (criptografada):", mensagem_criptografada)

# ==============================
# RECEBIMENTO
# ==============================

# Destinatário descriptografa chave
chave_recuperada = descriptografar_chave(chave_criptografada, priv_B)

# Descriptografa mensagem
mensagem_recebida = descriptografar_mensagem(iv, mensagem_criptografada, chave_recuperada)

# Gera hash novamente
hash_recebido = gerar_hash(mensagem_recebida)

print("Mensagem recebida:", mensagem_recebida)

# Verificação de integridade
if hash_original == hash_recebido:
    print("Integridade verificada!")
else:
    print("Mensagem alterada!")