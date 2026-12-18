# Czy można zbudować radar z radia programowalnego?

Na ekranie mojego radaru obok numeru 206 pojawiło się słowo COAST. To jeden z ciekawszych momentów na tym wykresie. Program wciąż pokazuje ślad, chociaż przy ostatniej aktualizacji nie udało mu się przypisać do niego nowej detekcji.

Skąd więc wie, gdzie go narysować?

![Zobrazowanie operatorskie radaru na USRP X410](range-time.webp)

## Jak przeczytać ten obraz w minutę

Znajdź na dolnej osi 69. sekundę. Mniej więcej 32 metry od radaru widać jasną smugę. Przesuń wzrok w prawo do 73. sekundy. Smuga jest już w okolicy 12 metrów.

Jeśli przez te cztery sekundy patrzymy na to samo źródło echa, jego odległość od radaru zmalała o około 20 metrów. To średnio 5 metrów na sekundę w stronę radaru. Wystarczyły dwa odczyty z osi.

Czy wiemy już, co się poruszało? I czy przez cały ten czas program przypisywał temu obiektowi ten sam numer? Sam wykres tego nie rozstrzyga. Numeru 206 w prawym dolnym rogu również nie możemy automatycznie przypisać całej smudze.

## Jak radio mierzy odległość

W ramach doktoratu na WAT zbudowałem stanowisko radarowe z wykorzystaniem radia programowalnego USRP X410. Wykorzystuję technikę FMCW. Podczas krótkiego odcinka sygnału, zwanego chirpem, częstotliwość nadawanej fali zmienia się w znany sposób.

Echo wraca z opóźnieniem. Kiedy je odbieram, nadajnik pracuje już na nieco innej częstotliwości. Porównując echo z sygnałem odniesienia, otrzymuję sygnał różnicowy. Dla nieruchomego obiektu i liniowej zmiany częstotliwości mogę z niego wyznaczyć odległość. Przy ruchu trzeba jeszcze uwzględnić efekt Dopplera.

Każdy kolejny profil odległości można sobie wyobrazić jako jeden pionowy pasek obrazu. Układam takie paski obok siebie i zaczynam widzieć historię ruchu.

## Dlaczego na ekranie są jednocześnie smugi, kropki i linie?

Tło pokazuje siłę echa. Kropki oznaczają miejsca, które algorytm uznał za warte uwagi. Linie pokazują, jak program połączył obserwacje w czasie.

Wyobraź sobie, że co sekundę mierzę odległość i dostaję kolejno 32, 29 i 26 metrów. W czwartej sekundzie brakuje pomiaru. Jeśli ruch się nie zmienił, spodziewam się obiektu w okolicy 23 metrów. Mogę przez chwilę podtrzymać ślad i zaczekać na następną obserwację. Taką sytuację ilustruje COAST.

To uproszczony przykład. Jeśli obiekt akurat zahamował, moje przewidywanie będzie błędne. Dlatego na ekranie chcę widzieć, kiedy program dostał świeży pomiar, a kiedy opiera się na przewidywaniu.

Właśnie za to lubię pracę z SDR. Mogę wrócić do zapisanego sygnału i sprawdzić, na którym etapie zgubiłem obiekt. Czy zniknęło echo? Czy algorytm pominął detekcję? A może przypisał ją do innego śladu?

Każda z tych odpowiedzi prowadzi do innego eksperymentu.

Gdybyście projektowali taki ekran, jak oznaczylibyście fragment trajektorii, na którym zabrakło pomiaru?
