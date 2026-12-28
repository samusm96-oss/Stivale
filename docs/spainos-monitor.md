# Monitoraggio SpainOS ↔ Stivale

File aggiornato dal controllo settimanale programmato. Ogni controllo aggiunge una sezione in cima
con le novità di spainos.com e lo stato di Stivale.

## Controllo del 28/12/2026

**Novità di SpainOS:** non verificabili per la quarta settimana di fila. La lettura di spainos.com è stata di nuovo
rifiutata (autorizzazione per il dominio non concessa) e la ricerca web non trova pagine del sito. La fotografia di
riferimento del 5/12 resta invariata. Per sbloccare i controlli bisogna consentire spainos.com, italiadomani.gov.it,
goatcounter.com e github.io nelle impostazioni di rete di Claude (claude.ai → Impostazioni → Capacità).

**Stato di Stivale:**
- "Aggiorna i dati e pubblica il sito" (oraria): dal 21/12 sono partite 30 esecuzioni (circa 4 al giorno invece di 24,
  GitHub continua a saltare la pianificazione). 29 riuscite, 1 fallita (21/12 18:50 UTC) nel solito errore transitorio
  di `actions/deploy-pages` ("No artifacts named github-pages"); le esecuzioni successive hanno pubblicato.
  Ultima esecuzione 28/12 07:57 UTC, riuscita.
- "Dati periodici (ISTAT, Salute, OpenStreetMap, orario Trenitalia)": eseguito il 22/12 alle 14:22 UTC, riuscito
  (aggiornati ISTAT, OpenStreetMap e orario Trenitalia).
