[← Terug naar de README](../README.md)

# Meldingen

Je krijgt alleen meldingen tijdens de Top 2000, als **Notificaties inschakelen** aan staat en er minstens één regel is. Klik bij de integratie op **Configureren**.

## Regel toevoegen

Kies **Notificatie regel toevoegen**, daarna *Artist* of *Title* en vul een zoekwoord in, bijvoorbeeld `Queen` of `Bohemian Rhapsody`. Een deel van de naam is genoeg en hoofdletters maken niet uit.

## Instellingen

Onder **Notificatie instellingen**:

| Instelling | Uitleg | Standaard |
|---|---|---|
| Notificatie doelen | Eén of meer doelen, gescheiden door komma's | `persistent_notification` |
| Notificeer voor huidige nummer | Melding zodra het nummer draait | aan |
| Notificeer voor komende nummers | Melding als het nummer bijna komt | uit |
| Komende posities om te controleren | `1,2,3` kijkt naar de eerstvolgende drie nummers | `1,2,3` |

Onder **Bestaande regels beheren** kun je regels bekijken of verwijderen.

## Doelen

Een doel is de naam van een notify-actie, zoals `notify.mobile_app_iphone`. Je vindt ze bij de ontwikkelaarstools onder **Acties**; zoek op `notify`. Gebruik `persistent_notification` voor een melding in Home Assistant zelf.

## Voorbeeld

```
NPO Radio 2 Top 2000

Binnenkort op Radio 2:
#11: Dire Straits - Brothers In Arms (1985)

💡 Mark Knopfler schreef dit ten tijde van de Falklandoorlog in 1982. Het gelijknamige album werd een van de eerste grote cd-hits.
```
