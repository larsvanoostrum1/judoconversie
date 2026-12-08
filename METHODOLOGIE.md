# Conversie en herkomst

Regelversie: 8 december 2026. Eenheid bij conversie en flows: unieke individuele
judoka per reeks. Eenheid bij ruwe herkomst: unieke judoka per B-toernooieditie.
Een reeks betreft een combinatie van A-toernooien, B-toernooien, geslacht,
regiofilter en prestatieniveaus. Uitslagen van teams tellen niet mee.

## Eerste kwalificerende prestaties

Bij conversie wordt per prestatieniveau eerst de **eerste kwalificerende A-prestatie** in de
beschikbare historie vastgezet. Daarop volgt de **eerste kwalificerende
B-prestatie met een strikt latere toernooidatum**. Een B-prestatie op dezelfde
datum telt niet; een latere datum in hetzelfde kalenderjaar wel. Eerdere
B-prestaties verhinderen niet dat een latere B-prestatie kwalificeert.
Er wordt geen datum uit alleen een jaartal verzonnen.

Voorbeeld: eerste A-deelname in 2010, eerste A-medaille in 2011 en eerste
A-goud in 2014. De medaillereeks begint in 2011. De eerste B-medaille na die
datum telt, ook als in een later jaar een betere B-medaille is behaald.
De deelnamereeks kan voor dezelfde judoka in 2010 beginnen. Dit is eenmaal
per reeks, niet eenmaal over alle verschillende prestatieniveaus samen.

Bij conversie krijgt een judoka precies één A-jaar per reeks. Een eerste
A-prestatie vóór een gekozen startjaar wordt niet vervangen door een latere
A-prestatie binnen de selectie. Bij ruwe herkomst blijft iedere B-editie
staan en wordt per prestatieniveau gecontroleerd of een kwalificerende A
strikt vóór die B-prestatie is behaald. Een B-judoka zonder voorafgaande
kwalificerende A-prestatie blijft in de noemer van die editie.

De staafgrafieken tonen afzonderlijke reeksen met hun eigen noemer.
Ontbreekt een noemer, dan ontbreekt ook het percentage; dit wordt niet als
0% weergegeven. Hovers tonen de gekozen datums.

## Ruwe data in de drie tabbladen met staafgrafieken

De tabbladen **herkomst**, **conversie vanaf medaille** en **conversie naar
medaille** tonen alle beschikbare waarnemingen binnen de gekozen toernooien,
periode, geslacht en regio. Er geldt geen filter op leeftijd of geboortejaar,
geen uitsluiting wegens onbekende leeftijd en geen berekende observatietermijn.
Ook beschikbare uitslagen van vóór de hieronder beschreven dekkingsgrenzen
tellen mee. Bij conversie blijven de eerste kwalificerende A en de eerste
strikt latere B de gekozen prestaties; iedere judoka telt eenmaal per reeks.

Bij conversie lopen A en B tot en met het opgegeven eindjaar (in de exports
2026). Recente A-cohorten blijven in de noemer, ook als zij nog geen B hebben.
Zonder waargenomen conversies is het percentage 0% als de noemer positief is.
Bij herkomst tellen alle B-medaillewinnaars **per toernooieditie** binnen de
selectie mee, ook zonder aangetoonde eerdere A-prestatie en ook na eerdere
B-medailles. De exports tonen B vanaf 2016. Een editie is de combinatie van
toernooitype en jaar; WK en OS in hetzelfde jaar zijn afzonderlijke edities.
Dubbele bronrijen van dezelfde judoka binnen één editie tellen eenmaal.

Iedere B-medaille wordt gekoppeld aan de eerste kwalificerende A-prestatie
als die strikt eerder is behaald. Een A-prestatie op dezelfde datum of na
die B-medaille telt voor deze editie niet als herkomst; bij een latere
B-editie kan dezelfde A-prestatie wel meetellen. De noemer is voor alle
A-niveaus en U18/U21-bronnencombinaties gelijk binnen dezelfde B-editie en
hetzelfde geslacht en regiofilter. Een judoka kan in meerdere edities meetellen.

