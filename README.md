<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/custom_components/npo_top2000/brand/logo%402x.png" alt="Top 2000 voor Home Assistant" width="480">
</p>

<h1 align="center">NPO Radio 2 Top 2000 voor Home Assistant</h1>

<p align="center">
  Zie welk Top 2000-nummer nu draait, wat er hierna komt, en krijg een seintje als jouw favoriet eraan komt. 🎶
</p>

<p align="center">
  <a href="https://github.com/joenivl/ha-top2000/releases"><img src="https://img.shields.io/github/v/release/joenivl/ha-top2000?label=release&color=ff2d78" alt="Nieuwste release"></a>
  <img src="https://img.shields.io/badge/editie-2026-ff4b2b" alt="Editie 2026">
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.11%2B-ffb300" alt="Home Assistant 2026.11 of nieuwer">
  <img src="https://img.shields.io/badge/Marketplace-custom-160a2b" alt="Toe te voegen aan de Marketplace">
</p>

## Wat kan het?

- **Nu op de radio**: positie, artiest, titel, jaartal, hoes en maximaal drie fun facts
- **Hierna**: de komende 10 of 20 nummers
- **Historie en trend**: de posities uit eerdere edities, en of een nummer stijgt (↑), daalt (↓) of gelijk blijft (→)
- **Meldingen**: op artiest of titel, voor het huidige nummer en voor nummers die bijna komen, naar één of meer apparaten
- **Eigen dashboardkaart**: past zich aan je thema aan en zit er meteen bij
- **Fun facts**: gebaseerd op de officiële Top 2000-statistieken, plus 175 handgeschreven weetjes

De volledige lijst van 2026 zit in de integratie. Een nieuwe editie komt mee met een update; je meldingsregels en -instellingen blijven dan behouden.

## Installatie

Vereist Home Assistant 2026.11 of nieuwer.

### Via de Marketplace (aanbevolen)

De Marketplace is de opvolger van HACS en zit ingebouwd in Home Assistant.

