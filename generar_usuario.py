import bcrypt

username = "admin"
password = "Admin123"

hash_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

print("Usuario:", username)
print("Password:", password)
print("Hash:", hash_password.decode())