Recente cohorten hebben minder tijd gehad om te converteren. Verschillen in
historische uitslagdekking worden in deze ruwe staafgrafieken niet gecorrigeerd.
De Plotly-metadata markeert deze grafieken met `population: raw` en
`strict_a_before_b: true`; er zijn geen berekende leeftijds- of tijdsgrenzen.
Bij ruwe herkomst staat daarnaast `counting_unit: athlete_per_b_edition`.

## Flowdiagrammen

De flows zijn disjunct: iedere judoka staat in één A-groep en één B-groep.
Bij groepering op podium wordt de eerste A-medaille gebruikt als die is
waargenomen; anders de eerste A-deelname. Voor top 8 geldt hetzelfde.
De eerste latere B op het gekozen doelniveau telt; zonder doelprestatie
wordt de eerste latere B-deelname apart getoond. De gemiddelde conversietijd
voor het observatievenster gebruikt uitsluitend paren die het doelniveau halen.
Bij flows met afzonderlijke A-plaatsen wordt de eerste prestatie op de
hoogste waargenomen A-plaats gebruikt. De groepen zijn geen optelbare,
onafhankelijke schattingen van ieder mogelijk A-niveau.

## Tijd om te converteren bij flowdiagrammen

De gemiddelde conversietijd is het rekenkundig gemiddelde van de positieve
verschillen tussen de gekozen A- en B-datums, in dagen / 365,2425. Iedere
geconverteerde judoka levert één tijdsduur. De kalibratie gebruikt de beschikbare
A-historie en B-resultaten tot en met het gekozen B-eindjaar, vóór de selectie
op het berekende A-eindjaar. Dit voorkomt een circulaire afkapberekening.

```
observatietermijn = max(1, ceil(gemiddelde conversietijd in jaren))
laatste A-jaar = B-eindjaar - observatietermijn
```

Een expliciet eerder A-eindjaar kan de selectie verder beperken. Een expliciet
later A-eindjaar kan de benodigde observatietermijn niet verkorten. Zo is het
A-eindjaar altijd strikt eerder dan het B-eindjaar. Bij een gemiddelde van
5,2 jaar en B tot en met 2026 loopt A uiterlijk tot en met 2020.
Zonder waargenomen conversies is geen gemiddelde beschikbaar en wordt voor
die reeks geen conversiepercentage gepubliceerd. In de grafiektitel en de
Plotly-metadata staan gemiddelde, aantal conversies, termijn en eindjaren.

Deze termijn is gebaseerd op de **waargenomen converterende judoka's**.
Langere, nog onafgeronde trajecten ontbreken in dat gemiddelde. De methode
garandeert dus geen volledige carrièreobservatie of onvertekende uiteindelijke
conversiekans; er is geen overlevingsmodel toegepast.

## Historische leeftijd en dekking bij flowdiagrammen

De herkomstpopulatie moet jong genoeg zijn geweest bij het begin van de
bruikbare A-historie. De bovengrens is de leeftijd die iemand in dat kalenderjaar
bereikt. Jongere cohorten mogen later instromen: er wordt bij het eerste jaar
geen minimumleeftijd opgelegd.

| Toernooi | Bruikbare medailles vanaf | Bruikbare deelname vanaf | Maximale leeftijd vóór 2013 | Vanaf 2013 |
|---|---:|---:|---:|---:|
| WK cadetten | 2009 | 2009 | 16 | 17 |
| EK cadetten | 2000 | 2005 | 16 | 17 |
| WK junioren mannen | 2000 | 2000 | 19 | 20 |
| WK junioren vrouwen | 2000 | 2002 | 19 | 20 |
| EK junioren | 2000 | 2004 | 19 | 20 |
| EK U23 | 2003 | 2004 | 22 | 22 |
| EYOF | 2013 | 2013 | 16 | 17 |

Dit zijn **dekkingsjaren van de lokale export**, geen algemene claim over de
eerste toernooieditie. De deelnamegrenzen volgen de aanwezigheid van meer dan
alleen podium- of top-7-uitslagen; daarmee is volledigheid per editie nog niet
bewezen. WK junioren vrouwen 2000 bevat uitsluitend top 7; die prestaties mogen
wel voor top-7- en medaillereeksen gebruikt worden, maar niet voor deelname.
Een later gekozen A-startjaar verscherpt ook de herkomstgrens.

