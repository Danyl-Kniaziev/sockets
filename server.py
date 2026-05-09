import socket

# створюємо socket (IPv4 + TCP)
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# прив'язуємо до адреси і порту
server.bind(("localhost", 5001))

# починаємо слухати підключення
server.listen(1)

print("Сервер запущено...")

# чекаємо клієнта
client_socket, addr = server.accept()
print("Підключено:", addr)

# отримуємо дані
data = client_socket.recv(1024)
message = data.decode("utf-8")

print("Отримано:", message)

# відправляємо відповідь
client_socket.send("Привіт від сервера".encode("utf-8"))

# закриваємо з'єднання
client_socket.close()
server.close()
