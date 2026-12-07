# Monitoraggio SpainOS ↔ Stivale

File aggiornato dal controllo settimanale programmato. Ogni controllo aggiunge una sezione in cima
con le novità di spainos.com e lo stato di Stivale.

## Controllo del 7/12/2026

**Novità di SpainOS:** non verificabili. In questo controllo spainos.com non era leggibile: la lettura web è
rimasta in attesa di un'autorizzazione mai concessa e la rete del controllo blocca il sito. La fotografia di
riferimento del 5/12 resta invariata.

**Stato di Stivale:**
- "Aggiorna i dati e pubblica il sito" (oraria): funziona. L'ultima esecuzione programmata (15:01 UTC) è
  riuscita, e così anche la pubblicazione delle 16:00 (deployment github-pages "success" alle 16:01 UTC).
  Due esecuzioni avviate da push sono fallite (14:51 e 16:00 UTC) nel passo `actions/deploy-pages`
  ("Fetching artifact metadata failed… No artifacts named github-pages"). È un errore transitorio di
  GitHub e l'esecuzione successiva ha pubblicato regolarmente. Non serve intervenire.
- "Dati annuali (ISTAT)" ora si chiama "Dati periodici (ISTAT, Salute, OpenStreetMap, orario Trenitalia)":
  le ultime 10 esecuzioni sono riuscite (l'ultima alle 14:12 UTC). Un solo fallimento il 5/12 alle 17:56
  nel passo "Salva", già superato dalle esecuzioni successive.
- Funzionano anche "Qualità dell'aria (EEA)" (ultima alle 13:53 UTC), "Rischio frane e alluvioni"
  (6/12) ed "Esplora fonti".
- meta.json (generato il 7/12 alle 14:24 UTC): carburanti estratti il 6/12 (20.791 impianti), quindi freschi.
  Ci sono le rinnovabili (aggiornate il 21/10, 7.896 comuni) e la popolazione (1/1/2026, 58.942.828 residenti).
  Aria, terremoti e incendi sono del giorno.
- Sito pubblicato: dalla rete del controllo non si può raggiungere github.io. Il deployment più recente
  risulta "success" su https://samusm96-oss.github.io/Stivale/.
- PNRR: `pnrr.estrazione` = 2026-06-13. Non è stato possibile leggere il catalogo di ItaliaDomani
  (sito bloccato dalla rete del controllo). Sono passati quasi 6 mesi, quindi è probabile che ci sia
  una nuova data di osservazione: controllare a mano e, se è cambiata, rilanciare `scripts/pnrr.py`.

**Avanzamento sui prossimi livelli:** tutti i candidati 1-6 sono fatti, tranne allerte GDACS, autovelox
e flusso ufficiale dei treni in diretta. Lo stato del NAP (SIRI Trenitalia/RFI) non è stato verificato
in questo controllo. Dall'ultima fotografia sono arrivati: scheda del comune con clima ERA5, pagina
"Confronta" tra due comuni, foto del Geoportale e scuole, Camera e Senato in meta.json.

**Prossimo livello suggerito:** acque di balneazione, l'equivalente delle "zonas de baño" di SpainOS
nella vista Agua. Fonte: Portale Acque del Ministero della Salute (open data delle acque di balneazione,
con punti di prelievo, classificazione e divieti per comune). "Esplora fonti" la sta già esaminando.
Poi le allerte GDACS (API pubblica GeoJSON), da affiancare a terremoti e incendi.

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
