# BirdCam 1.0

Fotopułapka do obserwacji ptaków przy karmniku. Raspberry Pi + kamera CSI.
Program wykrywa ruch w obrazie, zapisuje klipy MP4 i udostępnia panel WWW w LAN.

## Sprzęt docelowy

- Raspberry Pi 4 Model B (2 GB RAM lub więcej)
- Raspberry Pi Camera Module 3 Standard
- Zasilacz USB-C 5.1 V / 3 A dobrej jakości
- microSD 64–128 GB (High Endurance zalecana) lub SSD
- Obudowa zewnętrzna IP65/IP66 z osobnym, optycznie czystym okienkiem dla kamery

## Ważne przed zakupem

Camera Module 3 ma autofocus i standardowy obiektyw. Przy montażu 40–70 cm od karmnika
warto sprawdzić kadr przed ostatecznym zamocowaniem. Nie umieszczaj kamery za osłoną
PIR ani za zwykłym, porysowanym plastikiem.

Raspberry Pi i zasilacz 230 V powinny znajdować się w suchej, bezpiecznej obudowie.
Na zewnątrz prowadź tylko niskie napięcie, z odpowiednimi przepustami i odciążeniem kabla.
Zadbaj o ochronę przeciwprzepięciową i prawidłowe zabezpieczenie instalacji sieciowej.

## Instalacja

Zalecany jest aktualny Raspberry Pi OS 64-bit z obsługą libcamera.

1. Włącz Raspberry Pi i połącz je z domową siecią.
2. Podłącz Camera Module 3 do złącza CSI przy wyłączonym zasilaniu.
3. Skopiuj katalog `birdcam` na Raspberry Pi.
4. W katalogu projektu wykonaj:

   ```bash
   chmod +x install.sh
   sudo bash install.sh
   ```

5. Uruchom usługę:

   ```bash
   sudo systemctl start birdcam
   ```

6. Sprawdź adres IP:

   ```bash
   hostname -I
   ```

7. Otwórz w przeglądarce:

   `http://ADRES_IP_RASPBERRY_PI:8080`

Logi:

```bash
journalctl -u birdcam -f
```

## Konfiguracja

Edytuj `/opt/birdcam/config.py`. Najważniejsze ustawienia:

- `DAY_START`, `DAY_END` – godziny aktywności detekcji (czas lokalny Raspberry Pi).
- `PRE_RECORD_SECONDS` – długość bufora przed wykryciem.
- `MIN_RECORD_SECONDS` – minimalny czas klipu.
- `POST_MOTION_SECONDS` – czas bez ruchu przed zakończeniem.
- `MOTION_PIXEL_THRESHOLD` – czułość detekcji; mniejsza wartość oznacza większą czułość.
- `DETECTION_ROI` – prostokąt detekcji `(x, y, width, height)` dla obrazu 640x360.
- `MAX_ARCHIVE_GB` – limit archiwum.

Po zmianie konfiguracji:

```bash
sudo systemctl restart birdcam
```

## Jak działa nagrywanie

Picamera2 koduje strumień H.264 sprzętowo, a `CircularOutput` utrzymuje bufor
ostatnich sekund. Po wykryciu ruchu bufor zostaje zapisany do pliku, a nagrywanie
jest kontynuowane do czasu upływu minimalnego czasu i okresu bez ruchu.

Nagrania są opakowywane do MP4 przez FFmpeg bez ponownego kodowania.

## Ograniczenia wersji 1.0

- Godziny 06:00–20:00 są prostym harmonogramem, a nie astronomicznym wykrywaniem świtu i zmierzchu.
- Detekcja MOG2 wykrywa zmianę obrazu, nie rozpoznaje jeszcze ptaków. Wiatr, cienie i zmiany oświetlenia mogą powodować fałszywe wyzwolenia.
- Panel WWW jest przeznaczony do zaufanej sieci domowej i nie ma logowania. Nie wystawiaj portu 8080 bezpośrednio do Internetu.
- Podgląd WWW pokazuje strumień pomocniczy o niższej rozdzielczości; nagrania są zapisywane w 1920x1080.
- Pierwsze uruchomienie wymaga kalibracji progu detekcji i obszaru ROI w rzeczywistym miejscu montażu.

## Diagnostyka

Sprawdzenie kamery:

```bash
rpicam-hello --list-cameras
```

Jeśli obraz jest pusty lub detekcja zbyt często się uruchamia, sprawdź ustawienie kamery,
oświetlenie, próg `MOTION_PIXEL_THRESHOLD` oraz `DETECTION_ROI`.
