<h1> Judo Conversie/Herkomst Dashboard </h1>

<h2> About </h2>
<p>Dashboard made to visualise conversion from youth to senior judo tournaments, and origination of senior competitors in youth tournaments. The main goals of this project are to get insight into conversion and origination percentages between several tournaments, and observe trends over time. (https://larsvanoostrum1.github.io/judoconversie/index.html) </p>

<h2>Technicalities</h2>
<p>Plotly dashboards built using custom functions in python notebook, each individually exported to HTML files in the <code>plots/</code> folder.</p>

De rekenregels staan in [conversion.py](conversion.py), de grafieken in
[dashboard.py](dashboard.py). Zie [METHODOLOGIE.md](METHODOLOGIE.md) voor de
eerste kwalificerende prestaties en de selectie per grafiektype. De drie tabbladen
met staafgrafieken tonen ruwe data zonder leeftijds- of conversietijdfilter,
met A strikt vóór B. Herkomst telt alle medaillewinnaars per B-toernooieditie,
ook als zij eerder een B-medaille behaalden. De flowdiagrammen behouden hun observatietermijnen en
historische leeftijdsfilters.
Het lokale notebook importeert dezelfde functies.

Alle 54 grafieken opnieuw maken vanuit de lokale Podium-export:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python export_dashboard.py
python validate_dashboard.py
```

Een ander bronbestand of andere uitvoermap kan met `--data PAD` en `--output MAP`.
De bronbestanden en het lokale notebook blijven buiten versiebeheer.
Het geanonimiseerde [controleverslag](plots/validation_report.json) bevat de
bronhash, controles op de reeksen en de gebruikte termijnen per grafiek.