[![Open in de Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=joenivl&repository=ha-top2000&category=integration)

Of handmatig toevoegen:

1. Ga naar **Settings → Marketplace** en kies rechtsboven **Add from link**
2. Vul bij **GitHub link** `joenivl/ha-top2000` in en kies **Add**
3. Open "NPO Radio 2 Top 2000" en installeer de integratie
4. Herstart Home Assistant

Home Assistant vraagt je om een koppeling met GitHub als je die nog niet hebt. Had je deze integratie al via HACS? Dan staat hij na de overstap naar 2026.11 vanzelf in de Marketplace.

### Handmatig

1. Kopieer de map `custom_components/npo_top2000` naar `<config>/custom_components/`
2. Herstart Home Assistant

## Instellen

1. Ga naar **Instellingen → Apparaten & diensten** en klik op **Integratie toevoegen**
2. Zoek "NPO Radio 2 Top 2000"
3. Kies je instellingen:

| Instelling | Keuze | Standaard |
|---|---|---|
| Aantal komende nummers om te tonen | 10 of 20 | 10 |
| Update interval | 15 tot 120 seconden | 30 |
| Notificaties inschakelen | aan of uit | aan |

Deze drie kies je bij het toevoegen. Wil je ze later wijzigen, verwijder de integratie dan en voeg hem opnieuw toe. Je meldingsregels blijven daarbij bewaard.

## Dashboardkaart

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/card.png" alt="De kaart in een licht thema, een donker thema en met de Top 2000-kleuren" width="800">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/card-compact.png" alt="De kleine kaart op een dashboard en de pop-up die opent als je erop tikt" width="800">
</p>

De kaart zit in de integratie; je hoeft niets extra's te installeren. Open je dashboard, kies **Kaart toevoegen** en zoek "NPO Radio 2 Top 2000". Zie je hem niet, ververs dan de pagina of herstart de app.

De kaart gebruikt de kleuren en het lettertype van je eigen thema. Kies bij **Weergave** voor "Klein, met pop-up" als je weinig ruimte hebt: je ziet dan één regel en met een tik opent de hele kaart. Draait er geen nummer, dan telt hij af naar de volgende Top 2000.

Alles is in te stellen op het scherm van de kaart, of in YAML:

```yaml
type: custom:npo-top2000-card
layout: full           # of compact: klein, met een pop-up
upcoming_count: 3      # aantal komende nummers, 0 tot en met 20
show_history: true     # posities per jaar
show_facts: true       # fun facts, wisselen om de 12 seconden
top2000_colors: false  # true voor de kleuren van het logo
```

De kaart vindt je sensoren zelf. Wil je ze toch kiezen, gebruik dan `entity` en `upcoming_entity`. Er worden nooit meer nummers getoond dan je bij de integratie hebt ingesteld (10 of 20).

## Meldingen

Je krijgt alleen meldingen als **Notificaties inschakelen** aan staat en er minstens één regel is. Klik bij de integratie op **Configureren**:

**Notificatie regel toevoegen**: kies *Artist* of *Title* en vul een zoekwoord in, bijvoorbeeld `Queen` of `Bohemian Rhapsody`. Een deel van de naam is genoeg en hoofdletters maken niet uit.

**Notificatie instellingen**:

| Instelling | Uitleg | Standaard |
|---|---|---|
| Notificatie doelen | Eén of meer doelen, gescheiden door komma's | `persistent_notification` |
| Notificeer voor huidige nummer | Melding zodra het nummer draait | aan |
| Notificeer voor komende nummers | Melding als het nummer bijna komt | uit |
| Komende posities om te controleren | `1,2,3` kijkt naar de eerstvolgende drie nummers | `1,2,3` |

**Bestaande regels beheren**: bekijk of verwijder je regels.

Een doel is de naam van een notify-actie, zoals `notify.mobile_app_iphone`. Je vindt ze bij de ontwikkelaarstools onder **Acties**; zoek op `notify`. Gebruik `persistent_notification` voor een melding in Home Assistant zelf.

Zo ziet een melding eruit:

```
NPO Radio 2 Top 2000

Binnenkort op Radio 2:
#11: Dire Straits - Brothers In Arms (1985)

💡 Mark Knopfler schreef dit ten tijde van de Falklandoorlog in 1982. Het gelijknamige album werd een van de eerste grote cd-hits.
```

## Sensoren

De namen hieronder gelden voor een nieuwe installatie. Bij een oudere installatie, of als je ze zelf hebt hernoemd, kunnen ze afwijken.

### `sensor.npo_top_2000_current_song`

Status: `#12: Dire Straits - Sultans Of Swing`

```yaml
position: 12
artist: Dire Straits
title: Sultans Of Swing
year: 1978
cover_art_url: https://npo-artistdb.b-cdn.net/images/...
detected_at: "2026-12-31T22:15:30.123456"
position_history:  # maximaal vijf eerdere noteringen, vanaf 2018
  - year: 2025
    position: 13
  - year: 2024
    position: 16
  - year: 2023
    position: 20
  - year: 2022
    position: 20
  - year: 2021
    position: 25
position_trend: ↑ 1  # ten opzichte van de laatste notering
position_trend_direction: up  # up, down of same
fun_fact_1: "Knopfler zag in een vrijwel lege pub een matig jazzbandje dat zich trots voorstelde als 'the Sultans of Swing'. De rest is geschiedenis."
fun_fact_2: "Vaste klant: staat al sinds de allereerste Top 2000 in 1999 elk jaar in de lijst."
fun_fact_3: "Eén van de 16 nummers van Dire Straits in de lijst van dit jaar."
```

De sensor is niet beschikbaar als er geen nummer uit de lijst draait.

### `sensor.npo_top_2000_upcoming_songs`

Status: het aantal komende nummers, bijvoorbeeld `10`

```yaml
count: 10
current_position: 12
songs:
  - position: 11
    artist: Dire Straits
    title: Brothers In Arms
    year: 1985
    cover_art_url: https://npo-artistdb.b-cdn.net/images/...
    position_history:
      - year: 2025
        position: 12
      # ...
    position_trend: ↑ 1
  - position: 10
    artist: Dolly Parton
    title: Jolene
    # ...
```

## Voorbeeld van een automatisering

```yaml
alias: Top 2000 - Queen op de radio
triggers:
  - trigger: state
    entity_id: sensor.npo_top_2000_current_song
    to:
conditions:
  - condition: template
    value_template: "{{ 'Queen' in (state_attr('sensor.npo_top_2000_current_song', 'artist') or '') }}"
actions:
  - action: notify.mobile_app_iphone
    data:
      title: Top 2000
      message: "Nu op Radio 2: {{ states('sensor.npo_top_2000_current_song') }}"
      data:
        image: "{{ state_attr('sensor.npo_top_2000_current_song', 'cover_art_url') }}"
```

## Veelgestelde vragen

**Waarom zie ik geen nummer?**
De integratie is gemaakt voor de uitzending van 25 tot en met 31 december. Daarbuiten kijkt hij elke 5 minuten en zie je alleen iets als er toevallig een nummer uit de lijst draait. Ook als er muziek van buiten de lijst draait, is de sensor leeg.

**Wat zie ik tijdens reclame of nieuws?**
Het laatste nummer blijft staan tot het volgende begint. NPO geeft alleen nummers door, geen reclame of nieuws.

**Hoe snel verschijnt een nieuw nummer?**
Tijdens de uitzending meestal binnen het ingestelde interval, zodra NPO het nummer doorgeeft.

**Waarom hebben sommige nummers minder historie?**
De integratie bevat de posities vanaf 2018. Nummers die een jaar niet in de lijst stonden, hebben voor dat jaar geen positie.

**Werkt dit ook met andere zenders?**
Nee, alleen met NPO Radio 2 en de Top 2000.

## Hoe werkt het?

- De lijst, historie en fun facts staan in een lokale SQLite-database.
- Het huidige nummer komt van NPO Radio 2. Lukt dat niet, dan is [onlineradiobox](https://onlineradiobox.com/nl/radio2/) de reserve.
- Schrijfwijzen kunnen verschillen, dus artiest en titel worden slim vergeleken met de lijst. Dat gebeurt alleen als er een ander nummer draait.
- De komende nummers volgen uit de positie in de lijst, want de Top 2000 telt af van 2000 naar 1.
- Hoezen zitten als link in de database. Werkt een link niet meer, dan is de hoes van NPO de reserve en daarna MusicBrainz.

## Ideeën voor later

- Actie om handmatig te verversen
- Aankondigingen via spraak

## Bronnen

- Lijst, statistieken en huidig nummer: [NPO Radio 2](https://www.nporadio2.nl/top2000)
- Historie: [Top2000app](https://github.com/Top2000app/data)
- Hoezen: NPO, Deezer, Apple Music en de [Cover Art Archive](https://musicbrainz.org/doc/Cover_Art_Archive) van MusicBrainz
- Cijfers in het logo en de kaart: [Rubik](https://fonts.google.com/specimen/Rubik) (SIL Open Font License)

Dit is een onofficieel project en is niet verbonden aan de NPO of NPO Radio 2.

## Licentie

[MIT](LICENSE)
