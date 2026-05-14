import numpy as np


def relu(x):
    return np.maximum(0, x)  # dla liczb ujemnych zwraca 0, dla dodatnich zostawia wartość


def relu_deriv(x):
    return (x > 0).astype(float)  # pochodna ReLU: 1 dla x > 0, w przeciwnym razie 0


def softmax(x):
    e = np.exp(x - np.max(x))  # stabilizacja numeryczna przed obliczeniem wykładniczej
    return e / e.sum()         # normalizacja do rozkładu prawdopodobieństwa


class Siec:
    def __init__(
        self,
        liczba_wejsc: int,
        rozmiary_warstw: list[int],
        learning_rate: float = 0.01,
        momentum: float = 0.9
    ):
        self.lr = learning_rate                    # współczynnik uczenia
        self.mom = momentum                        # współczynnik momentum
        self.architektura = [liczba_wejsc] + rozmiary_warstw  # pełna architektura sieci
        self.n_warstw = len(rozmiary_warstw)       # liczba warstw trenowanych

        self.W = []  # lista macierzy wag dla kolejnych warstw
        self.b = []  # lista wektorów biasów dla kolejnych warstw

        for i in range(self.n_warstw):
            n_in = self.architektura[i]       # liczba neuronów na wejściu warstwy
            n_out = self.architektura[i + 1]  # liczba neuronów na wyjściu warstwy

            self.W.append(
                np.random.randn(n_in, n_out) * np.sqrt(2.0 / n_in)
            )  # losowa inicjalizacja wag

            self.b.append(np.zeros(n_out))    # biasy startują od zera

        self.vW = [np.zeros_like(w) for w in self.W]  # bufory momentum dla wag
        self.vb = [np.zeros_like(b) for b in self.b]  # bufory momentum dla biasów

    def _forward(self, x: np.ndarray):
        a = [x]      # lista aktywacji: a[0] to wejście sieci
        z_list = []  # lista wartości przed aktywacją

        for i in range(self.n_warstw):
            z = a[-1] @ self.W[i] + self.b[i]  # obliczenie sygnału wejściowego dla warstwy
            z_list.append(z)

            if i < self.n_warstw - 1:
                a.append(relu(z))              # ReLU w warstwach ukrytych
            else:
                a.append(softmax(z))           # softmax na wyjściu

        return a, z_list

    def oblicz_wyjscie(self, x) -> list[float]:
        a, _ = self._forward(np.array(x, dtype=float))
        return a[-1].tolist()  # zwraca końcowe prawdopodobieństwa klas jako listę

    def _backward(self, x: np.ndarray, y: np.ndarray):
        a, z_list = self._forward(x)

        delta = a[-1] - y   # błąd warstwy wyjściowej dla softmax + cross-entropy

        dW = [None] * self.n_warstw
        db = [None] * self.n_warstw

        for i in range(self.n_warstw - 1, -1, -1):
            dW[i] = np.outer(a[i], delta)   # gradient wag dla warstwy i
            db[i] = delta                   # gradient biasów dla warstwy i

            if i > 0:
                delta = (delta @ self.W[i].T) * relu_deriv(z_list[i - 1])  # cofnięcie błędu do poprzedniej warstwy

        return dW, db

    def _update(self, dW_batch, db_batch, batch_size):
        for i in range(self.n_warstw):
            self.vW[i] = self.mom * self.vW[i] + self.lr * dW_batch[i] / batch_size  # momentum dla wag
            self.vb[i] = self.mom * self.vb[i] + self.lr * db_batch[i] / batch_size  # momentum dla biasów

            self.W[i] -= self.vW[i]  # aktualizacja wag
            self.b[i] -= self.vb[i]  # aktualizacja biasów

    @staticmethod
    def _augment(x: np.ndarray, matrix_size: int = 20) -> np.ndarray:
        img = x.reshape(matrix_size, matrix_size)   # zamiana wektora na obraz 20x20
        dy = np.random.randint(-2, 3)               # losowe przesunięcie w pionie
        dx = np.random.randint(-2, 3)               # losowe przesunięcie w poziomie
        shifted = np.roll(np.roll(img, dy, axis=0), dx, axis=1)
        return shifted.flatten()                    # ponowne spłaszczenie do wektora

    def train(self, inputs: list, outputs: list, epochs: int,
              batch_size: int = 16, augment: bool = True):
        X = np.array(inputs, dtype=float)   # dane wejściowe jako tablica NumPy
        Y = np.array(outputs, dtype=float)  # oczekiwane wyjścia jako tablica NumPy
        n = len(X)                          # liczba próbek treningowych

        if n == 0:
            print("Brak danych treningowych.")
            return  # przerwanie uczenia, gdy nie ma próbek

        for epoch in range(epochs):
            idx = np.random.permutation(n)  # losowe tasowanie próbek
            X, Y = X[idx], Y[idx]

            total_loss = 0.0

            for start in range(0, n, batch_size):
                Xb = X[start:start + batch_size]   # batch wejść
                Yb = Y[start:start + batch_size]   # batch poprawnych odpowiedzi
                bs = len(Xb)

                dW_acc = [np.zeros_like(w) for w in self.W]  # suma gradientów wag w batchu
                db_acc = [np.zeros_like(b) for b in self.b]  # suma gradientów biasów w batchu

                for xi, yi in zip(Xb, Yb):
                    if augment:
                        xi = self._augment(xi)  # augmentacja tylko podczas treningu

                    dW, db = self._backward(xi, yi)

                    for i in range(self.n_warstw):
                        dW_acc[i] += dW[i]
                        db_acc[i] += db[i]

                    pred, _ = self._forward(xi)
                    pred_out = np.clip(pred[-1], 1e-9, 1.0)   # zabezpieczenie przed log(0)
                    total_loss -= np.sum(yi * np.log(pred_out))  # strata cross-entropy

                self._update(dW_acc, db_acc, bs)  # aktualizacja wag po całym batchu

            if (epoch + 1) % 100 == 0:
                print(f"Epoka {epoch + 1:4d}/{epochs} | Loss: {total_loss / n:.4f}")

        print("==================|| Zakończono uczenie sieci ||==================")

    def predict(self, input_data) -> str:
        output = self.oblicz_wyjscie(input_data)   # wyjście sieci jako lista prawdopodobieństw
        max_idx = output.index(max(output))        # indeks najbardziej prawdopodobnej klasy
        litery = {0: "M", 1: "U", 2: "W", 3: "X"}
        pewnosc = max(output) * 100                # największe prawdopodobieństwo w procentach

        print(
            f"Wyjście: M={output[0]:.3f} "
            f"U={output[1]:.3f} "
            f"W={output[2]:.3f} "
            f"X={output[3]:.3f} | "
            f"Pewność: {pewnosc:.1f}%"
        )

        if pewnosc > 40.0:
            return litery.get(max_idx, "Brak rozpoznania")  # zwrot rozpoznanej litery

        return "Brak rozpoznania"  # zbyt mała pewność modelu