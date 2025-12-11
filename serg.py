import tkinter as tk
from tkinter import messagebox
import random

class Minesweeper:
    def __init__(self, root):
        self.root = root
        self.root.title("Сапер (Minesweeper)")
        
        # Цвета для цифр (как в классике)
        self.colors = {
            1: 'blue', 2: 'green', 3: 'red', 4: 'darkblue',
            5: 'darkred', 6: 'cyan', 7: 'black', 8: 'gray'
        }

        # Переменные настроек по умолчанию
        self.ROWS = tk.IntVar(value=10)
        self.COLS = tk.IntVar(value=10)
        self.MINES = tk.IntVar(value=10)

        # Создаем меню
        self.create_menu()

    def create_menu(self):
        """Создает стартовое меню для ввода настроек."""
        # Очищаем окно (если перезапуск)
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.geometry("300x250")
        
        menu_frame = tk.Frame(self.root, padx=20, pady=20)
        menu_frame.pack(expand=True)

        tk.Label(menu_frame, text="Настройки игры", font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

        tk.Label(menu_frame, text="Высота:").grid(row=1, column=0, sticky="e")
        tk.Entry(menu_frame, textvariable=self.ROWS, width=5).grid(row=1, column=1)

        tk.Label(menu_frame, text="Ширина:").grid(row=2, column=0, sticky="e")
        tk.Entry(menu_frame, textvariable=self.COLS, width=5).grid(row=2, column=1)

        tk.Label(menu_frame, text="Бомбы:").grid(row=3, column=0, sticky="e")
        tk.Entry(menu_frame, textvariable=self.MINES, width=5).grid(row=3, column=1)

        tk.Button(menu_frame, text="Начать игру", command=self.start_game, bg="#dddddd").grid(row=4, column=0, columnspan=2, pady=20)

    def start_game(self):
        """Инициализация игрового поля."""
        try:
            self.rows = self.ROWS.get()
            self.cols = self.COLS.get()
            self.mines = self.MINES.get()
            
            # Проверка на адекватность ввода
            if self.mines >= self.rows * self.cols:
                raise ValueError("Слишком много бомб!")
            if self.rows < 5 or self.cols < 5:
                raise ValueError("Поле слишком маленькое!")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
            return

        # Очищаем меню
        for widget in self.root.winfo_children():
            widget.destroy()

        # Настраиваем размер окна под сетку
        self.root.geometry("") # Автоматический размер

        # Логика игры
        self.game_over = False
        self.flags = 0
        self.buttons = {} # Словарь кнопок {(r, c): button}
        self.field = [] # Логическое поле
        self.mines_coords = set()

        self.create_widgets()
        self.generate_mines()
        self.calculate_numbers()

    def create_widgets(self):
        """Создание сетки кнопок."""
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=5)
        
        self.lbl_mines = tk.Label(top_frame, text=f"Бомбы: {self.mines}")
        self.lbl_mines.pack(side=tk.LEFT, padx=10)
        
        btn_restart = tk.Button(top_frame, text="Меню", command=self.create_menu)
        btn_restart.pack(side=tk.RIGHT, padx=10)

        grid_frame = tk.Frame(self.root)
        grid_frame.pack(padx=10, pady=10)

        for r in range(self.rows):
            row_data = []
            for c in range(self.cols):
                btn = tk.Button(
                    grid_frame, width=2, height=1, font=("Arial", 10, "bold"), bg="#eeeeee",
                    command=lambda r=r, c=c: self.on_click(r, c)
                )
                btn.bind('<Button-3>', lambda event, r=r, c=c: self.on_right_click(r, c)) # Правый клик
                btn.grid(row=r, column=c)
                self.buttons[(r, c)] = btn
                row_data.append(0) # 0 - пусто, -1 - мина
            self.field.append(row_data)

    def generate_mines(self):
        """Случайная расстановка мин."""
        count = 0
        while count < self.mines:
            r = random.randint(0, self.rows - 1)
            c = random.randint(0, self.cols - 1)
            if self.field[r][c] != -1:
                self.field[r][c] = -1
                self.mines_coords.add((r, c))
                count += 1

    def calculate_numbers(self):
        """Подсчет цифр вокруг мин."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.field[r][c] == -1:
                    continue
                
                # Считаем соседей
                count = 0
                for i in range(max(0, r-1), min(self.rows, r+2)):
                    for j in range(max(0, c-1), min(self.cols, c+2)):
                        if self.field[i][j] == -1:
                            count += 1
                self.field[r][c] = count

    def on_click(self, r, c):
        """Обработка левого клика (открытие)."""
        if self.game_over or self.buttons[(r, c)]['state'] == 'disabled':
            return

        # Если там флажок - не открываем
        if self.buttons[(r, c)]['text'] == '🚩':
            return

        if self.field[r][c] == -1:
            self.game_over_lose()
        else:
            self.reveal(r, c)
            self.check_win()

    def on_right_click(self, r, c):
        """Обработка правого клика (флажок)."""
        if self.game_over or self.buttons[(r, c)]['state'] == 'disabled':
            return

        btn = self.buttons[(r, c)]
        if btn['text'] == '🚩':
            btn['text'] = ''
            self.flags -= 1
        else:
            btn['text'] = '🚩'
            btn['fg'] = 'red'
            self.flags += 1
        
        self.lbl_mines.config(text=f"Бомбы: {self.mines - self.flags}")

    def reveal(self, r, c):
        """Рекурсивное открытие клеток."""
        # Базовые проверки выхода за границы или уже открытой клетки
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            return
        
        btn = self.buttons[(r, c)]
        if btn['state'] == 'disabled':
            return

        # Открываем клетку
        val = self.field[r][c]
        btn.config(state='disabled', relief=tk.SUNKEN, bg="#cccccc")

        if val > 0:
            btn.config(text=str(val), disabledforeground=self.colors.get(val, 'black'))
        elif val == 0:
            # Если 0, открываем всех соседей
            for i in range(max(0, r-1), min(self.rows, r+2)):
                for j in range(max(0, c-1), min(self.cols, c+2)):
                    if not (i == r and j == c):
                        self.reveal(i, j)

    def game_over_lose(self):
        """Проигрыш."""
        self.game_over = True
        for r, c in self.mines_coords:
            self.buttons[(r, c)].config(text='💣', bg='red', disabledforeground='black')
        messagebox.showinfo("Сапер", "БА-БАХ! Вы проиграли.")
        # Возвращаемся в меню или оставляем поле
        # self.create_menu() 

    def check_win(self):
        """Проверка победы."""
        # Победа, если количество закрытых клеток == количеству мин
        closed_cells = sum(1 for btn in self.buttons.values() if btn['state'] != 'disabled')
        if closed_cells == self.mines:
            self.game_over = True
            messagebox.showinfo("Сапер", "Поздравляем! Вы победили!")
            self.create_menu()

if __name__ == "__main__":
    root = tk.Tk()
    game = Minesweeper(root)
    root.mainloop()