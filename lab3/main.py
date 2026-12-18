import tkinter as tk
import time
from tkinter import messagebox
import math

def main() -> None:
    window = tk.Tk()
    window.title("Таймер-секундомер")
    window.geometry("500x350")
    window.minsize(400, 300)

    # Главное меню приложения
    menu = tk.Menu(window)

    # Выбор режима
    mode_menu = tk.Menu(menu, tearoff=0)
    mode_menu.add_command(
        label="Секундомер",
        command=lambda: switch_mode("stopwatch")
    )
    mode_menu.add_command(
        label="Таймер",
        command=lambda: switch_mode("timer")
    )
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

    # Справка по использованию приложения
    def show_help():
        messagebox.showinfo(
            "Справка",
            "Таймер-секундомер\n\n"
            "Секундомер отсчитывает время от нуля.\n"
            "Таймер выполняет обратный отсчёт.\n\n"
            "Старт — начать или продолжить отсчёт.\n"
            "Пауза — приостановить отсчёт.\n"
            "Сброс — обнулить время.\n\n"
            "Допустимые значения таймера:\n"
            "Часы — от 0 до 99.\n"
            "Минуты и секунды — от 0 до 59."
        )

    menu.add_command(label="Справка", command=show_help)

    window.config(menu=menu)

    # Общий контейнер для элементов интерфейса
    content = tk.Frame(window)
    content.pack(expand=True)

    # Название текущего режима
    mode_label = tk.Label(
        content, text="Секундомер", font=("Arial", 18)
    )
    mode_label.pack(pady=10)

    # Отображение времени
    time_label = tk.Label(
        content, text="00:00:00", font=("Arial", 40)
    )
    time_label.pack(pady=10)

    # Поля ввода времени для таймера
    input_frame = tk.Frame(content)

    tk.Label(
        input_frame, text="Часы", font=("Arial", 14)
    ).grid(row=0, column=0)

    tk.Label(
        input_frame, text="Минуты", font=("Arial", 14)
    ).grid(row=0, column=1)

    tk.Label(
        input_frame, text="Секунды", font=("Arial", 14)
    ).grid(row=0, column=2)

    hours_entry = tk.Entry(
        input_frame, width=5, justify="center", font=("Arial", 18)
    )
    hours_entry.grid(row=1, column=0, padx=20, pady=5)
    hours_entry.insert(0, "00")

    minutes_entry = tk.Entry(
        input_frame, width=5, justify="center", font=("Arial", 18)
    )
    minutes_entry.grid(row=1, column=1, padx=20, pady=5)
    minutes_entry.insert(0, "00")

    seconds_entry = tk.Entry(
        input_frame, width=5, justify="center", font=("Arial", 18)
    )
    seconds_entry.grid(row=1, column=2, padx=20, pady=5)
    seconds_entry.insert(0, "30")

        # Проверка ввода времени
    def validate_input(value):
        return value == "" or (value.isdecimal() and len(value) <= 2)

    validation = window.register(validate_input)

    for entry in (hours_entry, minutes_entry, seconds_entry):
        entry.config(
            validate="key",
            validatecommand=(validation, "%P")
        )

    # Область для кнопок
    buttons_frame = tk.Frame(content)
    buttons_frame.pack(pady=10)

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
    timer_duration = 0


    # Получение и проверка времени таймера
    def get_timer_duration():
        hours = int(hours_entry.get() or "0")
        minutes = int(minutes_entry.get() or "0")
        seconds = int(seconds_entry.get() or "0")

        if minutes > 59 or seconds > 59:
            raise ValueError("Минуты и секунды должны быть от 0 до 59.")

        if hours == 0 and minutes == 0 and seconds == 0:
            raise ValueError("Укажите время больше нуля.")

        return hours * 3600 + minutes * 60 + seconds

    
    # Обновление времени на экране
    def update_time():
        nonlocal update_id

        current = elapsed_time + (time.monotonic() - start_time)

        if mode == "stopwatch":
            seconds = int(current)
        else:
            remaining = timer_duration - current

            if remaining <= 0:
                reset()
                messagebox.showinfo("Таймер", "Время вышло!")
                return

            seconds = math.ceil(remaining)

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60

        time_label.config(
            text=f"{hours:02}:{minutes:02}:{seconds:02}"
        )

        update_id = window.after(100, update_time)
            
    # Запуск секундомера или таймера
    def start():
        nonlocal running, start_time, timer_duration

        if running:
            return

        if mode == "timer" and timer_duration == 0:
            try:
                timer_duration = get_timer_duration()
            except ValueError as error:
                messagebox.showerror("Ошибка", str(error))
                return

            for entry in (hours_entry, minutes_entry, seconds_entry):
                entry.config(state="disabled")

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

    # Сброс времени
    def reset():
        nonlocal elapsed_time, timer_duration

        pause()
        elapsed_time = 0.0
        timer_duration = 0

        time_label.config(text="00:00:00")

        for entry in (hours_entry, minutes_entry, seconds_entry):
            entry.config(state="normal")

    # Подключение функций к кнопкам
    start_button.config(command=start)
    pause_button.config(command=pause)
    reset_button.config(command=reset)

    # Переключение режимов работы
    mode = "stopwatch"

    def switch_mode(new_mode):
        nonlocal mode

        reset()
        mode = new_mode

        if mode == "timer":
            mode_label.config(text="Таймер")
            input_frame.pack(before=time_label)
            start_button.config(state="normal")
        else:
            mode_label.config(text="Секундомер")
            input_frame.pack_forget()
            start_button.config(state="normal")

    # Масштабирование интерфейса при изменении размера окна
    def resize_interface(event):
        if event.widget != window:
            return

        scale = min(event.width / 500, event.height / 350)

        mode_label.config(font=("Arial", int(18 * scale)))
        time_label.config(font=("Arial", int(40 * scale)))

        for widget in input_frame.winfo_children():
            if isinstance(widget, tk.Label):
                widget.config(font=("Arial", int(14 * scale)))
            elif isinstance(widget, tk.Entry):
                widget.config(font=("Arial", int(18 * scale)))

        for button in buttons_frame.winfo_children():
            button.config(font=("Arial", int(11 * scale)))

    window.bind("<Configure>", resize_interface)

    window.mainloop()


if __name__ == "__main__":
    main()