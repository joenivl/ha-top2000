# Werkwijze voor dit project

Home Assistant-integratie voor de NPO Radio 2 Top 2000. Teksten voor gebruikers zijn in het Nederlands, kort en luchtig.

## Fun facts

Per nummer hooguit drie: één of twee over het nummer zelf en één over de lijst (positie, historie, hoe vaak de artiest erin staat).

- `tools/fun_facts/liedjes.txt`: de geschreven weetjes, `positie|artiest|titel|weetje|weetje`
- `tools/fun_facts/historie.json`: posities per jaar. Bij `"zeker": false` is de historie onvolledig en doet het weetje over de lijst geen uitspraak over records of aantallen
- `tools/fun_facts/build.py`: maakt de weetjes over de lijst, met wisselende zinnen, en zet alles in de database. `--check` controleert alleen

### Zo schrijf je ze

1. Verzamel per nummer bronnen: de tekst op nporadio2.nl, Songfacts en de Engelse en Nederlandse Wikipedia. Genius en AllMusic weigeren automatische verzoeken, en top40.nl en secondhandsongs staan ze niet toe in robots.txt: sla die over.
2. Vraag Wikipedia-pagina's gebundeld op en wacht zo lang als `retry-after` aangeeft.
3. Schrijf elk weetje zelf, neem geen zinnen over. Houd het onder de 180 tekens en gebruik geen naam zonder uitleg als niet iedereen die kent.
4. Het moet kloppen. Spreken bronnen elkaar tegen of twijfel je, laat het dan weg. In de teksten van NPO zitten ook fouten.
5. Elk nummer krijgt minstens één weetje over zichzelf. Niets gevonden? Zoek dan verder: Nederlandse titels staan op Wikipedia met alleen de eerste letter als hoofdletter ("Lichtje branden"), soms met de artiest erachter, en anders helpt een gewone zoekopdracht (interviews, nieuws, de site van de artiest).

## Uitzendtijden

`tools/uitzendtijden.py` zet per nummer de tijd waarop NPO het verwacht te draaien in de database (`expected_at`). De integratie gebruikt die als NPO een kwartier lang geen nummers doorgeeft of niet bereikbaar is.

## Nieuwe lijst of nieuwe weetjes

Verhoog `DATABASE_VERSION` in `const.py` en draai daarna `python tools/fun_facts/build.py`. Dat zet dezelfde versie in de database, waarna bestaande installaties hem overnemen. Verhoog ook `version` in `manifest.json`.

Bij een nieuwe lijst draai je eerst nog `python tools/uitzendtijden.py`.
