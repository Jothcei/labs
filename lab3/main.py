import tkinter as tk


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
    window.mainloop()


if __name__ == "__main__":
    main()