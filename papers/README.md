# Fuentes del histórico del EURO STOXX 50

Las usa `scripts/build_extra_universes.py` (tablas `STOXX_MEMBERS` y `STOXX_CHANGES`).

## Documentos de esta carpeta

| Fichero | Qué aporta |
|---|---|
| `SSE_2010_Index_Effect_OMXS30_vs_EUROSTOXX50.pdf` | Altas y bajas de 1998 a 2009 (tablas XII y XIII). Fuente principal de 2000-2009 |
| `IESE_2005_DI-0583-E_Eurostoxx50_1997-2004.pdf` | Altas y bajas de 1997 a 2004 (tabla 8) y las 50 empresas en diciembre de 2004 (tabla 4). Contraste |
| `LUT_2021_Vainikka_Index_Effects_DAX_EUROSTOXX50_FTSE100.pdf` | Efecto en precio y volumen de los cambios de índice. No detalla qué empresas entran y salen |

- SSE: https://arc.hhs.se/download.aspx?MediumId=1044
- IESE: https://www.iese.edu/media/research/pdfs/DI-0583-E.pdf
- LUT: https://lutpub.lut.fi/handle/10024/162543

## Cambios de 2010 a 2026

| Fecha efectiva | Salen | Entran | Fuente |
|---|---|---|---|
| 2010-02-08 | Volkswagen ord. | Unibail-Rodamco | https://www.etfworld.co.uk/component-changes-made-to-dow-jones-euro-stoxx-50-index/ |
| 2010-09-20 | Aegon | BMW | https://www.proactiveinvestors.co.uk/companies/news/251970/european-equity-opening-headlines-including-china-august-passenger-car-sales-rose-593-to-977300-units-3318.html |
| 2011-09-19 | Alstom, Crédit Agricole | Volkswagen pref., Inditex | https://www.esma.europa.eu/sites/default/files/20110921___Letter_to_ESMA_re_discussion_paper_on_ETF_guidelines_1.pdf |
| 2012-06-18 | Deutsche Börse, Telecom Italia | ASML, Essilor | https://m.mondovisione.com/media-and-resources/news/component-change-made-in-euro-stoxx-50-stoxx-europe-50-and-stoxx-north-america |
| 2013-03-18 | Nokia | EADS (Airbus) | https://www.finanzen.net/nachricht/aktien/INDEXAeNDERUNG-EADS-ersetzen-Nokia-im-Euro-Stoxx-50-2297753 |
| 2013-09-23 | ArcelorMittal | Deutsche Post (DHL) | https://www.boersengefluester.de/ihre-kurznachrichten-september/ |
| 2014-09-22 | CRH | Nokia | https://heise.de/newsticker/meldung/Nokia-kehrt-zurueck-in-den-EuroStoxx-2305047.html |
| 2015-09-21 | Repsol, RWE | Fresenius, Safran | https://www.finanzen.net/nachricht/aktien/INDEXAeNDERUNG-Fresenius-loesen-RWE-im-Euro-Stoxx-50-ab-4497643 |
| 2016-09-19 | Generali, UniCredit, Carrefour | Adidas, Ahold Delhaize, CRH | https://hedgeweek.com/news/stoxx-changes-composition-blue-chip-indices |
| 2018-09-24 | Saint-Gobain, E.ON, Deutsche Bank | Amadeus, Kering, Linde | https://www.stoxx.com/press-releases-details?articleId=1132632623 |
| 2019-09-23 | Unibail-Rodamco-Westfield | Deutsche Börse | https://www.boersen-zeitung.de/kapitalmaerkte/deutsche-borse-zieht-in-euro-stoxx-50-ein |
| 2020-09-21 | Telefónica, BBVA, Orange, Société Générale, Fresenius | Adyen, Prosus, Vonovia, Kone, Pernod Ricard | https://www.eleconomista.es/mercados-cotizaciones/noticias/10773694/09/20/Llega-la-fecha-historica-Telefonica-y-BBVA-se-despediran-del-EuroStoxx-50-este-viernes.html |
| 2020-11-30 | Unilever NV | Flutter | https://uk.finance.yahoo.com/news/unilever-removed-from-stoxx-50-due-to-uk-headquarters-move-155810469.html |
| 2021-03-22 | Nokia | Infineon | https://stoxx.com/fast-entry-in-the-euro-stoxx-50-index/ |
| 2021-09-20 | Amadeus, Engie | BBVA, Stellantis | https://thecorner.eu/news-europe/european-economy/bbva-returns-to-the-euro-stoxx-50-one-year-later/97936/ |
| 2021-09-21 (día aproximado) | Vivendi | Universal Music Group, por la escisión | https://twitter.com/DEGIRO/status/1449010931564961795 |
| 2021-12-20 | Universal Music Group | Hermès | https://www.bloomberg.com/news/articles/2021-12-01/french-luxury-giant-hermes-set-to-join-the-euro-stoxx-50-index |
| 2022-09-19 | Kone, Philips | Nordea, Nokia | https://stoxx.com/changes-in-composition-of-stoxx-blue-chip-indices-sept-1-2022/ |
| 2023-02-27 | Linde | UniCredit | https://stoxx.com/replacements-for-linde-in-dax-and-stoxx-indices-announced/ |
| 2023-09-18 | Vonovia, CRH | Ferrari, Saint-Gobain | https://stoxx.com/ferrari-and-saint-gobain-to-be-included-in-the-euro-stoxx-50-index/ |
| 2023-12-18 | Flutter | Wolters Kluwer | https://www.finanzen.net/nachricht/aktien/index-monitor-euro-stoxx-50-wolters-kluwer-ersetzt-flutter-13122865 |
| 2025-06-23 | Kering | Rheinmetall | https://stoxx.com/rheinmetall-joins-euro-stoxx-50-amid-surge-in-europes-defense-stocks/ |
| 2025-09-22 | Nokia, Pernod Ricard, Stellantis | argenx, Deutsche Bank, Siemens Energy | https://www.stoxx.com/document/News/2025/September/STOXX_Components_Changes_STOXX_Blue_Chip_Indices_20250901.pdf |
| 2026-09-21 | Volkswagen pref., Wolters Kluwer | Nokia, Engie | https://www.stoxx.com/document/News/2026/September/STOXX_Components_Changes_STOXX_Blue_Chip_Indices_20260901.pdf |

## Comprobaciones

El script exige 50 miembros tras cada cambio. La composición resultante coincide con la
lista de IESE (diciembre de 2004), la de Wikipedia (22-09-2025) y la actual (diciembre de 2026).

## Empresas sin precios

Han pasado 100 empresas por el índice desde 2000. Estas 12 dejaron de cotizar, casi todas por
fusión o absorción, y no están en Yahoo: ABN Amro, Alcatel, Aventis, Canal+ (la antigua), Dresdner Bank, Electrabel,
HypoVereinsbank, Lafarge, Mannesmann, Sanpaolo IMI, Suez (la anterior a 2008) y TIM.

Series obtenidas por otra vía: CRH, Linde (desde el 31-10-2018) y Shell (por Royal Dutch) cotizan en
dólares, igual que Flutter; se convierten a euros con el cambio del BCE. Metro se sigue con su sucesora
legal, Ceconomy (`CEC.DE`).