WK cadetten begon daadwerkelijk in 2009. Toen gold U17, dus maximaal 16 jaar:
**geboortejaar ≥ 2009 − 16 = 1993**. Vanaf 2013 werd de categorie U18;
die wijziging wordt niet met terugwerkende kracht toegepast.
Voor herkomst vanuit een combinatie van toernooien moet de judoka voor
**alle gekozen A-bronnen** binnen de waarneembare cohorten vallen. Zo bepaalt
EYOF-dekking vanaf 2013 mede de grens voor de brede U18-combinatie.

De leeftijdsfilter geldt bij de herkomstflowdiagrammen voor teller én noemer.
Verschillende combinaties kunnen verschillende noemers hebben. Deze filter
geldt niet voor de drie tabbladen met ruwe staafgrafieken.

Geboortegegevens worden afgeleid uit DoB, daarna YoB. Bekende geboortejaren
mogen binnen dezelfde naam en hetzelfde geslacht worden aangevuld wanneer
maar één expliciet geboortejaar voorkomt. Ontbreken beide, dan geeft een
voltooide leeftijd in jaar Y twee mogelijke geboortejaren: Y − leeftijd − 1
en Y − leeftijd. Alleen als het **oudste mogelijke geboortejaar** aan de grens
voldoet, mag de judoka mee. Onbekende, ongeldige of tegenstrijdige leeftijd
passeert de herkomstfilter niet.

## Bronnen en beperkingen

De lokale Podium-export `f305075de2044181a8c7897b9b1641ea.csv` bevat 246.168
rijen en 38 kolommen, met uitslagen vanaf 2000 tot en met 2026. Een rij is een
resultaat van een persoon of team bij een toernooi en gewichtsklasse. De
ruwe export wordt niet gewijzigd. De uitvoer behoudt bronrijverwijzingen bij
de gekozen prestaties. Er zijn geen stabiele atleet-ID's in deze export;
de koppeling gebruikt naam, geslacht en beschikbaar expliciet geboortejaar.
Naamvarianten blijven een beperking; verschillende expliciete geboortejaren
bij dezelfde naam worden niet automatisch samengevoegd. Zonder expliciet
geboortejaar blijft de koppeling op naam en geslacht een beperking.

Een eerste waargenomen prestatie is niet noodzakelijk de eerste prestatie in
de hele carrière. Afwezigheid van oude uitslagen bewijst geen niet-deelname.
De tabellen betreffen onderzoek en zijn geen individuele kwalificatiebesluiten.

Historische primaire bronnen, geraadpleegd op 7 december 2026:

- [IJF, vooruitblik WK cadetten 2017](https://www.ijf.org/news/show/cadet-world-championships-2017-santiago-preview): eerste WK cadetten in Budapest 2009.
- [Kroatische judobond, wijziging leeftijdscategorieën](https://judo.hr/new/476): per 1 januari 2013 cadetten U17 → U18 en junioren U20 → U21.
- [British Judo, leeftijdsgrens cadetten, 16 oktober 2012](https://www.britishjudo.org.uk/details-of-change-to-cadet-age-band/): kalenderjaar en vanaf 2013 maximaal 17 jaar.
- [British Judo, regels voor 2013, 17 december 2012](https://www.britishjudo.org.uk/british-judo-response-to-ijf-rule-testing/): junioren U21 en cadetten U18.
- [EJU, General Handbook, 28 april 2023](https://uploads.eju.net/2020/09/EJU_Handbook_General_20230428-1.pdf): U23 maximaal 22 jaar in het kalenderjaar.
- [Judo Austria, EYOF Utrecht 2013](https://www.judoaustria.at/neun-judoka-starten-beim-xii-eyof-in-utrecht-eroeffnung-durch-koenig-willem-alexander/): geboortejaren 1996 en 1997 voor die editie.

Reproductie: `python -m unittest discover -s tests -v`, vervolgens
`python export_dashboard.py` en `python validate_dashboard.py`.
Het geanonimiseerde `plots/validation_report.json` bevat de bronhash,
132 controles op ruwe bronreeksen, de exportcontroles en de metadata per grafiek.
Het lokale notebook importeert dezelfde functies.
