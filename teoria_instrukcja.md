# Teoria do projektu `main.py` i `siec.py`

## 1. Rola plików `main.py` i `siec.py`

Projekt składa się z dwóch głównych części. Plik `main.py` odpowiada za interfejs graficzny, czyli okna, przyciski, canvas do rysowania, komunikaty i reakcję na działania użytkownika, natomiast plik `siec.py` odpowiada za logikę sieci neuronowej, czyli obliczenia matematyczne, trening modelu i rozpoznawanie liter. [web:171]

Podział na dwa pliki jest ważny, ponieważ rozdziela warstwę wizualną od warstwy obliczeniowej. Dzięki temu `main.py` nie musi zawierać skomplikowanej matematyki, a `siec.py` nie musi zajmować się obsługą okien i przycisków. [web:171]

## 2. Czym jest Tkinter

Tkinter to standardowa biblioteka Pythona do tworzenia aplikacji okienkowych. Pozwala tworzyć główne okno programu, przyciski, etykiety, pola wyboru, dodatkowe okna dialogowe oraz obszary rysowania takie jak `Canvas`. [web:171][web:215]

W tym projekcie Tkinter jest używany do zbudowania całego interfejsu aplikacji. Użytkownik widzi okno programu, może wybrać literę przez `Radiobutton`, narysować znak na `Canvas`, kliknąć przyciski i zobaczyć wynik działania sieci. [web:171][web:60]

## 3. Czym jest NumPy

NumPy to biblioteka do obliczeń numerycznych na tablicach i macierzach. Jest bardzo ważna w projektach związanych z sieciami neuronowymi, ponieważ umożliwia szybkie wykonywanie działań na dużych zestawach liczb. [web:219][web:222]

W tym projekcie NumPy jest używany w `siec.py` do reprezentowania wejścia sieci, wag, biasów, gradientów oraz do wykonywania operacji takich jak mnożenie macierzy, liczenie softmax, backpropagation i aktualizacja parametrów modelu. [web:219][web:222]

## 4. Wejście do sieci neuronowej

Sieć neuronowa w projekcie przyjmuje wejście w postaci wektora 400 liczb. Wynika to z faktu, że narysowana litera jest zamieniana na siatkę `20x20`, a taka siatka zawiera dokładnie 400 pól. [web:171]

W `main.py` użytkownik rysuje literę na canvasie, a następnie metoda `get_binary_matrix()` zamienia ten rysunek na wektor wartości `0.0` i `1.0`. Ten wektor jest później przekazywany do obiektu `Siec` jako wejście do obliczeń. [web:171]

## 5. Klasa `DrawingCanvas`

`DrawingCanvas` jest własną klasą dziedziczącą po `tk.Canvas`. Oznacza to, że korzysta z gotowego widgetu Tkintera do rysowania, ale rozszerza go o własną logikę, np. zapamiętywanie punktów myszy i przekształcanie rysunku na dane wejściowe dla sieci. [web:171]

W tej klasie przechowywana jest lista punktów, które użytkownik narysował. Program reaguje na kliknięcie myszy, ruch myszy z wciśniętym przyciskiem oraz puszczenie przycisku, dzięki czemu możliwe jest narysowanie znaku odręcznie. [web:171]

## 6. Zdarzenia myszy

Tkinter działa w dużej mierze na zdarzeniach. Oznacza to, że program reaguje na konkretne akcje użytkownika, np. kliknięcie, ruch myszy lub zamknięcie okna. [web:171]

W projekcie używane są między innymi zdarzenia:
- `<ButtonPress-1>` — rozpoczęcie rysowania lewym przyciskiem myszy,
- `<B1-Motion>` — ruch myszy z wciśniętym lewym przyciskiem,
- `<ButtonRelease-1>` — zakończenie rysowania. [web:171]

Dzięki temu można zapamiętać przebieg rysowania jako serię punktów i później narysować je ponownie na canvasie lub zamienić na macierz wejściową dla sieci. [web:171]

## 7. Rysowanie i odświeżanie canvasa

