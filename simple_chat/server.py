import socket
import threading

# Локальний інтерфейс (можна підключатися тільки з цього ПК)
# Якщо хочеш доступ з мережі — буде "0.0.0.0"
HOST = "127.0.0.1"
PORT = 12345

# Список усіх підключених клієнтів
clients = []


def broadcast(message: bytes, sender=None):
    """
    Відправляє повідомлення всім клієнтам,
    окрім того, хто його надіслав.
    """
    for client in clients:
        if client != sender:
            try:
                client.send(message)
            except:
                # Якщо клієнт "помер" — прибираємо його
                clients.remove(client)
                client.close()


def handle_client(client_socket):
    """
    Обробка одного клієнта в окремому потоці.
    """
    while True:
        try:
            message = client_socket.recv(1024)

            # Якщо клієнт відключився
            if not message:
                break

            broadcast(message, client_socket)

        except:
            break

    # Очищення після відключення
    if client_socket in clients:
        clients.remove(client_socket)

    client_socket.close()


def start_server():
    """
    Запуск TCP серверу.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Прив’язуємо сервер до адреси і порту
    server.bind((HOST, PORT))

    # Максимальна черга підключень
    server.listen()

    print(f"Server started on {HOST}:{PORT}")

    while True:
        # Приймаємо нове підключення
        client_socket, address = server.accept()

        print(f"New connection: {address}")

        clients.append(client_socket)

        # Для кожного клієнта створюємо окремий потік
        thread = threading.Thread(
            target=handle_client,
            args=(client_socket,),
            daemon=True
        )
        thread.start()


if __name__ == "__main__":
    start_server()
