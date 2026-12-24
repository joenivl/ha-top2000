[← Terug naar de README](../README.md)

# Dashboardkaart

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/card.png" alt="De kaart in een licht thema, een donker thema en met de Top 2000-kleuren" width="800">
</p>

## Toevoegen

De kaart zit in de integratie. Open je dashboard, kies **Kaart toevoegen**, open het tabblad **Per kaart** en zoek "NPO Radio 2 Top 2000". Zie je hem niet, ververs dan de pagina of herstart de app.

## Weergaves

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/card-compact.png" alt="Links de kleine kaart en het aftellen, rechts de pop-up die opent als je op de kleine kaart tikt" width="800">
</p>

- **Normaal**: het huidige nummer met hoes, posities per jaar, fun facts en de komende nummers.
- **Klein, met pop-up**: één regel op je dashboard. Een tik opent de hele kaart.

Tot de uitzending begint telt de kaart af. Draait er dan toevallig een nummer uit de lijst, dan zie je alleen dat nummer; de komende nummers staan er pas tijdens de Top 2000, want dan is de volgorde bekend. Draait er tijdens de uitzending muziek van buiten de lijst, of is er nieuws of reclame, dan zie je "Even geen Top 2000-nummer" en wat er hierna komt. Heeft een nummer geen hoes, dan toont de kaart het logo.

## Kleuren

De kaart gebruikt de kleuren en het lettertype van je eigen thema. Liever de kleuren van het logo? Zet dan **Top 2000-kleuren gebruiken** aan.

## Instellingen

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
