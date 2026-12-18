import tkinter as tk
import time

def main() -> None:
    window = tk.Tk()
    window.title("Таймер-секундомер")
    window.geometry("500x350")
    window.minsize(400, 300)

    # Главное меню приложения
    menu = tk.Menu(window)

    # Выбор режима
    mode_menu = tk.Menu(menu, tearoff=0)
    mode_menu.add_command(label="Секундомер")
    mode_menu.add_command(label="Таймер")
    menu.add_cascade(label="Режим", menu=mode_menu)

    # Настройка размера окна
    size_menu = tk.Menu(menu, tearoff=0)
    size_menu.add_command(
        label="Маленькое",
        command=lambda: window.geometry("400x300")
    )
    size_menu.add_command(
        label="Среднее",
        command=lambda: window.geometry("500x350")
    )
    size_menu.add_command(
        label="Большое",
        command=lambda: window.geometry("700x500")
    )
    menu.add_cascade(label="Размер окна", menu=size_menu)

    # Справка
    menu.add_command(label="Справка")

    window.config(menu=menu)

    # Название текущего режима
    mode_label = tk.Label(
        window, text="Секундомер", font=("Arial", 18)
    )
    mode_label.pack(pady=20)

    # Отображение времени
    time_label = tk.Label(
        window, text="00:00:00", font=("Arial", 40)
    )
    time_label.pack(pady=20)

    # Область для кнопок
    buttons_frame = tk.Frame(window)
    buttons_frame.pack(pady=15)

    start_button = tk.Button(
        buttons_frame, text="Старт", width=10, height=2
    )
    start_button.grid(row=0, column=0, padx=10)

    pause_button = tk.Button(
        buttons_frame, text="Пауза", width=10, height=2
    )
    pause_button.grid(row=0, column=1, padx=10)

    reset_button = tk.Button(
        buttons_frame, text="Сброс", width=10, height=2
    )
    reset_button.grid(row=0, column=2, padx=10)

    # Состояние секундомера
    running = False
    start_time = 0.0
    elapsed_time = 0.0
    update_id = None

    # Обновление времени на экране
    def update_time():
        nonlocal update_id

        current = elapsed_time + time.monotonic() - start_time
        seconds = int(current)

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60

        time_label.config(
            text=f"{hours:02}:{minutes:02}:{seconds:02}"
        )

        update_id = window.after(100, update_time)

    # Запуск секундомера
    def start():
        nonlocal running, start_time

        if not running:
            running = True
            start_time = time.monotonic()
            update_time()

    # Приостановка секундомера
    def pause():
        nonlocal running, elapsed_time

        if running:
            running = False
            elapsed_time += time.monotonic() - start_time
            window.after_cancel(update_id)

    # Сброс секундомера
    def reset():
        nonlocal elapsed_time

        pause()
        elapsed_time = 0.0
        time_label.config(text="00:00:00")

    # Подключение функций к кнопкам
    start_button.config(command=start)
    pause_button.config(command=pause)
    reset_button.config(command=reset)
    
    window.mainloop()


if __name__ == "__main__":
    main()