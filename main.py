import os
import tkinter as tk
from tkinter import messagebox
from sieci import Siec

MATRIX_SIZE = 20       # rozmiar siatki wejściowej dla sieci: 20x20
BRUSH_SIZE = 10        # grubość pędzla używanego do rysowania
CANVAS_SIZE = 400      # szerokość i wysokość płótna
OUTPUT_FILE = "ucz.txt"  # plik z danymi treningowymi zapisanymi przez użytkownika


def letter_to_one_hot(letter: str) -> list:
    mapping = {
        "M": [1, 0, 0, 0],
        "U": [0, 1, 0, 0],
        "W": [0, 0, 1, 0],
        "X": [0, 0, 0, 1]
    }  # mapowanie litery na oczekiwane wyjście sieci

    if letter not in mapping:
        raise ValueError(f"Nieznana litera: {letter}")

    return mapping[letter]


def wczytaj_dane(filename: str):
    inputs = []
    outputs = []

    if not os.path.exists(filename):
        return inputs, outputs  # brak pliku oznacza brak danych treningowych

    with open(filename, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]

    i = 0
    while i < len(lines):
        letter = lines[i]

        if letter not in ("M", "U", "W", "X"):
            i += 1
            continue

        i += 1
        matrix_flat = []

        for _ in range(MATRIX_SIZE):
            if i >= len(lines):
                break

            row_values = [float(v) for v in lines[i].split(",")]
            matrix_flat.extend(row_values)
            i += 1

        if len(matrix_flat) == MATRIX_SIZE * MATRIX_SIZE:
            inputs.append(matrix_flat)                   # wektor wejściowy 400 elementów
            outputs.append(letter_to_one_hot(letter))   # oczekiwane wyjście sieci

    return inputs, outputs


class DrawingCanvas(tk.Canvas):
    def __init__(self, master, size=CANVAS_SIZE, **kwargs):
        super().__init__(
            master,
            width=size,
            height=size,
            bg="white",
            cursor="crosshair",
            highlightthickness=0,
            bd=0,
            **kwargs
        )

        self.size = size
        self.points = []          # lista punktów narysowanych przez użytkownika
        self._drawing = False     # flaga: czy użytkownik aktualnie rysuje

        self.bind("<ButtonPress-1>", self._on_press)       # kliknięcie lewym przyciskiem myszy
        self.bind("<B1-Motion>", self._on_drag)            # ruch myszy z wciśniętym przyciskiem
        self.bind("<ButtonRelease-1>", self._on_release)   # puszczenie lewego przycisku myszy

    def _on_press(self, event):
        self._drawing = True                    # użytkownik rozpoczął rysowanie
        self.points.append((event.x, event.y))  # zapis pierwszego punktu
        self._redraw()                          # odświeżenie rysunku

    def _on_drag(self, event):
        if self._drawing:
            self.points.append((event.x, event.y))  # dopisanie kolejnych punktów ruchu myszy
            self._redraw()                          # ponowne przerysowanie kształtu

    def _on_release(self, event):
        self._drawing = False    # użytkownik zakończył rysowanie
        self.points.append(None) # znacznik końca jednej kreski

    def _redraw(self):
        self.delete("drawing")  # usunięcie poprzedniego rysunku z canvasu

        for i in range(1, len(self.points)):
            p1, p2 = self.points[i - 1], self.points[i]

            if p1 and p2:
                self.create_oval(
                    p1[0] - BRUSH_SIZE, p1[1] - BRUSH_SIZE,
                    p1[0] + BRUSH_SIZE, p1[1] + BRUSH_SIZE,
                    fill="black", outline="black", tags="drawing"
                )  # rysowanie grubszego punktu

                self.create_line(
                    p1[0], p1[1], p2[0], p2[1],
                    fill="black", width=BRUSH_SIZE * 2, tags="drawing"
                )  # połączenie dwóch kolejnych punktów linią

    def clear(self):
        self.points.clear()  # wyczyszczenie listy punktów
        self.delete("all")   # wyczyszczenie całego canvasu

    def has_drawing(self):
        return any(p is not None for p in self.points)  # sprawdzenie, czy użytkownik coś narysował

    def get_binary_matrix(self):
        real_points = [p for p in self.points if p]
        if not real_points:
            return None  # brak punktów do zamiany na siatkę 20x20

        matrix = [0.0] * (MATRIX_SIZE * MATRIX_SIZE)  # wektor wejściowy dla sieci
        cell_size = self.size / MATRIX_SIZE           # rozmiar jednej komórki siatki 20x20

        for x, y in real_points:
            col = int(x / cell_size)
            row = int(y / cell_size)

            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    rr = row + dy
                    cc = col + dx
                    if 0 <= rr < MATRIX_SIZE and 0 <= cc < MATRIX_SIZE:
                        matrix[rr * MATRIX_SIZE + cc] = 1.0  # zaznaczenie aktywnej komórki siatki

        return matrix


