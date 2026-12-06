# Monitoraggio SpainOS ↔ Stivale

File aggiornato dal controllo settimanale programmato. Ogni controllo aggiunge una sezione in cima
con le novità di spainos.com e lo stato di Stivale.

## Fotografia di riferimento di SpainOS (5/12/2026, sera)

**Viste:** Resumen, Tráfico, Puntos negros, Transporte, Energía, Agua, Riesgos, Directo, Webcams.

**Indicatori in alto:** Población, PIB, Paro, Inflación, Deuda, Embalses, Renta, Luz, Suelo vacío.

**Sezioni:** Hoy, Webcams, TV y radio · Sociedad, Bienestar, Sanidad, Educación, Lenguas, Cultura, Deportes,
Historia, Tercer sector, Gastronomía · Economía, Trabajo, Finanzas, Vivienda, Turismo · Territorio, Agricultura,
Energía, Transporte, Agua y servicios, Clima, Riesgos · Quién es quién, Poder económico, Poder mediático,
Transparencia · Gobierno, Política, Justicia, Interior, Defensa, Privacidad · Internacional, Fronteras ·
Calculadoras e índices.

**Livelli della mappa:**
- Energía: centrali nucleari, residui radioattivi (ENRESA), gas/raffinerie/idrogeno, parchi eolici, impianti
  solari, centrali idroelettriche, centrali termiche, rete elettrica 220-400 kV, distributori.
- Agua: invasi (riempimento settimanale), zone di balneazione, stazioni idrometriche, sbarramenti demoliti,
  relitti, zone inondabili T=100/T=500 e marine (WMS).
- Transporte: aeroporti, porti, terminal intermodali, stazioni, treni regionali e AV in diretta, aerei, navi,
  punti di ricarica, bike sharing in diretta.
- Tráfico: strade/treno/metro, incidenti in diretta, telecamere, autovelox DGT, punti neri.
- Servicios: scuole, ospedali, farmacie, supermercati, stazioni, parchi.
- Riesgos: incendi attivi, terremoti 10 giorni, faglie attive, allerte GDACS, qualità dell'aria in diretta,
  stazioni qualità dell'aria, industria ETS/discariche/inceneritori, aree protette, rumore (WMS), rilievo (WMS).
- Defensa: basi militari, interferenze GPS, caserme, sedi del potere.
- En directo: avvistamenti fauna, satelliti, webcam.
- Extra: "Dónde vivimos (3D)" (popolazione su griglia in 3D).

## Stato di Stivale (5/12/2026)

Livelli: popolazione ISTAT, reddito IRPEF, PNRR, rinnovabili GSE, centrali, distributori MIMIT,
punti di ricarica PUN (2024), terremoti INGV 30 giorni, incendi e anomalie termiche NASA FIRMS (7 giorni, ogni ora),
stazioni ferroviarie, aeroporti, porti e ospedali (OpenStreetMap, ogni mese).

Prossimi candidati (fonti italiane aperte, in ordine di valore/fattibilità):
1. ~~Qualità dell'aria (EEA, ogni 3 ore)~~ fatto il 6/12.
2. ~~Treni: stazioni e rete Trenitalia per treni al giorno~~ fatto il 6/12; ritardi in diretta senza fonte aperta (ViaggiaTreno blocca i server).
3. ~~Incendi attivi (NASA FIRMS)~~ fatto il 5/12; allerte GDACS.
4. ~~Aree protette (EUAP/Natura 2000)~~ fatto il 6/12; ~~rischio idrogeologico per comune (ISPRA IdroGEO)~~ fatto il 6/12.
5. ~~Aeroporti, porti, stazioni, ospedali (OpenStreetMap)~~ fatto il 5/12; ~~farmacie (Ministero della Salute)~~ fatto il 6/12; autovelox, scuole.
6. ~~Lavoro per provincia (ISTAT forze di lavoro)~~ fatto il 6/12; ~~sanità territoriale (Ministero della Salute)~~ fatto il 6/12; ~~Parlamento (politiche 2022 per comune e collegi)~~ fatto il 6/12.

- 6/12: livello "Treni in tempo reale" tramite feed GTFS-RT di BusOne (non ufficiale). Da controllare ogni settimana: se il NAP (cciss.it/nap) pubblica un flusso SIRI di Trenitalia/RFI, passare alla fonte ufficiale.
