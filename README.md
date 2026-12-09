# Stivale — l'Italia in dati aperti

Mappa interattiva dell'Italia ispirata a SpainOS: un'unica mappa con livelli di dati pubblici, ognuno con fonte, data e licenza.

## Livelli della v0.1

| Livello | Fonte | Data | Licenza |
|---|---|---|---|
| Reddito medio IRPEF per comune (7.890) | MEF, Dipartimento delle Finanze, via [PalermoHub/potere_d-acquisto_reale](https://github.com/PalermoHub/potere_d-acquisto_reale) | anno d'imposta 2024 | CC BY 4.0 |
| Distributori e prezzi self (~20.800 impianti) | MIMIT Osservaprezzi | ogni giorno | IODL 2.0 |
| Terremoti M ≥ 2, ultimi 30 giorni | INGV, servizio FDSN | ogni ora | CC BY 4.0 |
| Popolazione per comune (7.896): residenti, età media, indice di vecchiaia, under 15, over 65, variazione dal 2019 | ISTAT, demo.istat.it (POSAS) | 1/1/2026, Action mensile `dati-annuali.yml` | ISTAT |
| PNRR per comune (7.895): fondi assegnati, progetti, missioni, progetti principali | [ItaliaDomani](https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data.html), ReGiS | 13/06/2026, **aggiornamento manuale** | CC BY 4.0 |
| Rinnovabili per comune (7.896): impianti e potenza per fonte | [GSE Atlaimpianti](https://atla.gse.it/atlaimpianti/project/Atlaimpianti_Internet.html), servizio cartografico pubblico | quando il GSE aggiorna (ora: 21/10/2026) | GSE |
| Centrali elettriche (1.128) | [PyPSA/powerplantmatching](https://github.com/PyPSA/powerplantmatching) | dicembre 2026 | CC BY 4.0 |
| Punti di ricarica (20.186 stazioni) | PUN via [ondata/rete_ricarica_veicoli_elettrici](https://github.com/ondata/rete_ricarica_veicoli_elettrici) | **settembre 2024** | termini PUN |
| Treni Trenitalia: stazioni e rete per treni al giorno | Orario NeTEx Trenitalia (NAP MIT) via [trenitalia-gtfs](https://github.com/deryclem/trenitalia-gtfs) | ogni settimana | CC BY 4.0 |
| Qualità dell'aria: PM10, PM2.5, NO2, O3 per stazione | EEA, dati up-to-date (servizio di download) | ogni 3 ore | EEA |
| Incendi e anomalie termiche, ultimi 7 giorni | NASA FIRMS, VIIRS | ogni ora | uso libero con citazione |
| Stazioni, aeroporti, porti, ospedali | OpenStreetMap (Overpass) | ogni mese | ODbL |
| Lavoro per provincia: disoccupazione 15-74 e 15-24, occupazione 15-64, variazione dal 2019 | ISTAT, Rilevazione forze di lavoro, [API SDMX](https://esploradati.istat.it/) (`scripts/lavoro.py`) | media 2025, controllo settimanale | CC BY 4.0 |
| Frane e alluvioni per comune: residenti e superficie in aree P3+P4 (frane) e P2 (alluvioni) | ISPRA, [IdroGEO](https://idrogeo.isprambiente.it/) (`scripts/idrogeo.py`, Action `rischio.yml`) | due volte l'anno | CC BY 4.0 |
| Aree protette EUAP (876) e siti Natura 2000 (2.639) | Ministero dell'Ambiente via servizio cartografico GSE (`scripts/aree_protette.py`) | dati del 17/04/2025, controllo settimanale | citazione della fonte |
| Sanità territoriale: assistiti per medico di base e pediatra, guardia medica (per ASL), posti letto (per provincia) | Ministero della Salute, open data (`scripts/sanita.py`) | medici 2022, letti 2023, controllo settimanale | IODL 2.0 |
| Treni in tempo reale (posizioni stimate e ritardi) | Feed GTFS-RT di [BusOne](https://proxy.busone.app/trenitalia/) da ViaggiaTreno, letto dal browser (non ufficiale) | ogni 30 secondi | licenza BusOne gratuita non commerciale, attribuzione |
| Elezioni politiche 2022, Camera: affluenza, voti di lista per comune, eletti nei collegi uninominali | Ministero dell'Interno, [Eligendo open data](https://elezionistorico.interno.gov.it/eligendo/opendata.php) (`scripts/elezioni.py`) | dati definitivi | IODL 2.0 |
| Europee 2024 per comune; Senato: senatori in carica e gruppi attuali | Eligendo open data (`scripts/elezioni.py`); [dati.senato.it](https://dati.senato.it/) SPARQL (`scripts/senato.py`) | europee definitive; Senato ogni settimana | IODL 2.0; CC BY 3.0 |
| Scuole per comune: sedi per grado, alunni per classe, alunni stranieri | Ministero dell'Istruzione e del Merito, [open data](https://dati.istruzione.it/opendata/) (`scripts/scuole.py`) | ogni settimana | IODL 2.0 |
| Camera: deputati in carica e luogo di elezione | dump RDF di [dati.camera.it](https://dati.camera.it/) (`scripts/camera.py`); i gruppi attuali li chiede il browser all'endpoint SPARQL | ogni settimana | CC BY-SA 4.0 |
| Foto e descrizione dei comuni (scheda `comune.html`) | Wikidata (codice ISTAT, P635), Wikimedia Commons, Wikipedia, letti dal browser | in diretta | CC0 / licenze delle singole foto / CC BY-SA 4.0 |
| Foto aeree per il confronto "Dall'alto" | Geoportale nazionale MASE, WMS ortofoto 1988, 1994, 2000, 2006, 2012; Esri World Imagery per oggi; lette dal browser | – | uso con citazione della fonte; Esri: attribuzione |
| Clima nella scheda del comune | Rianalisi ERA5 (Copernicus/ECMWF) tramite l'API archivio di Open-Meteo, letta dal browser: normali 1991-2020, strisce del riscaldamento dal 1960 | – | CC BY 4.0 |
| Mappa di base (paesi vicini, mari, città, strade) | Stile "dark" di [OpenFreeMap](https://openfreemap.org/), dati OpenStreetMap / OpenMapTiles, nomi in italiano dove presenti; se non risponde si usa lo sfondo semplice | in diretta | ODbL (dati OSM), OpenMapTiles BSD/CC-BY |
| Farmacie attive | [Ministero della Salute, open data](https://www.dati.salute.gov.it/dati/dettaglioDataset.jsp?menu=dati&idPag=5) (`scripts/farmacie.py`) | ogni settimana | IODL 2.0 |
| Confini comuni, province, regioni | ISTAT 1/1/2026 via [openpolis/geojson-italy](https://github.com/openpolis/geojson-italy) | 2026 | CC BY 4.0 |

## Struttura

```
site/                 sito statico (apri index.html con un server locale)
  index.html          app: MapLibre GL + TopoJSON, nessun backend
  comune.html         scheda di un comune (?c=codice ISTAT): dati, foto, foto aeree, clima
  confronta.html      due comuni fianco a fianco (?a=…&b=…)
  classifica.html     tutti i comuni ordinati per un indicatore (?i=…&r=…&p=…&min=…)
  lavora.html         pagina "Lavora con me" (contatto per lavori su commissione)
  og.png              immagine di anteprima per i social (scripts: generata una tantum)
  data/               dati già elaborati (CSV + TopoJSON)
scripts/build_data.py   pipeline completa (confini, reddito, centrali, colonnine), da lanciare a mano
scripts/update_live.py  aggiorna carburanti (MIMIT) e terremoti (INGV) dalle fonti ufficiali
.github/workflows/aggiorna.yml  ogni ora: update_live.py + pubblicazione su GitHub Pages
.github/workflows/visite.yml    ogni lunedì: visite della settimana da GoatCounter in docs/visite.csv (serve il segreto GOATCOUNTER_TOKEN)
```

## Aggiornamento automatico

La GitHub Action `aggiorna.yml` gira ogni ora (minuto 7):
1. scarica i terremoti M ≥ 2 degli ultimi 30 giorni dall'INGV;
2. scarica anagrafica e prezzi del MIMIT (nuovi una volta al giorno, la mattina);
3. controlla se il GSE ha aggiornato l'Atlaimpianti e, solo in quel caso, riscarica le rinnovabili per comune;
4. se sono arrivati carburanti o rinnovabili nuovi fa un commit dei dati;
5. pubblica `site/` su GitHub Pages.

Se una fonte non risponde, il file precedente resta e il sito si pubblica comunque.
`site/data/meta.json` tiene le date delle estrazioni, che la pagina mostra in legenda e nelle fonti.

Prima attivazione: Settings → Pages → Source: **GitHub Actions**.

Avvio locale: `cd site && python3 -m http.server 8000` e apri http://localhost:8000.

## Limiti noti

- **Colonnine**: l'unica estrazione completa scaricabile della PUN è del settembre 2024 (48.916 punti). La PUN oggi ne conta 82.957, ma il servizio ArcGIS che le esponeva (`IdR_latest_ready`) ora richiede un token: serve chiedere al GSE l'accesso ai dati aperti.
- **Centrali**: powerplantmatching copre gli impianti grandi e medi, uno per uno; il fotovoltaico diffuso è nel livello Rinnovabili per comune (GSE).
- **Reddito**: media per contribuente, non coincide con la media ufficiale MEF (25.820 €), calcolata su un'altra base.

## Prossimi passi

1. Colonnine aggiornate: richiesta di accesso ai dati PUN al GSE.
2. Nuovi livelli: lavoro, treni, qualità dell'aria, sanità, Parlamento.

## Aggiornare il PNRR (a mano)

ItaliaDomani rifiuta i download dai server di GitHub, quindi questo livello non è automatico.
Quando esce una nuova versione nel catalogo (circa ogni 3-4 mesi):

1. scarica dal browser `PNRR_Progetti.csv` e `PNRR_Localizzazione.csv`
   (https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/…);
2. `python3 scripts/pnrr.py ~/Downloads/PNRR_Progetti.csv ~/Downloads/PNRR_Localizzazione.csv`;
3. commit di `site/data/pnrr.csv`, `site/data/pnrr/` e `site/data/meta.json`.

Note sul metodo: un progetto su più comuni è diviso secondo la percentuale di localizzazione;
i progetti localizzati solo a livello nazionale o regionale (circa metà dei fondi) non sono sulla mappa;
gli importi sono finanziamenti assegnati, non spesa effettuata.

## Treni in tempo reale: perché non ci sono (ancora)

- Trenitalia pubblica in modo ufficiale solo l'orario (NeTEx sul National Access Point del MIT), non i ritardi.
- ViaggiaTreno ha un'interfaccia JSON pubblica ma non documentata e risponde 403 alle richieste dai server
  di GitHub: non la aggiriamo.
- Esistono feed GTFS-Realtime di terze parti ricostruiti da ViaggiaTreno: non sono fonti ufficiali.
- La strada pulita è una richiesta formale (accesso civico / FOIA) a Trenitalia o RFI per un feed GTFS-RT aperto.
