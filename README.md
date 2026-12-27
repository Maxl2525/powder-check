# Powder-Check

Rechnet für 24 Skigebiete in Tirol, Salzburg und Bayern, ob der Neuschnee am nächsten Morgen noch trocken ist oder ob Regen, Wärme oder ein Deckel ihn ruiniert haben.

- Eine einzelne HTML-Seite ohne Server. Die Daten lädt der Browser live.
- Rückblick 48 Stunden: GeoSphere Austria, INCA-Analyse. Prognose rund 60 Stunden: GeoSphere Austria, Ensemble 1 km.
- Lawinenstufen: Warndienste Tirol, Bayern und Salzburg über avalanche.report.
- Messwerte: Wetterstationen über avalanche.report.
- Karte: © OpenStreetMap-Mitwirkende, SRTM, Darstellung © OpenTopoMap (CC-BY-SA).
- `check.py` rechnet dasselbe als Text in der Konsole. Regeln und Punkte müssen mit `index.html` übereinstimmen.
- Rückmeldungen zum Schnee bleiben im Browser auf dem eigenen Gerät.

Die Regeln sind Startwerte und bisher nur an einem Tag eingestellt. Der Powder-Check sagt nichts über die Lawinensicherheit.
