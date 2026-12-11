# Protokoll: Reset-Schleife beim Einstecken mit Lenovo-65-W-Netzteil (20.11.2026)

Board „Bett“ (v0.5, 180 × SK6812 GRBW), ESPHome 2026.11.0, Firmware fordert beim Start 15 V an.
Bezug: [RISIKOMANAGEMENT-v0.5.de.md](RISIKOMANAGEMENT-v0.5.de.md) (B1, B7).

## Kurzfassung

- Mit einem **Lenovo-65-W-USB-PD-Netzteil** war das Board nach dem Einstecken erst nach gut 5 min erreichbar. Mit dem Apple-90-W-Netzteil am Vortag fiel nichts auf, Neustarts per OTA waren immer unauffällig.
- Ursache: **Die 15-V-Anfrage etwa 1 s nach dem Einstecken lässt das Lenovo VBUS komplett abschalten.** Der ESP startet neu (Reset-Grund `POWERON`, kein Brownout), der HUSB238 beginnt wieder mit 9 V, die Firmware fragt erneut 15 V an. Nach 10 solchen Boots geht ESPHome in den Safe Mode (5 min nur WLAN + OTA).
- Damit ist **Risiko B7 eingetreten** (ESP-Reset bei PDO-Wechsel/Hard-Reset), allerdings nur netzteilabhängig und nur direkt nach dem Einstecken. Das ist auch ein Befund zu **B1** (Lader-Matrix).
- Abhilfe in der Firmware, **keine Platinenänderung nötig**: Anfrage frühestens 5 s nach dem Start, keine Anfrage bei schon anliegenden 15 V, Schutz gegen die Reset-Schleife. Danach: ein einziger Boot, 15 V / 3 A.
- Der genaue Mechanismus im Netzteil (Hard-Reset, Timing im PD-Protokoll) ist nicht gemessen, es gab keinen PD-Analysator.

## Symptom

- Status-LED (GPIO7): erst 7–11× langsam, dann schnell.
- Ping und OTA-Port 3232 antworten, API (6053) und Webserver (80) lehnen die Verbindung ab.
- Nach ≈ 5:15 min startet das Board von selbst neu und läuft dann normal. Dreimal gleich beobachtet.

ESPHome `status_led`: **langsam** (1,5 s Takt, 250 ms an) = Warnung, z. B. WLAN verbindet; **schnell** (250 ms Takt, 150 ms an) = Fehler, hier der Safe Mode.

## ESPHome Safe Mode

- Jeder Boot erhöht einen Zähler. Nach **1 min Laufzeit** wird er zurückgesetzt. Nach **10 Boots ohne diese Minute** startet der Safe Mode: nur WLAN, Logger und OTA, Fehler-LED, nach **5 min** Neustart.
- Auf dem ESP32 liegt der Zähler standardmäßig **im Flash** und übersteht Stromausfälle. So lässt sich der Safe Mode auch durch 10× schnelles Ein- und Ausstecken erzwingen, wenn eine Firmware nicht mehr erreichbar ist. `safe_mode: storage: rtc` würde das verhindern. Das wurde verworfen, weil es nur das Symptom versteckt und den Notzugang kostet.
- Der `debug`-Sensor „Reset-Grund“ hilft hier nicht: Er zeigt nach dem Safe Mode nur `software via esp_restart`, also den Neustart am Ende des Safe Mode.

## Diagnose: Boot-Protokoll im Flash

Bei jedem Boot schreibt die Firmware den Reset-Grund (`esp_reset_reason()`) in einen Ringspeicher mit 16 Einträgen im NVS und synchronisiert **sofort** (`global_preferences->sync()`). ESPHome schreibt sonst nur einmal pro Minute, das ist bei schnellen Resets zu spät. Zusätzlich gibt es zwei Markierungen: `W` = WLAN verbunden (`on_boot` mit `priority: -100`), `P` = PD-Anfrage abgeschlossen. Boots im Safe Mode erscheinen nicht, weil dort kein `on_boot` läuft.

