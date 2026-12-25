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

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/card.png" alt="De kaart in een licht thema, een donker thema en met de Top 2000-kleuren" width="800">
</p>

## Wat kan het?

- **Nu op de radio**: positie, artiest, titel, jaartal, hoes en fun facts
- **Hierna**: de komende 10 of 20 nummers
- **Historie en trend**: de posities uit eerdere edities, en of een nummer stijgt, daalt, nieuw is of terug is van weggeweest
- **Meldingen**: een seintje als jouw artiest of nummer draait of bijna komt, per apparaat in te stellen
- **Eigen dashboardkaart**: groot of klein, in de stijl van je eigen thema

De volledige lijst van 2026 zit in de integratie, met bijna 3000 geschreven weetjes: over het nummer zelf, en over zijn plek in de lijst.

## Installatie

Vereist Home Assistant 2026.11 of nieuwer. Je installeert hem via de Marketplace, de ingebouwde opvolger van HACS.

[![Open in de Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=joenivl&repository=ha-top2000&category=integration)

1. Klik op de knop hierboven, of ga naar **Settings → Marketplace → Add from link** en vul `joenivl/ha-top2000` in
2. Installeer "NPO Radio 2 Top 2000" en herstart Home Assistant
3. Ga naar **Instellingen → Apparaten & diensten**, klik op **Integratie toevoegen** en zoek "NPO Radio 2 Top 2000"

<details>
<summary>Installeren zonder de Marketplace</summary>

Kopieer de map `custom_components/npo_top2000` naar `<config>/custom_components/`, herstart Home Assistant en ga verder met stap 3.

</details>

Bij het toevoegen kies je het aantal komende nummers (10 of 20) en hoe vaak hij ververst als er geen nummer draait (15 tot 120 seconden). Later wijzigen? Verwijder de integratie en voeg hem opnieuw toe. Je meldingen moet je dan ook opnieuw toevoegen.

## Dashboardkaart

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/card-compact.png" alt="Links de kleine kaart en het aftellen, rechts de pop-up die opent als je op de kleine kaart tikt" width="800">
</p>

Kies op je dashboard **Kaart toevoegen**, open het tabblad **Per kaart** en zoek "NPO Radio 2 Top 2000". Weinig ruimte? Kies dan bij **Weergave** voor "Klein, met pop-up". Buiten de uitzending telt de kaart af naar de volgende Top 2000.

## Meldingen

<p align="center">
  <img src="https://raw.githubusercontent.com/joenivl/ha-top2000/main/assets/notifications.png" alt="Links de lijst met meldingen en een melding in Home Assistant, rechts het scherm waarop je een melding instelt" width="800">
</p>

Ga naar **Instellingen → Apparaten & diensten → NPO Radio 2 Top 2000** en klik op **Melding toevoegen**. Kies je artiesten en nummers uit de lijst, en naar welke telefoon de melding gaat. Je kunt voor elk apparaat een eigen melding maken en meteen een testmelding sturen.

## Meer uitleg

- [Dashboardkaart](https://github.com/joenivl/ha-top2000/blob/main/docs/kaart.md): weergaves, kleuren en instellingen
- [Meldingen](https://github.com/joenivl/ha-top2000/blob/main/docs/meldingen.md): alle instellingen voor meldingen
- [Sensoren](https://github.com/joenivl/ha-top2000/blob/main/docs/sensoren.md): alle gegevens, met een voorbeeld van een automatisering
- [Veelgestelde vragen](https://github.com/joenivl/ha-top2000/blob/main/docs/vragen.md): ook over reclame en hoe het werkt

## Bronnen

- Lijst, statistieken en huidig nummer: [NPO Radio 2](https://www.nporadio2.nl/top2000)
- Historie: [Top2000app](https://github.com/Top2000app/data)
- Hoezen: NPO, Deezer, Apple Music en de [Cover Art Archive](https://musicbrainz.org/doc/Cover_Art_Archive) van MusicBrainz
- Cijfers in het logo en de kaart: [Rubik](https://fonts.google.com/specimen/Rubik) (SIL Open Font License)

Dit is een onofficieel project en is niet verbonden aan de NPO of NPO Radio 2.

## Licentie

[MIT](LICENSE)
