# Emergency Silent Engines

*A Design Study of Fully Autonomous Computing for Fire Services, Emergency Medical Services, and Civil Protection*

Fabian Broszio and Maximillian Schillinger

[English](#english) · [Deutsch](#deutsch)

## English

The study asks which tasks emergency services could delegate to autonomous software, how to recover confirmed work after an outage and when a mobile data centre would help. The five CSV files below contain the study's scenarios, assumptions and model outputs. All scenarios are hypothetical. No vehicle was built or tested.

## Deutsch

Die Studie untersucht, welche Aufgaben Einsatzkräfte an autonome Software übertragen könnten, wie sich bestätigte Arbeitsstände nach einem Ausfall wiederherstellen lassen und wann ein mobiles Rechenzentrum helfen könnte. Die fünf CSV-Dateien enthalten die Szenarien, Annahmen und Modellrechnungen der Studie. Alle Szenarien sind fiktiv. Ein Fahrzeug wurde weder gebaut noch erprobt.

## Data / Daten

| CSV | English | Deutsch |
| --- | --- | --- |
| [Catalogue / Katalog](data/hazard-catalogue.csv) | 112 hazards with proposed applications, in no particular order of risk | 112 Gefährdungen mit Anwendungsvorschlägen, ohne Risikorangfolge |
| [Exercise / Übung](data/exercise-trace.csv) | 22 scripted events, from a staffing conflict to a software rollback. Each `hazard_id` refers to the catalogue’s `id` column. | 22 vorgegebene Ereignisse vom Dienstplankonflikt bis zur Rückkehr zur vorigen Softwareversion. Die Spalte `hazard_id` verweist auf `id` im Katalog. |
| [S1 · Costs / Kosten](data/S1-cost-assumptions.csv) | Earlier vehicle budget and illustrative electricity costs | Frühere Fahrzeugkalkulation und Beispielrechnung für Stromkosten |
| [S2 · Relay / Funk](data/S2-relay-design-inputs.csv) | Radio link and fuel assumptions for the relay trailer (200 L), separate from the vehicle’s generator trailer (220 L) | Funkstrecke und Kraftstoffbedarf des Funkmastanhängers (200 l). Der separate Stromerzeuger für das Fahrzeug hat einen 220-l-Tank. |
| [Heat balance / Wärmebilanz](data/thermal-sweep.csv) | 51 steady-state calculations at outdoor temperatures from 0 to 50 °C | 51 stationäre Berechnungen bei Außentemperaturen von 0 bis 50 °C |

## Reproduce the calculations / Rechnungen nachvollziehen

```sh
python3 verify.py
```

[The script](verify.py) uses only the Python standard library. It checks the catalogue and exercise, recalculates the cost and fuel examples and compares all 51 heat balances with the CSV. The thermal scenario holds IT load at 15 kW to test sustained operation in sunlight. At 40 °C, heat load exceeds available cooling by 13.69 kW. This calculation cannot establish how long a brief peak would be safe.

[Das Skript](verify.py) benötigt nur die Python-Standardbibliothek. Es prüft Katalog und Übungsablauf, berechnet die Kosten- und Kraftstoffbeispiele nach und vergleicht alle 51 Wärmebilanzen mit der CSV-Datei. Für den Dauerbetrieb in der Sonne setzen wir rechnerisch eine konstante IT-Last von 15 kW an. Bei 40 °C Außentemperatur fehlen dann 13,69 kW Kühlleistung. Wie lange eine kurze Lastspitze zulässig wäre, lässt sich daraus nicht ableiten.
