#!/usr/bin/env python3
from cryptography.fernet import Fernet
import os

class EncryptionManager:
    def __init__(self, key_file="secret.key"):
        self.key_file = key_file
        self.key = self.load_or_generate_key()
        self.cipher = Fernet(self.key)
    
    def load_or_generate_key(self):
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            return key
    
    def encrypt_message(self, message):
        """Encrypt a message"""
        if isinstance(message, str):
            message = message.encode()
        return self.cipher.encrypt(message)
    
    def decrypt_message(self, encrypted_message):
        """Decrypt a message"""
        return self.cipher.decrypt(encrypted_message).decode()
    
    def encrypt_file(self, file_path):
        """Encrypt a file"""
        if not os.path.exists(file_path):
            return None
        with open(file_path, 'rb') as f:
            data = f.read()
        encrypted = self.cipher.encrypt(data)
        encrypted_path = file_path + '.encrypted'
        with open(encrypted_path, 'wb') as f:
            f.write(encrypted)
        return encrypted_path
    
    def decrypt_file(self, encrypted_file_path):
        """Decrypt a file"""
        if not os.path.exists(encrypted_file_path):
            return None
        with open(encrypted_file_path, 'rb') as f:
            data = f.read()
        decrypted = self.cipher.decrypt(data)
        original_path = encrypted_file_path.replace('.encrypted', '')
        with open(original_path, 'wb') as f:
            f.write(decrypted)
        return original_path