Podczas rysowania aplikacja nie zapisuje obrazu w formie bitmapy, tylko zapamiętuje listę punktów. Następnie przy każdej zmianie wywoływana jest metoda odświeżająca rysunek, która rysuje kółka i linie pomiędzy kolejnymi punktami. [web:171]

Takie podejście jest wygodne, bo pozwala łatwo:
- wyczyścić canvas,
- odtworzyć aktualny rysunek,
- przeliczyć go na siatkę `20x20`,
- zachować prostą logikę działania programu. [web:171]

## 8. Zamiana rysunku na macierz binarną

Aby sieć neuronowa mogła rozpoznawać litery, narysowany kształt trzeba zamienić na dane liczbowe. W tym celu canvas jest dzielony na siatkę `20x20`, a punkty narysowane przez użytkownika zaznaczają odpowiednie komórki jako aktywne. [web:171]

W efekcie powstaje lista 400 liczb:
- `1.0` oznacza aktywną komórkę,
- `0.0` oznacza pustą komórkę. [web:171]

Taki wektor stanowi wejście do sieci neuronowej i jest przekazywany do metod `oblicz_wyjscie()` oraz `predict()` w pliku `siec.py`. [web:171]

## 9. Klasa `Siec`

Klasa `Siec` jest główną klasą opisującą sieć neuronową. Przechowuje architekturę modelu, wagi, biasy oraz metody odpowiedzialne za obliczanie wyjścia, trening i przewidywanie liter. [web:171]

W `main.py` tworzony jest obiekt tej klasy, np.:
- wejście: 400,
- warstwa ukryta: 128,
- warstwa ukryta: 64,
- wyjście: 4. [web:171]

Ostatnia warstwa ma 4 neurony, ponieważ sieć rozpoznaje 4 klasy: `M`, `U`, `W`, `X`. [web:171]

## 10. Wagi, biasy i architektura

Każda warstwa sieci ma wagi oraz biasy. Wagi określają siłę połączeń pomiędzy neuronami, a biasy przesuwają wynik obliczeń przed zastosowaniem funkcji aktywacji. [web:219]

W projekcie wagi są inicjalizowane losowo, a biasy są ustawiane początkowo na zero. Dodatkowo tworzone są bufory momentum, które służą do płynniejszej aktualizacji parametrów podczas uczenia. [web:219]

## 11. ReLU

ReLU to funkcja aktywacji używana w warstwach ukrytych. Jej działanie jest proste:
- dla wartości ujemnych zwraca `0`,
- dla wartości dodatnich zwraca samą wartość. [web:219]

Dzięki temu sieć może modelować zależności nieliniowe, a obliczenia są szybkie i proste. [web:219]

## 12. Pochodna ReLU

Podczas backpropagation potrzebna jest pochodna funkcji aktywacji. Dla ReLU pochodna wynosi:
- `1`, gdy wejście było dodatnie,
- `0`, gdy wejście było równe zero lub ujemne. [web:219]

To pozwala określić, jak błąd powinien być cofany do wcześniejszych warstw. [web:219]

## 13. Softmax

Softmax jest stosowany na wyjściu sieci klasyfikacyjnej. Zamienia surowe wyniki ostatniej warstwy na wartości, które można interpretować jako prawdopodobieństwa przynależności do klas. [web:219]

Suma wyników softmax zawsze wynosi 1, dlatego można je porównywać między sobą. W projekcie wyjście sieci ma 4 wartości odpowiadające literom `M`, `U`, `W` i `X`. [web:219]

## 14. Stabilność numeryczna softmax

Przed obliczeniem wykładniczej w softmax odejmuje się od wektora jego największą wartość. To nie zmienia końcowego rozkładu prawdopodobieństwa, ale zabezpiecza obliczenia przed przepełnieniem numerycznym. [web:219]

Jest to standardowa technika stosowana w implementacjach softmax i bardzo ważna przy pracy z wartościami liczbowymi w sieciach neuronowych. [web:219]

## 15. Forward pass

Forward pass oznacza przejście danych wejściowych przez kolejne warstwy sieci aż do uzyskania wyniku końcowego. W każdej warstwie obliczana jest najpierw wartość liniowa `z`, a potem funkcja aktywacji `a`. [web:219]

