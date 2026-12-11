# Orbit-Simulator

Der Simulator zeigt einen Erdumlauf in der Bahnebene und berechnet, wie lange
der Satellit während dieses Umlaufs im Sonnenlicht und im Erdschatten ist.
Er benötigt Python 3 und verwendet ausschließlich die Standardbibliothek.

```sh
python3 orbit_simulator.py
open orbit.svg
```

Der Standardlauf verwendet einen Kreisorbit in 500 km Höhe. Die Grafik zeigt
beleuchtete Bahnabschnitte in Orange und Schattenabschnitte in Violett.

```sh
python3 orbit_simulator.py --a-km 7200 --e 0.05 --inclination-deg 51.6 \
  --raan-deg 40 --arg-perigee-deg 25 --sun-ra-deg 120 --sun-dec-deg 15 \
  --output beispiel.svg
```

`--a-km` ist die große Halbachse **ab Erdmittelpunkt**. Für einen Kreisorbit
addierst du zur Bahnhöhe den Erdradius von 6378,137 km. Die Bahnwinkel und die
Sonnenrichtung beziehen sich auf dasselbe äquatoriale Koordinatensystem.
Standardmäßig stehen alle Winkel auf 0 Grad. Mit `--help` siehst du alle Optionen.

Das Modell verwendet eine Keplerbahn, eine kugelförmige Erde und eine für den
Umlauf festgelegte Sonnenrichtung. Der Erdschatten wird als Zylinder modelliert,
ohne Halbschatten. Die Dauer ergibt sich aus gleich langen Zeitintervallen,
deren Mittelpunkte auf Schatten geprüft werden. Mit `--steps` kannst du die
zeitliche Auflösung erhöhen.