- "Qualità dell'aria (EEA)": regolare, 24 esecuzioni dal 21/12, tutte riuscite; ultima il 28/12 alle 11:57 UTC.
- "Esplora fonti" (ultima 9/12) e "Rischio frane e alluvioni" (ultima 6/12): nessuna esecuzione nuova, ultime riuscite.
- meta.json (generato il 28/12 alle 07:57 UTC): carburanti estratti il 27/12 (20.800 impianti), quindi freschi (1 giorno).
  Rinnovabili presenti (21/10, 7.896 comuni). Popolazione presente (1/1/2026, ora 58.907.354 residenti: il dato è
  cambiato con l'aggiornamento ISTAT del 22/12, prima era 58.942.828).
- Sito pubblicato: github.io non raggiungibile dalla rete del controllo; l'ultimo deployment github-pages
  (28/12 07:58 UTC) risulta "success" su https://samusm96-oss.github.io/Stivale/.
- PNRR: `pnrr.estrazione` = 2026-06-13. Il catalogo di ItaliaDomani non era leggibile (accesso rifiutato). Sono passati
  più di 6 mesi: controllare a mano la data di osservazione di "Progetti del PNRR" e, se è cambiata, rilanciare
  `scripts/pnrr.py`. A dicembre ISTAT e Ragioneria hanno pubblicato una nuova nota su investimenti PNRR e indicatori
  territoriali, segno che ci sono dati più recenti.

**Visite della settimana:** dati non disponibili per la terza settimana. Il workflow "Visite settimanali (GoatCounter)"
è fallito anche il 28/12 (14:26 UTC) con lo stesso errore: "GoatCounter ha risposto 404 a
https://stivaleit.goatcounter.com/api/v0/stats/total: {"error":"not found"}". Il segreto GOATCOUNTER_TOKEN è presente.
Va verificato su goatcounter.com che il sito "stivaleit" esista ancora con quel codice e che il token appartenga a
quell'account con il permesso di lettura delle statistiche; poi aggiornare il segreto e avviare il workflow a mano.
docs/visite.csv contiene ancora solo la settimana 2–8/12 (0 visite).

**Avanzamento sui prossimi livelli:** nessun commit sul sito o sui livelli dal 21/12, solo aggiornamenti automatici
dei dati. Restano aperti: acque di balneazione, allerte GDACS, autovelox, flusso ufficiale dei treni (NAP non verificato).

**Prossimo livello suggerito:** le allerte meteo-idrogeologiche della Protezione Civile, l'equivalente italiano delle
allerte della vista Riesgos di SpainOS. Fonte: repository GitHub pubblico del Dipartimento
(pcm-dpc/DPC-Bollettini-Criticita-Idrogeologica-Idraulica), con il bollettino di criticità giornaliero per zona di
allerta in GeoJSON; si leggerebbe dal workflow orario come terremoti e incendi, senza blocchi di rete. Resta valida in
alternativa l'acqua di balneazione dal Portale Acque del Ministero della Salute.

## Controllo del 21/12/2026

**Novità di SpainOS:** non verificabili per la terza settimana di fila. La lettura di spainos.com è stata di nuovo
rifiutata (autorizzazione per il dominio non concessa), la rete del controllo blocca il sito e la ricerca web non dà
risultati sul sito. La fotografia di riferimento del 5/12 resta invariata. Per sbloccare i prossimi controlli bisogna
consentire spainos.com, italiadomani.gov.it, goatcounter.com e github.io nelle impostazioni di rete di Claude.

**Stato di Stivale:**
- "Aggiorna i dati e pubblica il sito" (oraria): dal 14/12 sono partite 27 esecuzioni (circa 4 al giorno invece di 24:
  GitHub continua a saltare la pianificazione, ma va meglio delle 2 al giorno della settimana scorsa). 25 riuscite,
  2 fallite (16/12 07:58 e 17/12 19:40 UTC), entrambe nel solito errore transitorio di `actions/deploy-pages`
  ("No artifacts named github-pages"); le esecuzioni successive hanno pubblicato. Ultima esecuzione 21/12 08:44 UTC.
- "Dati periodici (ISTAT, Salute, OpenStreetMap, orario Trenitalia)": eseguito il 16/12 alle 02:28 UTC, riuscito.
- "Qualità dell'aria (EEA)": regolare, ultima il 21/12 alle 10:56 UTC.
- meta.json (generato il 21/12 alle 08:45 UTC): carburanti estratti il 20/12 (20.793 impianti), quindi freschi (1 giorno).
  Rinnovabili presenti (21/10, 7.896 comuni), popolazione presente (1/1/2026, 58.942.828 residenti). Farmacie
  aggiornate il 15/12, orario treni valido dal 13/12/2026 al 12/6/2027.
- Sito pubblicato: github.io non raggiungibile dalla rete del controllo; l'ultimo deployment github-pages (21/12 08:44 UTC)
  è stato creato dall'esecuzione riuscita.
- PNRR: `pnrr.estrazione` = 2026-06-13. Il catalogo di ItaliaDomani non era leggibile (accesso rifiutato). Sono passati
  più di 6 mesi: controllare a mano la data di osservazione di "Progetti del PNRR" e, se è cambiata, rilanciare
  `scripts/pnrr.py`.

**Visite della settimana:** dati non disponibili. Il workflow "Visite settimanali (GoatCounter)" ora parte, ma è fallito
sia il 14/12 (22:49 UTC) sia il 21/12 (13:06 UTC) con lo stesso errore: "GoatCounter ha risposto 404 a
https://stivaleit.goatcounter.com/api/v0/stats/total: {"error":"not found"}". Il 9/12 lo stesso indirizzo funzionava.
Un 404 "not found" (e non un 401) indica che GoatCounter non trova più il sito "stivaleit": va verificato accedendo a
goatcounter.com che il sito esista ancora con quel codice (non cancellato o rinominato) e che il token
GOATCOUNTER_TOKEN appartenga a quell'account; se serve, creare un nuovo token con il permesso di lettura delle
statistiche e aggiornare il segreto, poi avviare il workflow a mano. docs/visite.csv contiene ancora solo la
settimana 2–8/12 (0 visite).

**Avanzamento sui prossimi livelli:** nessun commit sul sito o sui livelli dal 14/12, solo aggiornamenti automatici
dei dati. Restano aperti: acque di balneazione, allerte GDACS, autovelox, flusso ufficiale dei treni (NAP non verificato).

**Prossimo livello suggerito:** resta l'acqua di balneazione (vista Agua di SpainOS), dal Portale Acque del Ministero
della Salute (punti di prelievo con coordinate, classificazione e divieti per comune). In alternativa, se si vuole un
livello di rischio "in diretta", le allerte meteo-idrogeologiche della Protezione Civile (bollettino di criticità
giornaliero per zona di allerta, pubblicato come open data sul GitHub del Dipartimento), che si aggiungerebbero a
terremoti, incendi e rischio frane.

## Controllo del 14/12/2026

**Novità di SpainOS:** non verificabili per la seconda settimana di fila. La lettura di spainos.com è stata
rifiutata (autorizzazione per il dominio non concessa) e la ricerca web non ha dato risultati utili.
La fotografia di riferimento del 5/12 resta invariata.

**Stato di Stivale:**
- "Aggiorna i dati e pubblica il sito" (oraria): tutte le esecuzioni dal 9/12 sono riuscite, ma GitHub ne
  avvia solo circa **due al giorno** invece di 24 (9/12 16:23, 10/12 06:46 e 23:58, 11/12 14:52, 12/12 07:37 e 23:57,
  13/12 13:10, 14/12 04:57 UTC; nessuna nelle 13 ore successive). La pianificazione `7 * * * *` viene saltata da
  GitHub, quindi terremoti, incendi e carburanti arrivano in ritardo. L'unico fallimento (push del 9/12 10:34) è
  il solito errore transitorio di `actions/deploy-pages` ("No artifacts named github-pages").
- "Dati periodici (ISTAT, Salute, OpenStreetMap, orario Trenitalia)": ultima esecuzione programmata l'8/12
  (riuscita); la prossima è martedì 15/12.
- "Qualità dell'aria (EEA)": regolare, ultima il 14/12 alle 01:10 UTC (anche questa meno frequente del previsto).
- meta.json (generato il 13/12 alle 13:11 UTC): carburanti estratti il 12/12 (20.789 impianti), quindi freschi
  (2 giorni). L'esecuzione del 14/12 alle 04:57 ha trovato "estrazione 2026-12-12 già presente". Rinnovabili
  presenti (21/10, 7.896 comuni), popolazione presente (1/1/2026, 58.942.828 residenti).
- Sito pubblicato: github.io non è raggiungibile dalla rete del controllo; l'ultimo deployment github-pages
  (14/12 04:57 UTC) è riuscito.
- PNRR: `pnrr.estrazione` = 2026-06-13. Il catalogo di ItaliaDomani non era leggibile (accesso rifiutato).
  Sono passati 6 mesi: controllare a mano la data di osservazione di "Progetti del PNRR" e, se è cambiata,
  rilanciare `scripts/pnrr.py`.

**Visite della settimana:** dati non disponibili. Il workflow "Visite settimanali (GoatCounter)" non è partito
lunedì 14/12 alle 05:17 UTC (nessuna esecuzione programmata, come per le esecuzioni orarie saltate).
L'unico dato in docs/visite.csv riguarda il 2–8/12: 0 visite, 0 clic su "Scrivimi", 0 visite a Lavora con me.
Era prima dell'attivazione del contatore (9/12), quindi è normale. Il segreto GOATCOUNTER_TOKEN c'è e funziona
(esecuzione del 9/12 riuscita). Per avere la settimana 7–13/12 basta avviare il workflow a mano (Actions → Run workflow).

**Avanzamento sui prossimi livelli:** nessun nuovo livello di dati dal 7/12. Sono arrivati lavori sulla mappa:
mappa di base OpenFreeMap con i paesi vicini, apertura con volo inclinato come SpainOS, etichette dei comuni,
pagina "Classifica dei comuni", pagina "Lavora con me", anteprime social e statistiche GoatCounter. Restano aperti:
acque di balneazione (esaminata da "Esplora fonti" il 7/12), allerte GDACS, autovelox, flusso ufficiale dei treni
(NAP non verificato).

**Prossimo livello suggerito:** acque di balneazione, l'equivalente delle "zonas de baño" di SpainOS nella vista
Agua. Fonte: Portale Acque del Ministero della Salute (dataset aperto delle acque di balneazione: punti di
prelievo con coordinate, classificazione e divieti per comune), che si aggiorna una volta l'anno come
gli altri dati del Ministero della Salute già usati per farmacie e sanità.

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