W warstwach ukrytych stosowana jest funkcja ReLU, a w warstwie wyjściowej softmax. Efektem forward pass jest rozkład prawdopodobieństw dla rozpoznawanych liter. [web:219]

## 16. Funkcja `oblicz_wyjscie`

Metoda `oblicz_wyjscie()` została przygotowana po to, aby `main.py` mogło łatwo korzystać z sieci. Przyjmuje wejście, uruchamia forward pass i zwraca wynik jako zwykłą listę wartości Pythona. [web:171]

Dzięki temu `main.py` może później:
- obliczyć poziom pewności,
- wyświetlić wszystkie 4 wartości użytkownikowi,
- przekazać wynik do własnych okien dialogowych. [web:171]

## 17. Backpropagation

Backpropagation to algorytm propagacji wstecznej błędu. Jego zadaniem jest obliczenie, jak bardzo każda waga i każdy bias przyczyniły się do powstania błędu na wyjściu sieci. [web:219]

W projekcie gradient wag jest liczony przy pomocy `np.outer(...)`, co pozwala utworzyć macierz gradientu na podstawie aktywacji poprzedniej warstwy i wektora błędu bieżącej warstwy. [web:219]

## 18. Aktualizacja wag i momentum

Po obliczeniu gradientów trzeba zaktualizować wagi i biasy. W tym projekcie aktualizacja korzysta z:
- `learning_rate` — określającego wielkość kroku uczenia,
- `momentum` — wygładzającego zmiany parametrów. [web:219]

Momentum powoduje, że aktualizacja nie zależy tylko od bieżącego gradientu, ale także od poprzedniego kierunku zmian. Dzięki temu uczenie może być stabilniejsze. [web:219]

## 19. Augmentacja danych

Augmentacja danych polega na sztucznym zwiększaniu różnorodności zbioru treningowego. W projekcie wykonuje się ją przez niewielkie przesuwanie obrazu litery w pionie i poziomie. [web:219]

Do tego używana jest funkcja `np.roll()`, która przesuwa elementy macierzy wzdłuż wybranej osi. Dzięki temu sieć nie uczy się tylko jednego sztywnego położenia litery, lecz lepiej radzi sobie z niewielkimi zmianami położenia znaku. [web:219]

## 20. Trening sieci

Metoda `train()` w `siec.py` odpowiada za pełny proces uczenia modelu. Obejmuje on:
- zamianę danych na tablice NumPy,
- tasowanie próbek,
- podział danych na batche,
- obliczanie gradientów,
- aktualizację wag,
- obliczanie straty. [web:219]

Próbki są tasowane przy pomocy `np.random.permutation()`, co pozwala w każdej epoce zmieniać kolejność przykładów treningowych. [web:219]

## 21. Strata cross-entropy i `np.clip()`

W trakcie treningu liczona jest strata cross-entropy. Ponieważ w obliczeniach pojawia się logarytm, wynik softmax nie może osiągać dokładnie zera. [web:219]

Dlatego stosuje się `np.clip()`, aby ograniczyć minimalną wartość wyjścia np. do `1e-9`. Zapobiega to problemowi z `log(0)` i poprawia stabilność obliczeń. [web:219]

## 22. Predykcja

Metoda `predict()` pobiera wynik z `oblicz_wyjscie()`, wybiera największą wartość i mapuje jej indeks na konkretną literę. [web:171]

W projekcie stosowany jest też próg pewności. Jeśli największe prawdopodobieństwo jest zbyt małe, metoda zwraca `"Brak rozpoznania"` zamiast litery. Dzięki temu program nie musi na siłę wybierać klasy, gdy wynik jest bardzo niepewny. [web:171]

## 23. Rola przycisku „Testuj”

Przycisk **„Testuj”** w `main.py`:
- sprawdza, czy użytkownik coś narysował,
- pobiera macierz binarną z canvasa,
- przekazuje ją do sieci,
- pobiera wynik i poziom pewności,
- wyświetla wynik w oknie dialogowym. [web:171]

Dodatkowo program zapisuje ostatnią pewność rozpoznania w etykiecie po prawej stronie interfejsu. Do tego używany jest `StringVar`, który pozwala aktualizować tekst w widżecie bez tworzenia nowej etykiety. [web:171][web:60]

