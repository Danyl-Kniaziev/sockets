import socket

# створюємо socket
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# підключаємось до сервера
client.connect(("127.0.0.1", 5001))

# надсилаємо повідомлення
client.send("Привіт сервер".encode("utf-8"))

# отримуємо відповідь
data = client.recv(1024)
message = data.decode("utf-8")

print("Відповідь сервера:", message)

# закриваємо
client.close()