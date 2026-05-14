import socket
import threading
from datetime import datetime

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

HOST = "127.0.0.1"
PORT = 12345


class ChatClient:
    def __init__(self):
        # Створюємо TCP клієнт
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect((HOST, PORT))

        # Основне вікно GUI
        self.window = tk.Tk()
        self.window.title("Socket Chat")
        self.window.geometry("500x500")

        # Вибір nickname перед стартом чату
        self.nickname = self.ask_nickname()

        # Створення UI
        self.create_widgets()

        # Потік для отримання повідомлень (щоб UI не "зависав")
        receive_thread = threading.Thread(
            target=self.receive_messages,
            daemon=True
        )
        receive_thread.start()

        # Коректне закриття вікна
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        self.window.mainloop()

    def ask_nickname(self):
        """
        Окреме вікно для введення імені користувача.
        """
        nickname_window = tk.Toplevel()
        nickname_window.title("Nickname")
        nickname_window.geometry("300x120")
        nickname_window.grab_set()  # блокує головне вікно

        tk.Label(
            nickname_window,
            text="Enter your nickname:"
        ).pack(pady=10)

        nickname_entry = tk.Entry(nickname_window)
        nickname_entry.pack(pady=5)
        nickname_entry.focus()

        result = {"nickname": ""}

        def submit():
            result["nickname"] = nickname_entry.get().strip()
            if result["nickname"]:
                nickname_window.destroy()

        tk.Button(
            nickname_window,
            text="OK",
            command=submit
        ).pack(pady=10)

        nickname_entry.bind("<Return>", lambda event: submit())

        self.window.wait_window(nickname_window)

        return result["nickname"]

    def create_widgets(self):
        """
        UI: історія чату + поле вводу + кнопка
        """

        # Вікно історії повідомлень (тільки читання)
        self.chat_area = ScrolledText(
            self.window,
            state="disabled",
            wrap="word"
        )
        self.chat_area.pack(
            padx=10,
            pady=10,
            fill="both",
            expand=True
        )

        # Нижня панель
        bottom_frame = tk.Frame(self.window)
        bottom_frame.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        # БАГАТОРЯДКОВЕ поле вводу (Text замість Entry)
        self.message_entry = tk.Text(
            bottom_frame,
            height=3,
            wrap="word"
        )
        self.message_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        # Enter → відправка
        self.message_entry.bind("<Return>", self.send_message)

        # Кнопка Send
        send_button = tk.Button(
            bottom_frame,
            text="Send",
            command=self.send_message
        )
        send_button.pack(side="right")

    def add_message(self, message):
        """
        Додає повідомлення в чат (тільки читання).
        """
        self.chat_area.config(state="normal")
        self.chat_area.insert("end", message + "\n")
        self.chat_area.config(state="disabled")
        self.chat_area.yview("end")

    def send_message(self, event=None):
        """
        Відправка повідомлення на сервер.
        """

        # Text widget читається так
        message = self.message_entry.get("1.0", "end").strip()

        if not message:
            return "break"

        # Формуємо повідомлення
        current_time = datetime.now().strftime("%H:%M")
        full_message = f"[{current_time}] {self.nickname}: {message}"

        try:
            # Відправляємо на сервер
            self.client.send(full_message.encode("utf-8"))

            # Показуємо у себе локально
            self.add_message(full_message)

        except:
            self.add_message("Connection error")

        # Очищення поля вводу
        self.message_entry.delete("1.0", "end")

        # ВАЖЛИВО: щоб Enter не переносив рядок
        return "break"

    def receive_messages(self):
        """
        Отримання повідомлень від сервера (окремий потік).
        """
        while True:
            try:
                message = self.client.recv(1024).decode("utf-8")

                if not message:
                    break

                # Tkinter не можна оновлювати з іншого потоку
                self.window.after(
                    0,
                    lambda msg=message: self.add_message(msg)
                )

            except:
                break

    def close(self):
        """
        Закриття програми.
        """
        try:
            self.client.close()
        except:
            pass

        self.window.destroy()


if __name__ == "__main__":
    ChatClient()