## 24. `StringVar`

`StringVar` to specjalna zmienna Tkintera przechowująca tekst. Gdy `Label` jest powiązany z `StringVar`, zmiana wartości tej zmiennej automatycznie aktualizuje tekst widoczny w interfejsie. [web:171]

W projekcie `StringVar` służy do pokazywania ostatniej pewności rozpoznania litery. Dzięki temu po każdym teście użytkownik od razu widzi nowy wynik. [web:171]

## 25. Okna `Toplevel`

Dodatkowe okna dialogowe w Tkinterze tworzy się przy pomocy `Toplevel`. W projekcie są dwa takie okna:
- `ResultDialog` — pokazuje wynik rozpoznania,
- `CorrectionDialog` — pozwala wskazać poprawną literę, jeśli wynik był błędny. [web:171]

Są to osobne okna należące do tej samej aplikacji. [web:171]

## 26. Modalność okien

Aby użytkownik najpierw zamknął okno dialogowe, zanim wróci do głównego okna, stosuje się:
- `transient(master)` — powiązanie z oknem nadrzędnym,
- `grab_set()` — przejęcie fokusu i blokada innych okien,
- `wait_window(...)` — zatrzymanie kodu do czasu zamknięcia okna. [web:171][web:208]

Dzięki temu aplikacja działa logicznie i użytkownik nie gubi się między wieloma aktywnymi oknami. [web:208]

## 27. `Radiobutton` i wybór litery

`Radiobutton` służy do wyboru jednej opcji z kilku. Wszystkie przyciski wyboru są połączone z jedną zmienną `StringVar`, która przechowuje aktualnie zaznaczoną literę. [web:60]

W projekcie użytkownik wybiera jedną z liter `M`, `U`, `W`, `X`, a ta wartość jest później wykorzystywana np. przy dodawaniu próbki do zbioru uczącego. [web:60]

## 28. Bufor próbek

Przycisk **„Ucz”** nie uruchamia od razu treningu sieci. Zamiast tego dodaje nową próbkę do bufora w pamięci programu. [web:171]

Każda próbka zawiera:
- wybraną literę,
- odpowiadający jej wektor wejściowy długości 400. [web:171]

To rozwiązanie pozwala dodać kilka próbek pod rząd, a dopiero potem zapisać je zbiorczo do pliku. [web:171]

## 29. Zapis do pliku `ucz.txt`

Przycisk **„Zapisz + Trenuj”** zapisuje wszystkie próbki z bufora do pliku tekstowego `ucz.txt`. [web:178]

Każda próbka jest zapisywana w postaci:
- jednej linii z literą,
- 20 kolejnych linii reprezentujących wiersze macierzy `20x20`. [web:178]

Taki format jest prosty do odczytania i późniejszego przekształcenia z powrotem w dane wejściowe dla sieci. [web:178]

## 30. Sprawdzanie istnienia pliku

Przed odczytem pliku treningowego program powinien sprawdzić, czy plik istnieje. Do tego służy `os.path.exists()`. [web:178]

Dzięki temu aplikacja nie zgłosi błędu przy pierwszym uruchomieniu, gdy plik `ucz.txt` jeszcze nie został utworzony. [web:178]

## 31. Zamiana litery na one-hot

Sieć neuronowa nie może trenować bezpośrednio na znakach tekstowych. Dlatego litery są zamieniane na reprezentację one-hot, czyli listę czterech liczb, w której jedna pozycja ma wartość `1`, a pozostałe `0`. [web:171]

Przykładowo:
- `M` → `[1, 0, 0, 0]`,
- `U` → `[0, 1, 0, 0]`,
- `W` → `[0, 0, 1, 0]`,
- `X` → `[0, 0, 0, 1]`. [web:171]

## 32. Wczytywanie danych z pliku

Po zapisaniu próbek program powinien wytrenować sieć na całym zbiorze danych. Dlatego dane z pliku są ponownie wczytywane do dwóch list:
- `inputs`,
- `outputs`. [web:178]

