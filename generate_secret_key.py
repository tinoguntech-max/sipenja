#!/usr/bin/env python3
"""
Script untuk generate SECRET_KEY yang aman untuk Flask application
"""

import secrets
import os

def generate_secret_key():
    """Generate a secure random secret key"""
    return secrets.token_hex(32)

def create_env_file():
    """Create .env file with generated secret key"""
    env_file = '.env'
    
    if os.path.exists(env_file):
        response = input(f'{env_file} sudah ada. Overwrite? (y/n): ')
        if response.lower() != 'y':
            print('Dibatalkan.')
            return
    
    secret_key = generate_secret_key()
    
    env_content = f"""# Flask Configuration
SECRET_KEY={secret_key}
FLASK_ENV=development
HTTPS_ENABLED=False
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print(f'✓ File {env_file} berhasil dibuat!')
    print(f'✓ SECRET_KEY: {secret_key}')
    print('\nPenting:')
    print('1. Jangan commit file .env ke Git!')
    print('2. Tambahkan .env ke .gitignore')
    print('3. Untuk production, set FLASK_ENV=production')
    print('4. Untuk HTTPS, set HTTPS_ENABLED=True')

if __name__ == '__main__':
    print('=' * 60)
    print('Generate SECRET_KEY untuk Flask Application')
    print('=' * 60)
    print()
    
    choice = input('Pilih:\n1. Generate dan buat file .env\n2. Hanya tampilkan SECRET_KEY\n\nPilihan (1/2): ')
    
    if choice == '1':
        create_env_file()
    elif choice == '2':
        secret_key = generate_secret_key()
        print(f'\nSECRET_KEY: {secret_key}')
        print('\nCopy key di atas dan tambahkan ke file .env Anda')
    else:
        print('Pilihan tidak valid.')
