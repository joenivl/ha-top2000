[← Terug naar de README](../README.md)

# Meldingen

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/notifications.png" alt="Links de lijst met meldingen en een melding in Home Assistant, rechts het scherm waarop je een melding instelt" width="800">
</p>

Je krijgt een melding als een artiest of nummer van jouw keuze draait of bijna komt, alleen tijdens de Top 2000. Klik bij de integratie op **Melding toevoegen**.

Je kunt meer meldingen maken, bijvoorbeeld een voor je eigen telefoon en een voor de tablet in de woonkamer. Past een nummer bij meer meldingen, dan krijgt elk apparaat er toch maar één. Aanpassen of verwijderen doe je bij de melding zelf.

| Instelling | Uitleg |
|---|---|
| Naam | Zo herken je de melding in de lijst |
| Artiesten | Kies uit de lijst. `Queen` geeft ook "Queen & David Bowie", maar niet "Queens Of The Stone Age" |
| Nummers | Kies uit de lijst |
| Stuur naar | Je telefoon of een andere plek. Kies *Home Assistant* voor een melding in Home Assistant zelf |
| Melding als het nummer begint | Standaard aan |
| Hoeveel nummers van tevoren | Bij 3 krijg je één melding zodra het nummer binnen drie nummers komt. Kies 0 voor geen melding vooraf |
| Stuur nu een testmelding | Zo weet je meteen of het werkt |

Bij artiesten en nummers kun je ook zelf iets typen, zoals `Borsato`. Je krijgt dan een melding bij alles waar dat in voorkomt. Hoofdletters maken niet uit.

Geeft NPO even geen nummers door, dan gaan je meldingen door op de geplande tijden. Er staat dan "Ongeveer nu op Radio 2".

Staat je telefoon niet in de lijst? Installeer dan de Home Assistant-app, log in en sta meldingen toe.

Kom je van versie 0.3.6 of ouder? Je regels staan dan samen in één melding: "Mijn favorieten".

## Voorbeeld

```
NPO Radio 2 Top 2000

Over 3 nummers op Radio 2:
#11: Dire Straits - Brothers In Arms (1985)

💡 Mark Knopfler schreef dit ten tijde van de Falklandoorlog in 1982. Het gelijknamige album werd een van de eerste grote cd-hits.
```