`inputs` zawiera wektory wejściowe, a `outputs` odpowiadające im wektory one-hot. Następnie te listy są przekazywane do `self.siec.train(...)`. [web:171][web:178]

## 33. Rola przycisku „Ucz”

Przycisk **„Ucz”**:
- sprawdza, czy użytkownik coś narysował,
- pobiera macierz z canvasa,
- odczytuje aktualnie wybraną literę,
- dodaje próbkę do bufora,
- czyści canvas,
- pokazuje komunikat o liczbie zapisanych próbek w pamięci. [web:171]

Jest to etap zbierania danych, a nie treningu. [web:171]

## 34. Rola przycisku „Zapisz + Trenuj”

Przycisk **„Zapisz + Trenuj”**:
- zapisuje próbki z bufora do pliku,
- czyści bufor,
- tworzy nowy obiekt sieci,
- wywołuje trening na wszystkich danych z pliku,
- pokazuje komunikat o zakończeniu operacji. [web:171][web:178]

Dzięki temu model jest uczony od nowa na pełnym, aktualnym zbiorze danych użytkownika. [web:171]

## 35. Komunikaty `messagebox`

W Tkinterze do prostych komunikatów używa się `messagebox`. W projekcie można w ten sposób:
- ostrzec użytkownika, że nic nie narysował,
- poinformować o poprawnym dodaniu próbki,
- pokazać komunikat po zakończeniu treningu,
- wyświetlić poprawną literę wskazaną przez użytkownika. [web:171]

To poprawia czytelność działania aplikacji i ułatwia użytkownikowi zrozumienie, co się właśnie stało. [web:171]

## 36. Jak działa cały projekt jako całość

Cały projekt działa w następujący sposób:
1. Użytkownik wybiera literę z grupy `Radiobutton`.
2. Rysuje znak na canvasie.
3. Kliknięcie **„Ucz”** dodaje próbkę do bufora.
4. Kliknięcie **„Zapisz + Trenuj”** zapisuje próbki i uruchamia trening sieci.
5. Kliknięcie **„Testuj”** przekazuje nowy rysunek do sieci.
6. Sieć zwraca wynik i poziom pewności.
7. Użytkownik może zaakceptować wynik albo wskazać poprawną literę. [web:60][web:171]

Dzięki temu aplikacja łączy interfejs graficzny z prostą siecią neuronową i umożliwia zarówno testowanie, jak i stopniowe rozbudowywanie zbioru danych uczących. [web:171]

## Prawdziwe źródła

Poniżej znajdują się prawdziwe linki do materiałów, z których można się uczyć zagadnień użytych w instrukcjach.

