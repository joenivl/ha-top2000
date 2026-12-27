[← Terug naar de README](../README.md)

# Veelgestelde vragen

## Waarom zie ik geen nummer?

De integratie is gemaakt voor de uitzending van 25 tot en met 31 december. Daarbuiten vraagt hij niets op bij NPO Radio 2 en telt de kaart af naar de volgende eerste kerstdag. Ook als er tijdens de uitzending muziek van buiten de lijst draait, zie je geen nummer.

## Ik kan de kaart niet vinden

1. Herstart Home Assistant volledig nadat je de update hebt geïnstalleerd. Alleen de integratie opnieuw laden of toevoegen is niet genoeg.
2. Ververs je dashboard met Ctrl+Shift+R, of sluit de app af en open hem opnieuw.
3. Kies **Kaart toevoegen**, open het tabblad **Per kaart** en zoek "Top 2000".

## Wat zie ik tijdens reclame of nieuws?

Het laatste nummer blijft nog 2 minuten staan nadat het is afgelopen. Daarna zie je "Even geen Top 2000-nummer", met de komende nummers eronder. Zodra het volgende nummer begint, staat dat er weer.

## De kaart zegt "Ongeveer nu"

Dan is er al een kwartier geen nieuw nummer binnengekomen, terwijl de Top 2000 wel loopt. Dat ligt bij NPO: op nporadio2.nl staat de lijst met gedraaide nummers dan ook stil. De kaart en je meldingen gebruiken dan de tijden die NPO vooraf heeft gepland. Dat scheelt hooguit een paar minuten. Je hoeft niets te doen: zodra NPO weer nummers doorgeeft, klopt het weer precies.

## Hoe snel verschijnt een nieuw nummer?

Gemiddeld binnen zo'n 10 seconden nadat NPO het doorgeeft. NPO stuurt mee wanneer een nummer afloopt, dus de integratie kijkt rond het einde vaker en midden in een nummer minder vaak:

- Rond het einde van een nummer: elke 10 seconden
- Tijdens een nummer: hooguit elke 90 seconden
- Tijdens nieuws en reclame: elke 30 seconden
- Buiten de uitzending: nooit

## Waarom hebben sommige nummers minder historie?

De integratie bevat de posities vanaf 2018. Nummers die een jaar niet in de lijst stonden, hebben voor dat jaar geen positie.

## Werkt dit ook met andere zenders?

Nee, alleen met NPO Radio 2 en de Top 2000.

## Ik had de integratie al via HACS. Wat nu?

Na de overstap naar Home Assistant 2026.11 staat hij vanzelf in de Marketplace.

## Hoe werkt het?

- De lijst, historie en fun facts staan in een lokale SQLite-database.
- De fun facts over de nummers zijn geschreven met onder meer NPO Radio 2, Songfacts, Wikipedia en interviews als bronnen. Klopt er een niet? [Laat het weten](https://github.com/joenivl/ha-top2000/issues).
- Het huidige nummer komt van NPO Radio 2. Lukt dat niet, dan is [onlineradiobox](https://onlineradiobox.com/nl/radio2/) de reserve.
- Schrijfwijzen kunnen verschillen, dus artiest en titel worden slim vergeleken met de lijst. Dat gebeurt alleen als er een ander nummer draait.
- De komende nummers volgen uit de positie in de lijst, want de Top 2000 telt af van 2000 naar 1.
- Hoezen zitten als link in de database. Werkt een link niet meer, dan is de hoes van NPO de reserve en daarna MusicBrainz.
