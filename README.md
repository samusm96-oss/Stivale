# Stivale — l'Italia in dati aperti

Mappa interattiva dell'Italia ispirata a SpainOS: un'unica mappa con livelli di dati pubblici, ognuno con fonte, data e licenza.

## Livelli della v0.1

| Livello | Fonte | Data | Licenza |
|---|---|---|---|
| Reddito medio IRPEF per comune (7.890) | MEF, Dipartimento delle Finanze, via [PalermoHub/potere_d-acquisto_reale](https://github.com/PalermoHub/potere_d-acquisto_reale) | anno d'imposta 2024 | CC BY 4.0 |
| Distributori e prezzi self (~20.800 impianti) | MIMIT Osservaprezzi | ogni giorno | IODL 2.0 |
| Terremoti M ≥ 2, ultimi 30 giorni | INGV, servizio FDSN | ogni ora | CC BY 4.0 |
| Centrali elettriche (1.128) | [PyPSA/powerplantmatching](https://github.com/PyPSA/powerplantmatching) | dicembre 2026 | CC BY 4.0 |
| Punti di ricarica (20.186 stazioni) | PUN via [ondata/rete_ricarica_veicoli_elettrici](https://github.com/ondata/rete_ricarica_veicoli_elettrici) | **settembre 2024** | termini PUN |
| Confini comuni, province, regioni | ISTAT 1/1/2026 via [openpolis/geojson-italy](https://github.com/openpolis/geojson-italy) | 2026 | CC BY 4.0 |

## Struttura

```
site/                 sito statico (apri index.html con un server locale)
  index.html          app: MapLibre GL + TopoJSON, nessun backend
  data/               dati già elaborati (CSV + TopoJSON)
scripts/build_data.py   pipeline completa (confini, reddito, centrali, colonnine), da lanciare a mano
scripts/update_live.py  aggiorna carburanti (MIMIT) e terremoti (INGV) dalle fonti ufficiali
.github/workflows/aggiorna.yml  ogni ora: update_live.py + pubblicazione su GitHub Pages
```

## Aggiornamento automatico

La GitHub Action `aggiorna.yml` gira ogni ora (minuto 7):
1. scarica i terremoti M ≥ 2 degli ultimi 30 giorni dall'INGV;
2. scarica anagrafica e prezzi del MIMIT (nuovi una volta al giorno, la mattina);
3. se è arrivata una nuova estrazione carburanti fa un commit dei dati;
4. pubblica `site/` su GitHub Pages.

Se una fonte non risponde, il file precedente resta e il sito si pubblica comunque.
`site/data/meta.json` tiene le date delle estrazioni, che la pagina mostra in legenda e nelle fonti.

Prima attivazione: Settings → Pages → Source: **GitHub Actions**.

Avvio locale: `cd site && python3 -m http.server 8000` e apri http://localhost:8000.

## Limiti noti

- **Colonnine**: l'unica estrazione completa scaricabile della PUN è del settembre 2024 (48.916 punti). La PUN oggi ne conta 82.957. Serve uno scraper aggiornato.
- **Centrali**: powerplantmatching copre gli impianti grandi e medi; il fotovoltaico diffuso (GSE Atlaimpianti) manca.
- **Reddito**: media per contribuente, non coincide con la media ufficiale MEF (25.820 €), calcolata su un'altra base.

## Prossimi passi

1. Scraper aggiornato della PUN per le colonnine.
2. Nuovi livelli: popolazione ISTAT, opere pubbliche (Cantieri Verona → nazionale), treni, qualità dell'aria.