### Python i Tkinter
- Oficjalna dokumentacja Tkinter: [https://docs.python.org/3/library/tkinter.html](https://docs.python.org/3/library/tkinter.html) [web:171]
- Oficjalny rozdział o GUI z Tk: [https://docs.python.org/3/library/tk.html](https://docs.python.org/3/library/tk.html) [web:215]
- TkDocs — praktyczne tutoriale do Tkintera: [https://www.tkdocs.com](https://www.tkdocs.com) [web:216]

### NumPy
- Oficjalna dokumentacja NumPy: [https://numpy.org/doc/](https://numpy.org/doc/) [web:219]
- Referencja NumPy: [https://numpy.org/devdocs/reference/index.html](https://numpy.org/devdocs/reference/index.html) [web:222]
- Strona „Learn” NumPy z materiałami edukacyjnymi: [https://numpy.org/learn/](https://numpy.org/learn/) [web:227]

### Konkretne elementy użyte w projekcie
- `Radiobutton`: [https://www.pythontutorial.net/tkinter/tkinter-radio-button/](https://www.pythontutorial.net/tkinter/tkinter-radio-button/) [web:60]
- `wait_window()` — omówienie działania: [https://stackoverflow.com/questions/28388346/what-does-thewait-window-method-do](https://stackoverflow.com/questions/28388346/what-does-thewait-window-method-do) [web:208]
- `os.path.exists()`: [https://docs.python.org/3/library/os.path.html](https://docs.python.org/3/library/os.path.html) [web:178]

## Dodatkowe poradniki

Poniżej znajdują się dodatkowe poradniki, które pomagają nauczyć się zagadnień użytych w projekcie. Obejmują one zarówno budowę interfejsu w Tkinterze, jak i implementację sieci neuronowej od zera z użyciem NumPy.

### YouTube – Tkinter
- Kurs „Interfejs graficzny z modułem Tkinter”: [https://www.youtube.com/playlist?list=PLjHlsBDcsWnOnntNu-8R5lScqOKN-3BNH](https://www.youtube.com/playlist?list=PLjHlsBDcsWnOnntNu-8R5lScqOKN-3BNH) [web:229]
- Corey Schafer – „Tkinter Tutorials”: [https://www.youtube.com/playlist?list=PL-osiE80TeTsllUYGWPRStXSSKwonuvei](https://www.youtube.com/playlist?list=PL-osiE80TeTsllUYGWPRStXSSKwonuvei) [web:230]
- ProgrammingKnowledge – „Tkinter Tutorial For Beginners”: [https://www.youtube.com/playlist?list=PLS1QulWo1RIZi5TD1pbqudepsM42coo-2](https://www.youtube.com/playlist?list=PLS1QulWo1RIZi5TD1pbqudepsM42coo-2) [web:231]
- „Tkinter | Complete Course For Beginners”: [https://www.youtube.com/playlist?list=PLOxMV_oEwKUlcCj2gH8VCEBJooG9Z-uEN](https://www.youtube.com/playlist?list=PLOxMV_oEwKUlcCj2gH8VCEBJooG9Z-uEN) [web:232]

### Strony – Tkinter
- Oficjalna dokumentacja Tkinter: [https://docs.python.org/3/library/tkinter.html](https://docs.python.org/3/library/tkinter.html) [web:171]
- Oficjalny rozdział o GUI z Tk: [https://docs.python.org/3/library/tk.html](https://docs.python.org/3/library/tk.html) [web:215]
- TkDocs – praktyczne tutoriale do Tkintera: [https://www.tkdocs.com](https://www.tkdocs.com) [web:216]
- `Radiobutton`: [https://www.pythontutorial.net/tkinter/tkinter-radio-button/](https://www.pythontutorial.net/tkinter/tkinter-radio-button/) [web:60]

### Sieć neuronowa od zera – NumPy
- GeeksforGeeks – „Implementation of neural network from scratch using NumPy”: [https://www.geeksforgeeks.org/numpy/implementation-of-neural-network-from-scratch-using-numpy/](https://www.geeksforgeeks.org/numpy/implementation-of-neural-network-from-scratch-using-numpy/) [web:233]
- Oficjalny tutorial NumPy – „Deep learning on MNIST”: [https://numpy.org/numpy-tutorials/tutorial-deep-learning-on-mnist/](https://numpy.org/numpy-tutorials/tutorial-deep-learning-on-mnist/) [web:234]
- DigitalOcean – „Constructing Neural Networks From Scratch”: [https://www.digitalocean.com/community/tutorials/constructing-neural-networks-from-scratch](https://www.digitalocean.com/community/tutorials/constructing-neural-networks-from-scratch) [web:235]
- Kaggle – „Neural Networks from Scratch Using Only NumPy”: [https://www.kaggle.com/code/ravaghi/neural-networks-from-scratch-using-only-numpy](https://www.kaggle.com/code/ravaghi/neural-networks-from-scratch-using-only-numpy) [web:236]
- Blog – „Building a Neural Network From Scratch with NumPy”: [https://matthodges.com/posts/2022-08-06-neural-network-from-scratch-python-numpy/](https://matthodges.com/posts/2022-08-06-neural-network-from-scratch-python-numpy/) [web:238]

### Dokumentacja NumPy do operacji użytych w projekcie
- Główna dokumentacja NumPy: [https://numpy.org/doc/](https://numpy.org/doc/) [web:219]
- Referencja NumPy: [https://numpy.org/devdocs/reference/index.html](https://numpy.org/devdocs/reference/index.html) [web:222]
- Strona „Learn” NumPy: [https://numpy.org/learn/](https://numpy.org/learn/) [web:227]