class CorrectionDialog(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Poprawna litera")
        self.resizable(False, False)
        self.transient(master)   # powiązanie z oknem nadrzędnym
        self.grab_set()          # okno modalne: trzeba je zamknąć przed powrotem do głównego okna

        self.result = None
        self.selected_letter = tk.StringVar(value="M")  # domyślnie zaznaczona litera

        container = tk.Frame(self, padx=15, pady=15)
        container.pack()

        tk.Label(
            container,
            text="Wybierz poprawną literę:",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(0, 10))

        radio_frame = tk.Frame(container)
        radio_frame.pack(pady=(0, 12))

        for letter in ("M", "U", "W", "X"):
            tk.Radiobutton(
                radio_frame,
                text=letter,
                variable=self.selected_letter,
                value=letter
            ).pack(side="left", padx=6)

        btn_frame = tk.Frame(container)
        btn_frame.pack()

        tk.Button(
            btn_frame,
            text="Zatwierdź",
            width=14,
            command=self._confirm
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Anuluj",
            width=14,
            command=self._close
        ).pack(side="left", padx=5)

        self.protocol("WM_DELETE_WINDOW", self._close)  # obsługa kliknięcia krzyżyka

    def _confirm(self):
        self.result = self.selected_letter.get()  # zapis wybranej litery
        self.destroy()                            # zamknięcie okna

    def _close(self):
        self.result = None  # brak wyboru
        self.destroy()


class ResultDialog(tk.Toplevel):
    def __init__(self, master, info_text):
        super().__init__(master)
        self.title("Wynik")
        self.resizable(False, False)
        self.transient(master)   # powiązanie z oknem głównym
        self.grab_set()          # modalność okna

        self.result = None             # informacja, czy użytkownik zaakceptował wynik
        self.correct_letter = None     # poprawna litera wskazana przez użytkownika

        container = tk.Frame(self, padx=15, pady=15)
        container.pack()

        tk.Label(
            container,
            text=info_text,
            justify="left",
            font=("Arial", 10)
        ).pack(pady=(0, 12))

        btn_frame = tk.Frame(container)
        btn_frame.pack()

        tk.Button(
            btn_frame,
            text="Zgadza się",
            width=14,
            command=self._accept
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Nie zgadza się",
            width=14,
            command=self._reject
        ).pack(side="left", padx=5)

        self.protocol("WM_DELETE_WINDOW", self._close)  # obsługa kliknięcia krzyżyka

    def _accept(self):
        self.result = True   # użytkownik potwierdził wynik
        self.destroy()

    def _reject(self):
        correction_dialog = CorrectionDialog(self)  # otwarcie okna wyboru poprawnej litery
        self.wait_window(correction_dialog)         # czekanie na zamknięcie tego okna

        if correction_dialog.result is not None:
            self.result = False
            self.correct_letter = correction_dialog.result
            self.destroy()

    def _close(self):
        self.result = None  # brak decyzji
        self.destroy()


class LetterDrawingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Aplikacja do rysowania liter")
        self.resizable(False, False)

        self.last_correction = None          # ostatnia poprawna litera wskazana przez użytkownika
        self.letter_data_buffer = []         # bufor nowych próbek dodanych przez przycisk "Ucz"
        self.siec = Siec(400, [128, 64, 4], learning_rate=0.01, momentum=0.9)  # obiekt sieci neuronowej

        self._build_ui()
        self._train_from_file()  # próba wytrenowania sieci na danych zapisanych wcześniej

    def _build_ui(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack()

        canvas_frame = tk.Frame(
            main_frame,
            bd=2,
            relief="solid",
            bg="gray"
        )
        canvas_frame.grid(row=0, column=0, padx=(0, 12), pady=0)

        self.canvas = DrawingCanvas(canvas_frame)
        self.canvas.pack(padx=2, pady=2)

        ctrl = tk.Frame(main_frame)
        ctrl.grid(row=0, column=1, sticky="n")

        lf = tk.LabelFrame(ctrl, text="Wybór litery", padx=8, pady=8)
        lf.pack(fill="x", pady=(0, 10))

        self.selected_letter = tk.StringVar(value="M")  # aktualnie wybrana litera
        for letter in ("M", "U", "W", "X"):
            tk.Radiobutton(
                lf,
                text=letter,
                variable=self.selected_letter,
                value=letter
            ).pack(side="left", padx=4)

        af = tk.LabelFrame(ctrl, text="Akcje", padx=10, pady=10)
        af.pack(fill="x", pady=(0, 10))

        for text, cmd in [
            ("Ucz", self._learn_letter),
            ("Zapisz + Trenuj", self._save_and_train),
            ("Wyczyść", self.canvas.clear),
            ("Testuj", self._test_letter),
        ]:
            tk.Button(af, text=text, command=cmd, width=20).pack(pady=3)

        self.confidence_var = tk.StringVar(value="Poprzednia pewność: –")  # tekst pokazujący ostatnią pewność
        tk.Label(
            ctrl,
            textvariable=self.confidence_var,
            font=("Arial", 11, "bold"),
            anchor="w",
            justify="left"
        ).pack(fill="x", pady=(8, 0))

    def _learn_letter(self):
        if not self.canvas.has_drawing():
            messagebox.showwarning("Brak rysunku", "Najpierw narysuj literę na płótnie.")
            return  # przerwanie, jeśli użytkownik nic nie narysował

        matrix = self.canvas.get_binary_matrix()
        if matrix is None:
            messagebox.showwarning("Błąd", "Nie udało się odczytać rysunku.")
            return

        letter = self.selected_letter.get()  # litera zaznaczona przez użytkownika
        self.letter_data_buffer.append((letter, matrix))  # dodanie próbki do bufora

        self.canvas.clear()  # wyczyszczenie płótna po dodaniu próbki

        messagebox.showinfo(
            "Dodano próbkę",
            f"Dodano literę {letter} do bufora.\n"
            f"Liczba próbek w buforze: {len(self.letter_data_buffer)}"
        )

    def _save_and_train(self):
        if not self.letter_data_buffer:
            messagebox.showwarning("Brak danych", "Najpierw dodaj próbki przyciskiem 'Ucz'.")
            return  # nie ma czego zapisać

        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            for letter, matrix in self.letter_data_buffer:
                f.write(letter + "\n")  # zapis etykiety próbki

                for row in range(MATRIX_SIZE):
                    start = row * MATRIX_SIZE
                    end = start + MATRIX_SIZE
                    row_data = matrix[start:end]
                    f.write(",".join(str(int(v)) for v in row_data) + "\n")  # zapis jednego wiersza macierzy

        zapisanych = len(self.letter_data_buffer)  # liczba próbek zapisanych do pliku
        self.letter_data_buffer.clear()            # wyczyszczenie bufora po zapisie

        self.siec = Siec(400, [128, 64, 4], learning_rate=0.01, momentum=0.9)  # nowa sieć do świeżego treningu
        self._train_from_file()  # trening na wszystkich zapisanych danych

        messagebox.showinfo(
            "Zapisano i wytrenowano",
            f"Zapisano {zapisanych} próbek do pliku '{OUTPUT_FILE}'.\n"
            f"Sieć została ponownie wytrenowana."
        )

    def _train_from_file(self):
        inputs, outputs = wczytaj_dane(OUTPUT_FILE)

        if not inputs:
            print("Brak danych treningowych do wczytania.")
            return  # brak pliku lub brak próbek

        print(f"Trening na {len(inputs)} próbkach...")
        self.siec.train(inputs, outputs, epochs=500, batch_size=16, augment=True)

    def _test_letter(self):
        if not self.canvas.has_drawing():
            messagebox.showwarning("Brak rysunku", "Najpierw narysuj literę na płótnie.")
            return

        matrix = self.canvas.get_binary_matrix()
        if matrix is None:
            messagebox.showwarning("Błąd", "Nie udało się odczytać rysunku.")
            return

        output = self.siec.oblicz_wyjscie(matrix)   # pobranie wyników sieci
        result = self.siec.predict(matrix)          # rozpoznana litera
        pewnosc = max(output) * 100                 # największe prawdopodobieństwo w procentach

        self.confidence_var.set(f"Poprzednia pewność: {pewnosc:.1f}%")

        info_text = (
            f"Przewidziana litera: {result}\n"
            f"M = {output[0]:.3f}    U = {output[1]:.3f}\n"
            f"W = {output[2]:.3f}    X = {output[3]:.3f}\n"
            f"Pewność: {pewnosc:.1f}%\n\n"
            f"Czy wynik jest poprawny?"
        )

        dialog = ResultDialog(self, info_text)
        self.wait_window(dialog)

        if dialog.result is False and dialog.correct_letter is not None:
            self.last_correction = dialog.correct_letter  # zapamiętanie poprawnej litery
            messagebox.showinfo(
                "Poprawka",
                f"Użytkownik wskazał poprawną literę: {self.last_correction}"
            )

    def run(self):
        self.mainloop()


if __name__ == "__main__":
    app = LetterDrawingApp()
    app.run()