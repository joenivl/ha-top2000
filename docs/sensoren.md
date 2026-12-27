[← Terug naar de README](../README.md)

# Sensoren

De namen hieronder gelden voor een nieuwe installatie. Bij een oudere installatie, of als je ze zelf hebt hernoemd, kunnen ze afwijken.

## `sensor.npo_top_2000_current_song`

Status: `#12: Dire Straits - Sultans Of Swing`

```yaml
position: 12
artist: Dire Straits
title: Sultans Of Swing
year: 1978
cover_art_url: https://npo-artistdb.b-cdn.net/images/...
detected_at: "2026-12-31T22:15:30.123456"
position_history:  # maximaal vijf eerdere noteringen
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
position_trend: ↑ 1  # ten opzichte van vorig jaar, of "Terug" of "Nieuw"
position_trend_direction: up  # up, down, same, returning of new
fun_fact_1: "Knopfler zag in een vrijwel lege pub een matig jazzbandje dat zich trots voorstelde als 'the Sultans of Swing'. De rest is geschiedenis."
fun_fact_2: "Harry uit de tekst speelt alleen 's avonds. Overdag heeft hij gewoon een baan."
fun_fact_3: "Sinds de eerste Top 2000 in 1999 nog nooit gemist. In 2001 haalde het plek 10. Van de 16 van Dire Straits is dit de nummer 2."
```

Draait er geen nummer uit de lijst, dan zijn deze attributen er niet en is de status:

- `off_air` ("Wacht op de Top 2000"): buiten de uitzending
- `no_song` ("Geen Top 2000-nummer"): tijdens de uitzending. Geeft NPO al een kwartier geen nieuwe nummers door, dan staat er `stalled: true` bij

De sensor is alleen niet beschikbaar als NPO Radio 2 niet te bereiken is.

## `sensor.npo_top_2000_upcoming_songs`

Status: het aantal komende nummers. Dat is `20`, en aan het einde van de lijst minder

```yaml
count: 11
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
    position_trend_direction: up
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