Ergebnis nach einmal USB-C ab- und anstecken (neuester Boot zuerst):

```
SW W P, POWERON W, POWERON W, POWERON W, POWERON W, POWERON W,
POWERON W, POWERON W, POWERON W, POWERON W, POWERON W, SW W P
```

- 10× `POWERON`: kompletter Spannungsverlust, kein Brownout.
- Jeder Boot erreicht das WLAN (`W`), keiner beendet die PD-Anfrage (`P`). Der Strom fällt also zwischen GO_COMMAND und Bestätigung weg.
- 10 Boots in ≈ 13 s: Der C3 ist nach ≈ 1 s im WLAN, die Anfrage kommt also ≈ 1 s nach dem Einstecken.
- Nach dem Safe Mode (`SW W P`) gelingt dieselbe Anfrage 9 → 15 V. Sie kommt dann erst Minuten nach dem Einstecken.

## Abhilfe in der Firmware

1. 15-V-Anfrage **frühestens 5 s nach dem Start** (`millis() > 5000`).
2. **Keine Anfrage, wenn PD_STATUS0 schon 15 V meldet** (Software- und OTA-Neustarts).
3. **Schutz gegen die Schleife:** Ist der aktuelle Boot `POWERON` und hat der vorige Boot `W`, aber kein `P`, wird die Anfrage einmal ausgelassen. Der Strip bleibt gesperrt, der Fehler-Sensor meldet ein Problem, aber es kommt kein Safe Mode. Beim nächsten Einstecken wird wieder angefragt.

```yaml
# im Script pd_15v, nach dem Warten auf den ersten Contract
- wait_until:
    condition:
      lambda: 'return millis() > 5000;'
- lambda: |-
    uint8_t r = 0x00, v = 0;
    if (id(pd_bus)->write_readv(0x08, &r, 1, &v, 1) == i2c::ERROR_OK && (v >> 4) == 4) return;
    auto pref = global_preferences->make_preference<std::array<uint8_t, 16>>(0x42544C47UL);
    std::array<uint8_t, 16> a{};
    if (pref.load(&a) && (a[0] & 0x3F) == ESP_RST_POWERON && (a[1] & 0xC0) == 0x80) return;
    uint8_t sel[2] = {0x08, 0x80}, go[2] = {0x09, 0x01};   // PDO_SELECT 15 V, GO_COMMAND
    id(pd_bus)->write_readv(0x08, sel, 2, nullptr, 0);
    id(pd_bus)->write_readv(0x08, go, 2, nullptr, 0);
```

Die vollständige Bett-Firmware liegt im Blog-Draft `esphome-ledstripe-bett/bett.yaml`.

Ergebnis nach dem Fix (Lenovo, einmal eingesteckt): `POWERON W P`, ein einziger Boot, Contract 15 V / 3 A, VBUS 15,27 V. Die LED blinkt ≈ 11× langsam (WLAN + 5 s Wartezeit) und geht dann aus.

## Folgerungen

- **Hardware:** keine Änderung. Kein Brownout, sondern VBUS fällt ganz weg. Dagegen hilft kein Kondensator.
- **Firmware-Regel für alle Boards mit HUSB238:** Spannung nicht unmittelbar nach dem Einstecken wechseln, nicht erneut anfordern, wenn sie schon anliegt, und Reset-Schleifen erkennen. Das betrifft auch die ESPHome-Komponente `husb238_pd` (fordert nach einem Stromausfall die gespeicherte Spannung wieder an).
- **Lader-Matrix (B1):** Netzteile nicht nur auf „liefert die Spannung“, sondern auch auf „Wechsel direkt nach dem Einstecken“ prüfen.

## Offen

- Fix mit weiteren Netzteilen und mehrfachem Einstecken gegenprüfen (Apple 90 W, 20-W-Lader, Powerbank).
- Kürzeste Wartezeit ermitteln, die das Lenovo verträgt; ggf. mit PD-Analysator klären, ob das Netzteil einen Hard-Reset sendet.
