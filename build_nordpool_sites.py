# -*- coding: utf-8 -*-
"""
Generoi Spotpuls (https://spotpuls.app) kansainväliset kieliversiot (28 kieltä / 40 Euroopan sähköpörssialuetta)
sekä kattavan kehittäjädokumentaatiosivun (/api-docs/index.html) avoimelle REST API -rajapinnalle.
"""

import html
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from global_markets_config import (
    SITE_URL,
    BIDDING_ZONES,
    MARKET_LOCALES,
    render_hreflang_tags,
    render_language_options_html,
    render_zone_options_html,
    render_open_api_section_html,
    build_market_schema_graph,
    render_seo_ai_head_tags,
)

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))


def render_header_adomatic_banner() -> str:
    return """            <aside class="header-ad-slot" aria-label="Ad: Ad-o-matic">
                <div class="header-ad-card" data-aom-slot="inhouse">
                    <a class="header-ad-body sp-inhouse-fb-link" href="https://ad-o-matic.com/#genesis-members" target="_blank" rel="noopener sponsored" title="Ad-o-matic: Genesis Crowns Going Fast" style="padding:0; display:block; line-height:0;">
                        <img class="sp-inhouse-fb-img" src="https://ad-o-matic.com/banners/adomatic-genesis-en.webp?v=5" alt="Ad-o-matic: Genesis Crowns Going Fast" width="960" height="180" decoding="async" style="width:100%; height:auto; display:block; border:none;">
                    </a>
                    <div class="aom-own-banner-divider"></div>
                    <div class="aom-own-banner-footer">
                        <a class="aom-own-banner-brand-link" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">
                            <span class="aom-own-banner-prefix">Powered by </span><span class="aom-own-banner-brand">ad-o-matic</span>
                        </a>
                        <a class="header-ad-genesis-link" href="https://ad-o-matic.com/#genesis-members" target="_blank" rel="noopener sponsored">
                            <span>Genesis Member</span><svg viewBox="0 0 16 14" width="10" height="8.5" style="vertical-align:middle;display:inline-block;flex-shrink:0;" xmlns="http://www.w3.org/2000/svg"><path d="M1.5 3.4 L2.9 9.5 L13.1 9.5 L14.5 3.4 L10.7 7.0 L8 1.6 L5.3 7.0 Z" fill="#F59E0B" stroke="#92400E" stroke-width="0.6" stroke-linejoin="miter"/><rect x="2.9" y="11.0" width="10.2" height="1.9" rx="0.5" fill="#F59E0B" stroke="#92400E" stroke-width="0.6"/></svg>
                        </a>
                    </div>
                </div>
                <script async src="https://ad-o-matic.com/ad-widget.js?v=7" data-api-key="aom_inhouse_spotpuls" data-app-id="app.spotpuls.web" data-inhouse="1" data-banner-size="468x60" data-rotate-seconds="25" data-theme="dark"></script>
                <script>(function(){if(window.__spInhouseFb)return;window.__spInhouseFb=1;var items=[{href:'https://ad-o-matic.com/#genesis-members',img:'https://ad-o-matic.com/banners/adomatic-genesis-en.webp?v=5',alt:'Ad-o-matic: Genesis Crowns Going Fast'},{href:'https://ad-o-matic.com/',img:'https://ad-o-matic.com/banners/adomatic-core-en.webp?v=3',alt:'Ad-o-matic: Free cross-promotion for mobile apps'}];var i=0;setInterval(function(){if(document.visibilityState==='hidden')return;var s=document.querySelector('[data-aom-slot="inhouse"]');if(!s||s.getAttribute('data-aom-hydrated')==='1')return;i=(i+1)%items.length;var a=s.querySelector('.sp-inhouse-fb-link'),im=s.querySelector('.sp-inhouse-fb-img');if(!a||!im)return;a.href=items[i].href;im.src=items[i].img;im.alt=items[i].alt;},12000);})();</script>
            </aside>"""


def render_adomatic_own_banner() -> str:
    return """            <aside class="aom-own-banner-slot" aria-label="Ad: Ad-o-matic">
                <div class="aom-own-banner-inner">
                    <div class="aom-own-banner-meta">
                        <p class="aom-own-banner-copy"><strong>Built a mobile app?</strong> Get free ad space for your app inside other apps with no tracking.</p>
                    </div>
                    <div class="aom-own-banner-card">
                        <a class="header-ad-body" href="https://ad-o-matic.com/#genesis-members" target="_blank" rel="noopener sponsored" title="Ad-o-matic: Genesis Crowns Going Fast" style="padding:0; display:block; line-height:0;">
                            <img src="https://ad-o-matic.com/banners/adomatic-genesis-en.webp?v=5" alt="Ad-o-matic: Genesis Crowns Going Fast" width="960" height="180" loading="lazy" decoding="async" style="width:100%; height:auto; display:block; border:none;">
                        </a>
                        <div class="aom-own-banner-divider"></div>
                        <div class="aom-own-banner-footer">
                            <a class="aom-own-banner-brand-link" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">
                                <span class="aom-own-banner-prefix">Powered by</span>
                                <span class="aom-own-banner-brand">ad-o-matic</span>
                            </a>
                        </div>
                    </div>
                </div>
            </aside>"""


def build_localized_faqs(cid: str, loc: dict, z_code: str, exchange_name: str, pub_time: str, tz_name: str, zones_str: str, vat_pct: str):
    unit = loc["unit"]
    api_url = f"https://spotpuls.app/api/v1/prices?zone={z_code}&vat=1"
    u = {"cid": cid, "z": z_code, "ex": exchange_name, "pub": pub_time, "tz": tz_name, "zs": zones_str, "vat": vat_pct, "unit": unit, "api": api_url}
    CUSTOM = {
        "es": (
            f"PREGUNTAS FRECUENTES: PRECIO DE LA LUZ HOY ({z_code})",
            [
                ("¿Cuál es el precio de la luz hoy hora a hora y a qué hora se publica el de mañana?", f"El precio de la luz hoy hora a hora en España ({zones_str}) según {exchange_name} (tarifa luz hoy PVPC / OMIE) se muestra en {unit} con y sin IVA ({vat_pct} %). Los precios del día siguiente se publican cada día hacia las {pub_time} ({tz_name})."),
                ("¿Cuáles son las horas de luz más baratas hoy y la hora valle?", f"En el gráfico interactivo y en el optimizador superior puedes ver al instante la hora valle de la luz hoy y las horas más baratas en {unit} ({vat_pct} % IVA). Además, Spotpuls calcula el precio del kilovatio hora (kWh) hoy para los próximos 7 días con velocidad del viento, radiación solar y temperatura."),
                ("¿Hay API gratuita para consultar la tarifa de luz hoy por horas?", f"Sí. El endpoint abierto con CORS ({api_url}) no requiere clave y devuelve datos en JSON, Home Assistant, Shelly, evcc, CSV, iCal y Markdown."),
            ],
        ),
        "pt": (
            f"PERGUNTAS FREQUENTES: OMIE SPOT HOJE ({z_code})",
            [
                ("Como ver o preço da eletricidade hoje e os preços OMIE por kWh?", f"O preço spot horário OMIE hoje para Portugal ({zones_str}) é apresentado em {unit} com IVA ({vat_pct} %) ou sem IVA. Os preços do dia seguinte na bolsa OMIE são publicados diariamente por volta das {pub_time} ({tz_name})."),
                ("Como funciona a previsão de 7 dias do preço spot da energia?", f"O Spotpuls combina um modelo regional para {z_code} com vento a 100 m, radiação solar, temperatura e aprendizagem contínua para prever 168 horas de preço spot em {unit}."),
                ("Existe uma API gratuita para o preço spot de energia?", f"Sim. A API REST pública e gratuita ({api_url}) suporta JSON, Home Assistant, Shelly, evcc, CSV, iCal e Markdown sem necessidade de chave."),
            ],
        ),
        "gb": (
            f"FAQ: CURRENT UK ELECTRICITY PRICE PER KWH TODAY ({z_code})",
            [
                ("What is the current UK electricity price per kWh today and when are tomorrow's rates published?", f"Spotpuls tracks hourly UK spot electricity prices ({zones_str}) in {unit} (incl. {vat_pct}% VAT or VAT-free). Tomorrow's day-ahead auction rates on {exchange_name} are published daily around {pub_time} ({tz_name})."),
                ("How do electricity prices in the UK today compare with the 7-day forecast?", f"Spotpuls forecasts 168 hourly UK power prices using 100 m wind speeds, solar generation, temperature, and self-learning NLMS error correction, showing min-max probability intervals in {unit}."),
                ("Is there a free UK spot electricity price API for smart homes?", f"Yes. Query {api_url} with no API key required for JSON, Home Assistant, Shelly, evcc, Victron, CSV, iCal, and Markdown."),
            ],
        ),
        "dk": (
            f"OFTE STILLEDE SPØRGSMÅL: ELPRISER TIME FOR TIME ({z_code})",
            [
                ("Hvad er pris på el lige nu, og hvornår kommer morgendagens elpriser i Danmark?", f"Her ser du elpriser time for time i Danmark ({zones_str}) fra {exchange_name} i {unit} inkl. {vat_pct} % moms eller uden moms. Morgendagens elpriser offentliggøres dagligt omkring kl. {pub_time} ({tz_name})."),
                ("Hvordan beregnes 7 dages prognosen for elpriser i Danmark (DK1 / DK2)?", f"Spotpuls kombinerer vindstyrke i 100 m højde, solindstråling, temperatur og selvlærende NLMS-korrektion til en 168-timers prognose for både DK1 og DK2."),
                ("Kan jeg hente danske elpriser time for time via en gratis API?", f"Ja. Den åbne API på {api_url} kræver ingen API-nøgle og understøtter JSON, Home Assistant, Shelly, evcc, CSV, iCal og Markdown."),
            ],
        ),
        "se": (
            f"VANLIGA FRÅGOR: ELPRIS TIMME FÖR TIMME ({z_code})",
            [
                ("Vad är spotpris el nu och när släpps morgondagens elpris timme för timme?", f"Spotpuls visar timspotpris för Sverige ({zones_str}) från {exchange_name} i {unit} med {vat_pct} % moms eller exkl. moms. Morgondagens priser publiceras varje dag omkring kl. {pub_time} ({tz_name})."),
                ("Hur räknar Spotpuls ut 7 dygns elprognos för SE1–SE4?", f"Modellen väger in 100 m vindhastighet, solstrålning, temperatur och självlärande NLMS-kalibrering för att beräkna 168 timmars elprisprognos och intervall i {unit}."),
                ("Finns det ett gratis API för timspotpris till Home Assistant och Shelly?", f"Ja, {api_url} är helt öppet utan API-nyckel och levererar JSON, Home Assistant, Shelly, evcc, Victron, CSV och Markdown."),
            ],
        ),
        "no": (
            f"OFTE STILTE SPØRSMÅL: STRØMPRIS TIME FOR TIME ({z_code})",
            [
                ("Hva er strømpris time for time i dag og når kommer prisene for i morgen?", f"Spotpuls viser spotpris strøm i dag for Norge ({zones_str}) fra {exchange_name} i {unit} (inkl. eller eks. {vat_pct} % MVA). Morgendagens priser publiseres daglig rundt kl. {pub_time} ({tz_name})."),
                ("Hvordan fungerer 7-dagers strømprognose for NO1–NO5?", f"Modellen bruker 100 m vind, temperatur, solforhold og selvlærende feilkorreksjon for å beregne 168 timer med sannsynlige prisintervall i {unit}."),
                ("Kan jeg bruke et gratis API for strømpris time for time?", f"Ja, {api_url} krever ingen API-nøkkel og fungerer direkte med Home Assistant, Shelly, evcc, Tibber-alternativer, JSON og CSV."),
            ],
        ),
        "lv": (
            f"BIEŽĀK UZDOTIE JAUTĀJUMI: ELEKTRĪBAS BIRŽAS CENA PA STUNDĀM ({z_code})",
            [
                ("Cik maksā 1 kWh un kad tiek publicēta elektrības biržas cena pa stundām rītdienai?", f"Spotpuls rāda Nord Pool elektrības cenu biržā pa stundām Latvijā ({zones_str}) vienībās {unit} (ar {vat_pct} % PVN vai bez PVN). Rītdienas cenas tiek publicētas ap plkst. {pub_time} ({tz_name})."),
                ("Kā strādā elektrības kalkulators un 7 dienu biržas cenas prognoze?", f"Elektrības kalkulators un slodzes optimizētājs palīdz atrast lētākās secīgās stundas, bet 7 dienu modelis analizē vēja ātrumu 100 m augstumā, saules starojumu un temperatūru."),
                ("Vai ir bezmaksas API elektrības cenām biržā pa stundām?", f"Jā. Brīvais REST API ({api_url}) darbojas bez atslēgas un atbalsta JSON, Home Assistant, Shelly, CSV un Markdown."),
            ],
        ),
        "ee": (
            f"KORDUMA KIPPUVAD KÜSIMUSED: BÖRSIHINNAD TÄNA ({z_code})",
            [
                ("Millal avaldatakse homsed elektri börsihinnad täna ja kuidas leida soodus elekter täna?", f"Spotpuls kuvab {exchange_name} Eesti ({zones_str}) börsihinnad täna ühikus {unit} (koos {vat_pct} % käibemaksuga või ilma). Homsed hinnad avaldatakse iga päev umbes kell {pub_time} ({tz_name})."),
                ("Kuidas arvutatakse 7 päeva elektrihinna prognoos?", f"Mudel ühendab 100 m tuulekiiruse, päikesekiirguse, õhutemperatuuri ja iseõppiva NLMS-korrektsiooni 168 tunni prognoosiks."),
                ("Kas elektri börsihinna API on tasuta saadaval?", f"Jah, avatud API ({api_url}) ei vaja võtit ning toetab JSON-, Home Assistanti, Shelly, evcc, CSV ja Markdowni vorminguid."),
            ],
        ),
        "lt": (
            f"DAŽNIAUSI KLAUSIMAI: ELEKTROS KAINA BIRŽOJE ({z_code})",
            [
                ("Kokia elektros kaina dabar ir kada skelbiamas rytojaus elektros kainos biržoje grafikas?", f"Spotpuls rodo Lietuvos ({zones_str}) {exchange_name} kainas vienetais {unit} su {vat_pct} % PVM arba be PVM. Rytojaus kainos skelbiamos kasdien apie {pub_time} ({tz_name})."),
                ("Kaip sudaroma 7 dienų elektros kainos prognozė?", f"7 dienų (168 val.) prognozė skaičiuojama pagal 100 m vėjo greitį, saulės spinduliuotę, temperatūrą ir savimokį klaidų koregavimą."),
                ("Ar galima gauti elektros kainas per nemokamą API?", f"Taip, atviras API ({api_url}) nereikalauja rakto ir palaiko JSON, Home Assistant, Shelly, CSV bei Markdown."),
            ],
        ),
        "nl": (
            f"VEELGESTELDE VRAGEN: ACTUELE STROOMPRIJZEN & EPEX VOORSPELLING ({z_code})",
            [
                ("Wanneer worden nieuwe EPEX spot prijzen Nederland gepubliceerd?", f"De actuele stroomprijzen per uur voor Nederland ({zones_str}) op {exchange_name} worden dagelijks rond {pub_time} ({tz_name}) gepubliceerd in {unit} (incl. of excl. {vat_pct} % btw)."),
                ("Hoe werkt de EPEX voorspelling voor de komende 7 dagen?", f"Spotpuls berekent voor {z_code} een 7-daagse (168 uur) EPEX voorspelling op basis van wind op 100 m hoogte, zoninstraling, temperatuur en zelflerende NLMS-correctie."),
                ("Kan ik de EPEX prijzen NL gratis ophalen via een API?", f"Ja, de open CORS-API ({api_url}) werkt zonder API-sleutel en ondersteunt JSON, Home Assistant, Shelly, evcc, Victron, CSV en Markdown."),
            ],
        ),
        "be": (
            f"VEELGESTELDE VRAGEN: ACTUELE STROOMPRIJS BELGIË / BELPEX ({z_code})",
            [
                ("Wanneer komen de nieuwe Belpex / EPEX spot België prijzen online?", f"De actuele stroomprijs België ({zones_str}) op EPEX SPOT / Belpex wordt dagelijks rond {pub_time} ({tz_name}) bekendgemaakt in {unit} (incl. {vat_pct} % btw of excl. btw)."),
                ("Hoe werkt de 7-daagse voorspelling van Spot Belpex prijzen?", f"Het {z_code}-model gebruikt wind op 100 m, zonne-instraling, temperatuur en zelflerende NLMS-foutcorrectie voor 168 uur aan waarschijnlijke prijsintervallen."),
                ("Is er een gratis API voor Belgische dynamische stroomprijzen (o.a. Elexys-vergelijking)?", f"Ja, via {api_url} haal je zonder API-sleutel live EPEX/Belpex uurprijzen op voor Home Assistant, Shelly, evcc en spreadsheets."),
            ],
        ),
        "de": (
            f"HÄUFIGE FRAGEN: DAY-AHEAD STROMPREIS & EEX / EPEX ({z_code})",
            [
                ("Wann erscheint der Day-Ahead Strompreis für morgen an der Strombörse?", f"Der Day-Ahead Strompreis (EPEX / EEX Strompreis) für Deutschland ({zones_str}) wird täglich gegen {pub_time} Uhr ({tz_name}) in {unit} (inkl. {vat_pct} % MwSt. oder netto) veröffentlicht."),
                ("Wie funktioniert die 7-Tage-Prognose und der Tarifrechner Strom?", f"Spotpuls berechnet für {z_code} 168 Stundenprognosen aus 100-m-Windgeschwindigkeit, Solarstrahlung, Temperatur und selbstlernender NLMS-Korrektur – inklusive negativer Börsenpreise."),
                ("Gibt es eine kostenlose API für Day-Ahead-Börsenstrompreise?", f"Ja, {api_url} erfordert keinen API-Key und liefert JSON, Home Assistant, Shelly, evcc, Victron, CSV, iCal und Markdown."),
            ],
        ),
        "at": (
            f"HÄUFIGE FRAGEN: STROMPREIS ÖSTERREICH & EXAA / EPEX ({z_code})",
            [
                ("Wann werden die Day-Ahead Strompreise für Österreich (AT) veröffentlicht?", f"Die stündlichen Börsenstrompreise für Österreich ({zones_str}) auf {exchange_name} erscheinen täglich um ca. {pub_time} Uhr ({tz_name}) in {unit} (inkl. {vat_pct} % MwSt.)."),
                ("Wie entsteht die 7-Tage-Strompreisprognose für Österreich?", f"Spotpuls kombiniert Wind-, Solar- und Temperaturdaten mit einem selbstlernenden NLMS-Modell für 168 Stunden im Voraus."),
                ("Kann ich die österreichischen Spotpreise kostenlos per API abrufen?", f"Ja, über {api_url} stehen JSON, Home Assistant, Shelly, evcc, CSV und Markdown ohne API-Schlüssel bereit."),
            ],
        ),
        "ch": (
            f"HÄUFIGE FRAGEN: STROMPREIS BÖRSE SCHWEIZ ({z_code})",
            [
                ("Wann erscheinen die stündlichen Strompreise der Börse Schweiz (CH)?", f"Der Day-Ahead Strompreis für die Schweiz ({zones_str}) an der {exchange_name} wird täglich gegen {pub_time} Uhr ({tz_name}) in {unit} (inkl. {vat_pct} % MwSt. oder netto) veröffentlicht."),
                ("Wie berechnet Spotpuls den Strommarkt Schweiz 7 Tage im Voraus?", f"Das regionale CH-Modell kombiniert Wind, Sonnenstrahlung, Wasserkraft-Saisonalität und Temperatur zu einer 168-Stunden-Prognose samt Bandbreite."),
                ("Gibt es eine kostenlose API für den Schweizer Spotmarkt?", f"Ja, {api_url} liefert kostenlose JSON-, Home-Assistant-, Shelly-, evcc-, CSV- und Markdown-Feeds ohne Anmeldung."),
            ],
        ),
        "ro": (
            f"ÎNTREBĂRI FRECVENTE: PREȚ PZU OPCOM ENERGIE ELECTRICĂ ({z_code})",
            [
                ("La ce oră se publică prețul PZU OPCOM pentru ziua următoare?", f"Prețurile spot pe Piața pentru Ziua Următoare (preț PZU OPCOM, grafic PZU și prețuri PZU) pentru România ({zones_str}) se publică zilnic în jurul orei {pub_time} ({tz_name}) în {unit} (cu sau fără TVA {vat_pct} %)."),
                ("Cum funcționează prognoza pe 7 zile pentru preț energie electrică?", f"Spotpuls analizează viteza vântului la 100 m, radiația solară, temperatura și corecția adaptivă NLMS pentru 168 de ore de prognoză spot în România."),
                ("Există un API gratuit pentru prețurile PZU OPCOM?", f"Da, endpoint-ul deschis {api_url} funcționează fără cheie API în formate JSON, Home Assistant, Shelly, CSV și Markdown."),
            ],
        ),
        "bg": (
            f"ЧЕСТО ЗАДАВАНИ ВЪПРОСИ: IBEX ЦЕНИ И ЦЕНА НА ТОКА ДЕН НАПРЕД ({z_code})",
            [
                ("В колко часа се публикуват IBEX цени (ИБЕКС БГ) за ден напред?", f"Почасовите цени на тока ден напред на борсата {exchange_name} (ИБЕКС цени / IBEX цени) за България ({zones_str}) се публикуват ежедневно около {pub_time} ({tz_name}) в {unit} с {vat_pct} % ДДС или без ДДС."),
                ("Как се изчислява 7-дневната прогноза за цената на тока ден напред?", f"Моделът на Spotpuls за {z_code} комбинира скорост на вятъра на 100 м, слънчева радиация, температура и самообучаваща се NLMS корекция за 168 часа напред."),
                ("Мога ли да извличам IBEX цени автоматично чрез безплатно API?", f"Да, отвореният REST API на {api_url} не изисква ключ и поддържа JSON, Home Assistant, Shelly, CSV и Markdown."),
            ],
        ),
        "si": (
            f"POGOSTA VPRAŠANJA: CENA ELEKTRIKE DANES & OMREŽNINA ({z_code})",
            [
                ("Kdaj so objavljene borzne cene BSP SouthPool za jutri?", f"Dnevne cene elektrike na borzi {exchange_name} za Slovenijo ({zones_str}) so objavljene vsak dan okoli {pub_time} ({tz_name}) v {unit} (z vključenim {vat_pct} % DDV ali brez DDV)."),
                ("Kako Spotpuls pomaga pri načrtovanju porabe glede na ceno elektrike in omrežnino?", f"Optimizator obremenitve poišče najcenejše ure za polnjenje EV ali ogrevanje vode v naslednjih 24–36 urah, kar pomaga uskladiti porabo z nizko borzno ceno in časovnimi bloki za omrežnino."),
                ("Ali je na voljo brezplačen API za borzno ceno elektrike BSP SouthPool?", f"Da, na naslovu {api_url} brez API ključa dobite JSON, Home Assistant, Shelly, evcc, CSV in Markdown vire."),
            ],
        ),
        "hr": (
            f"ČESTA PITANJA: CROPEX CIJENA STRUJE I ELEKTRIČNE ENERGIJE ({z_code})",
            [
                ("Kada se objavljuje CROPEX cijena električne energije za sutra?", f"Satna CROPEX cijena struje ({zones_str}) za Hrvatsku na burzi {exchange_name} objavljuje se svakodnevno oko {pub_time} ({tz_name}) u {unit} (s {vat_pct} % PDV-a ili bez PDV-a)."),
                ("Kako Spotpuls izračunava 7-dnevnu prognozu CROPEX cijene struje?", f"Regionalni {z_code} model koristi podatke o vjetru na 100 m, sunčevom zračenju, temperaturi i samoučeću NLMS korekciju za 168 sati unaprijed."),
                ("Mogu li preuzeti CROPEX cijene struje putem besplatnog API-ja?", f"Da, {api_url} je besplatan CORS REST API bez potrebe za ključem (JSON, Home Assistant, Shelly, CSV, Markdown)."),
            ],
        ),
        "cz": (
            f"ČASTÉ DOTAZY: SPOTOVÁ CENA ELEKTŘINY & CENA OTE ({z_code})",
            [
                ("Kdy se zveřejňuje spotová cena elektřiny OTE na zítra?", f"Hodinová spotová cena elektřiny (cena OTE) pro Česko ({zones_str}) na burze {exchange_name} vychází každý den přibližně v {pub_time} ({tz_name}) v {unit} (vč. {vat_pct} % DPH nebo bez DPH)."),
                ("Jak vzniká 7denní predikce spotových cen elektřiny v ČR?", f"Spotpuls spojuje vítr ve výšce 100 m, sluneční osvit, teplotu a samoučící NLMS korekci do 168hodinového výhledu v {unit}."),
                ("Nabízí Spotpuls bezplatné API pro cenu OTE?", f"Ano, bezplatné API na adrese {api_url} funguje bez klíče a podporuje JSON, Home Assistant, Shelly, evcc, CSV a Markdown."),
            ],
        ),
        "sk": (
            f"ČASTÉ OTÁZKY: ČO JE SPOTOVÁ CENA ELEKTRINY & OKTE ({z_code})",
            [
                ("Čo je spotová cena elektriny a kedy sú známe zajtrajšie ceny OKTE?", f"Spotová cena elektriny je hodinová trhová cena elektriny na dennom trhu {exchange_name} ({zones_str}). Zajtrajšie spotové ceny elektriny sa zverejňujú denne okolo {pub_time} ({tz_name}) v {unit} (vrátane {vat_pct} % DPH alebo bez DPH)."),
                ("Ako sa počíta 7-dňová predikcia spotovej ceny elektriny pre Slovensko?", f"Model kombinuje rýchlosť vetra v 100 m, slnečné žiarenie, teplotu a samoučiacu NLMS korekciu pre 168 hodín dopredu."),
                ("Je k dispozícii bezplatné API pre spotové ceny elektriny OKTE?", f"Áno, endpoint {api_url} nevyžaduje API kľúč a podporuje JSON, Home Assistant, Shelly, CSV aj Markdown."),
            ],
        ),
        "pl": (
            f"NAJCZĘSTSZE PYTANIA: TGE100 & CENA PRĄDU DZIŚ ({z_code})",
            [
                ("Kiedy publikowane są ceny RDN / TGE dla Polski?", f"Godzinowa cena prądu na Towarowej Giełdzie Energii ({exchange_name}, TGE / RDN, indeksy typu TGE100 / TGeBase) dla Polski ({zones_str}) pojawia się codziennie około {pub_time} ({tz_name}) w {unit} (z {vat_pct} % VAT lub netto)."),
                ("Jak działa 7-dniowa prognoza cen prądu RDN?", f"Spotpuls analizuje wiatr na wysokości 100 m, nasłonecznienie, temperaturę oraz adaptacyjną korekcję NLMS dla 168 godzin naprzód."),
                ("Czy API z cenami prądu TGE jest darmowe?", f"Tak, otwarte API ({api_url}) nie wymaga klucza i obsługuje JSON, Home Assistant, Shelly, evcc, CSV i Markdown."),
            ],
        ),
        "hu": (
            f"GYAKORI KÉRDÉSEK: HUPX DAM ÁRAK & ÁRAMÁR MA ({z_code})",
            [
                ("Mikor jelennek meg a holnapi HUPX DAM árak?", f"A magyarországi ({zones_str}) órás {exchange_name} HUPX DAM árak minden nap körülbelül {pub_time} ({tz_name}) körül jelennek meg {unit} mértékegységben ({vat_pct} % ÁFA-val vagy nettó)."),
                ("Hogyan készül a 7 napos magyar áramár-előrejelzés?", f"A modell 100 m-es szélsebességet, napsugárzást, hőmérsékletet és öntanuló NLMS korrekciót használ a következő 168 óra megbecslésére."),
                ("Van ingyenes API a HUPX áramárakhoz?", f"Igen, a {api_url} kulcs nélkül elérhető JSON, Home Assistant, Shelly, CSV és Markdown formátumban."),
            ],
        ),
        "fr": (
            f"FOIRE AUX QUESTIONS : PRIX SPOT ÉLECTRICITÉ EPEX ({z_code})",
            [
                ("À quelle heure sont publiés les prix électricité spot en France ?", f"Les prix horaires EPEX SPOT pour la France ({zones_str}) sont publiés chaque jour vers {pub_time} ({tz_name}) en {unit} (TTC {vat_pct} % ou HT)."),
                ("Comment fonctionne la prévision à 7 jours du prix spot ?", f"Spotpuls associe vent à 100 m, rayonnement solaire, température et apprentissage NLMS sur 168 heures (y compris prix négatifs)."),
                ("Existe-t-il une API gratuite pour le prix électricité spot ?", f"Oui, {api_url} est accessible sans clé API en JSON, Home Assistant, Shelly, evcc, CSV et Markdown."),
            ],
        ),
        "it": (
            f"DOMANDE FREQUENTI: PUN OGGI & PREZZO ZONALE ORARIO GME ({z_code})",
            [
                ("Quando vengono pubblicati PUN oggi e prezzi zonali orari GME?", f"Il prezzo zonale orario GME (e PUN) per l'Italia ({zones_str}) sulla borsa {exchange_name} viene pubblicato ogni giorno intorno alle {pub_time} ({tz_name}) in {unit} (IVA {vat_pct} % inclusa o esclusa)."),
                ("Come viene calcolata la previsione oraria a 7 giorni per l'Italia?", f"Spotpuls elabora vento a 100 m, irradiazione solare, temperatura e correzione adattiva NLMS su 168 ore per ciascuna delle 6 zone GME."),
                ("Esiste un'API gratuita per prezzi orari GME / PUN?", f"Sì, {api_url} è aperta senza chiave API in JSON, Home Assistant, Shelly, CSV e Markdown."),
            ],
        ),
        "ie": (
            f"FAQ: IRELAND SEMOPX ELECTRICITY SPOT PRICE TODAY ({z_code})",
            [
                ("When are tomorrow's Ireland SEMOpx day-ahead prices published?", f"Hourly SEMOpx electricity spot prices for Ireland ({zones_str}) are published daily around {pub_time} ({tz_name}) in {unit} (incl. or excl. {vat_pct}% VAT)."),
                ("How does the 7-day forecast for IE-SEM work?", f"Spotpuls uses 100 m wind speed, temperature, and self-learning error correction tailored to Ireland's high wind penetration."),
                ("Can I fetch IE-SEM spot prices with a free API?", f"Yes. Query {api_url} with no API key for JSON, Home Assistant, Shelly, CSV, and Markdown."),
            ],
        ),
        "gr": (
            f"ΣΥΧΝΕΣ ΕΡΩΤΗΣΕΙΣ: ΤΙΜΗ KWH ΣΗΜΕΡΑ HENEX ({z_code})",
            [
                ("Πότε δημοσιεύεται η τιμή kWh σήμερα και αύριο στο HEnEx;", f"Οι ωριαίες τιμές ηλεκτρικής ενέργειας στο {exchange_name} ({zones_str}) δημοσιεύονται καθημερινά περίπου στις {pub_time} ({tz_name}) σε {unit} (με ΦΠΑ {vat_pct} % ή χωρίς ΦΠΑ)."),
                ("Πώς υπολογίζεται η 7ήμερη πρόβλεψη τιμής ρεύματος;", f"Το μοντέλο για το {z_code} συνδυάζει ταχύτητα ανέμου στα 100 μ., ηλιακή ακτινοβολία, θερμοκρασία και αυτοεκπαιδευόμενη διόρθωση NLMS για 168 ώρες."),
                ("Υπάρχει δωρεάν API για τις τιμές HEnEx;", f"Ναι, το {api_url} λειτουργεί χωρίς κλειδί API σε JSON, Home Assistant, Shelly, CSV και Markdown."),
            ],
        ),
    }
    if cid in CUSTOM:
        heading, items = CUSTOM[cid]
    else:
        heading = f"FAQ: {loc['countryName']} ({z_code})"
        items = [
            (
                f"When are tomorrow's {loc['countryName']} ({z_code}) electricity spot prices published?",
                f"Day-ahead hourly prices for {loc['countryName']} ({zones_str}) on {exchange_name} are published daily around {pub_time} ({tz_name}). Spotpuls updates automatically with both VAT-inclusive ({vat_pct} %) and VAT-free prices in {unit}.",
            ),
            (
                f"How does the Spotpuls 7-day electricity price forecast work for {z_code}?",
                f"Spotpuls combines a dedicated {z_code} Log-Merit + Hist-GBDT model with 100 m wind speed, solar radiation, temperature, and self-learning NLMS residual correction to forecast 168 hourly prices (including negative price regimes and min-max probability bands).",
            ),
            (
                f"Can I fetch {loc['countryName']} spot prices and 7-day forecasts via a free API?",
                f"Yes. The open CORS-enabled endpoint {api_url} requires no API key and outputs JSON, Home Assistant, Shelly, EVCC, Victron, CSV, iCal, Prometheus, Markdown, and live SVG badges.",
            ),
        ]

    APP_FAQ_BY_LOCALE = {
        "bg": ("Има ли безплатно мобилно приложение и уиджет за IBEX цени?", f"Да. Spotpuls работи като безплатно мобилно приложение (PWA) за Android и iPhone и предлага уиджет за начален екран с текущата и следващата часова цена на тока ({z_code})."),
        "it": ("Esiste un'app gratuita con widget per il PUN oggi e i prezzi GME?", f"Sì. Puoi installare Spotpuls gratis come app su Android e iPhone dal pulsante App & Widget in alto e aggiungere un widget con prezzo attuale e dell'ora successiva ({z_code})."),
        "pt": ("Existe uma app gratuita com widget para o preço OMIE Spot hoje?", f"Sim. O Spotpuls instala-se gratuitamente como app no Android e iPhone e inclui um widget para o ecrã inicial com o preço atual e da hora seguinte ({z_code})."),
        "be": ("Is er een gratis app met widget voor de actuele stroomprijs per uur in België?", f"Ja. Via de knop App & Widget installeer je Spotpuls gratis op Android en iPhone met een startscherm-widget die het huidige en volgende uur op Belpex ({z_code}) toont."),
        "nl": ("Is er een gratis app en widget voor actuele EPEX uurprijzen in Nederland?", f"Ja. Spotpuls werkt gratis als telefoon-app (PWA) op Android en iPhone inclusief een startscherm-widget met de stroomprijs van dit uur en het volgende uur ({z_code})."),
        "de": ("Gibt es eine kostenlose App mit Widget für den Strompreis heute?", f"Ja. Spotpuls lässt sich kostenlos als App auf Android und iPhone installieren und bietet ein Homescreen-Widget für die aktuelle und nächste Börsenstunde ({z_code})."),
        "at": ("Gibt es eine kostenlose Strompreis-App und ein Widget für Österreich?", f"Ja. Spotpuls funktioniert kostenlos als App für Android und iPhone inklusive Homescreen-Widget mit dem aktuellen und nächsten Stundenpreis ({z_code})."),
        "ch": ("Gibt es eine kostenlose Strompreis-App mit Widget für die Schweiz?", f"Ja. Über App & Widget installierst du Spotpuls kostenlos auf Android und iPhone samt Homescreen-Widget für den aktuellen und nächsten Spotpreis ({z_code})."),
        "gb": ("Is there a free UK electricity price app and home screen widget?", f"Yes. Install Spotpuls free on Android or iPhone via the App & Widget button and add a home screen widget showing the current and next hourly price ({z_code})."),
        "ie": ("Is there a free Ireland electricity spot price app and widget?", f"Yes. Install Spotpuls free on Android or iPhone via App & Widget and add a home screen widget showing the current and next hourly SEMOpx price ({z_code})."),
        "dk": ("Findes der en gratis elpris-app og widget til telefonen i Danmark?", f"Ja. Spotpuls kan installeres gratis som app på Android og iPhone med en widget til startskærmen, der viser elprisen nu og i næste time ({z_code})."),
        "se": ("Finns det en gratis elpris-app och widget för mobilen i Sverige?", f"Ja. Installera Spotpuls gratis som mobilapp på Android eller iPhone via App & Widget och lägg till en widget med aktuellt och nästa timpris ({z_code})."),
        "no": ("Finnes det en gratis strømpris-app og widget for mobil i Norge?", f"Ja. Installer Spotpuls gratis på Android eller iPhone via App & Widget og legg til en hjemskjerm-widget som viser strømprisen nå og neste time ({z_code})."),
        "lv": ("Vai ir pieejama bezmaksas elektrības biržas cenas lietotne un logrīks?", f"Jā. Spotpuls darbojas kā bezmaksas mobilā lietotne (PWA) Android un iPhone tālruņos ar sākuma ekrāna logrīku pašreizējai un nākamajai stundai ({z_code})."),
        "lt": ("Ar yra nemokama elektros biržos kainos programėlė ir valdiklis telefonui?", f"Taip. Spotpuls galima nemokamai įdiegti kaip programėlę Android ir iPhone telefonuose su pradinio ekrano valdikliu, rodančiu dabartinės ir kitos valandos kainą ({z_code})."),
        "ee": ("Kas elektri börsihinna jaoks on tasuta äpp ja avaekraani vidin?", f"Jah. Spotpuls töötab tasuta telefoniäpina (PWA) Androidis ja iPhone'is ning pakub avaekraani vidinat käesoleva ja järgmise tunni hinnaga ({z_code})."),
        "es": ("¿Hay una app gratuita con widget para ver el precio de la luz hoy?", f"Sí. Puedes instalar Spotpuls gratis como app en Android y iPhone desde App & Widget y añadir un widget con el precio actual y de la hora siguiente ({z_code})."),
        "fr": ("Existe-t-il une application gratuite avec widget pour le prix spot?", f"Oui. Installez Spotpuls gratuitement sur Android ou iPhone via App & Widget pour afficher le prix actuel et l'heure suivante ({z_code}) sur l'écran d'accueil."),
        "cz": ("Existuje bezplatná aplikace a widget pro spotové ceny elektřiny?", f"Ano. Spotpuls nainstalujete zdarma jako aplikaci pro Android i iPhone včetně widgetu na plochu s cenou pro aktuální a příští hodinu ({z_code})."),
        "sk": ("Existuje bezplatná aplikácia a widget pre spotové ceny elektriny?", f"Áno. Spotpuls si nainštalujete zadarmo ako aplikáciu pre Android aj iPhone s widgetom zobrazujúcim aktuálnu a nasledujúcu hodinu ({z_code})."),
        "pl": ("Czy dostępna jest darmowa aplikacja i widget z cenami prądu TGE?", f"Tak. Spotpuls działa bezpłatnie jako aplikacja na Androida i iPhone'a z widgetem ekranu głównego pokazującym bieżącą i następną godzinę ({z_code})."),
        "ro": ("Există o aplicație gratuită cu widget pentru prețul PZU OPCOM?", f"Da. Spotpuls se instalează gratuit ca aplicație pe Android și iPhone și oferă un widget cu prețul curent și cel din ora următoare ({z_code})."),
        "hr": ("Postoji li besplatna aplikacija i widget za CROPEX cijene struje?", f"Da. Spotpuls radi besplatno kao aplikacija za Android i iPhone uz widget na početnom zaslonu s trenutnom i sljedećom satnom cijenom ({z_code})."),
        "si": ("Ali obstaja brezplačna aplikacija in pripomoček za ceno elektrike?", f"Da. Spotpuls lahko brezplačno namestite kot aplikacijo na Android in iPhone z widgetom za trenutno in naslednjo uro ({z_code})."),
        "hu": ("Van ingyenes mobilalkalmazás és widget a HUPX áramárakhoz?", f"Igen. A Spotpuls ingyenesen telepíthető Android és iPhone alkalmazásként kezdőképernyő-widgettel az aktuális és a következő óra árához ({z_code})."),
        "gr": ("Υπάρχει δωρεάν εφαρμογή και widget για την τιμή ρεύματος HEnEx;", f"Ναι. Εγκαταστήστε δωρεάν το Spotpuls σε Android ή iPhone από το App & Widget με widget για την τρέχουσα και την επόμενη ώρα ({z_code})."),
        "en": ("Is there a free electricity spot price phone app and home screen widget?", f"Yes. Install Spotpuls free on Android or iPhone via the App & Widget button and add a home screen widget showing the current and next hourly price across 40 European zones."),
    }
    if cid in APP_FAQ_BY_LOCALE:
        items = list(items) + [APP_FAQ_BY_LOCALE[cid]]
    return heading, items


def render_intl_static_24h_rows(z_code: str, exchange_name: str, unit: str, vat_pct: str) -> str:
    rows = []
    for hr in range(24):
        h1 = f"{hr:02d}:00"
        h2 = f"{(hr + 1) % 24:02d}:00"
        rows.append(
            f"<tr><td>{h1} - {h2}</td><td>{html.escape(exchange_name)} {html.escape(z_code)} (live)</td><td>7d model ({html.escape(unit)})</td><td>VAT {html.escape(vat_pct)}% + grid</td><td>100m wind &amp; solar</td></tr>"
        )
    return "\n                                ".join(rows)


def render_intl_market_facts_panel(cid: str, loc: dict, z_code: str, exchange_name: str, pub_time: str, tz_name: str, zones_str: str, vat_pct: str) -> str:
    zone_codes = loc.get("zones", [z_code])
    total_wind = sum(int(BIDDING_ZONES.get(zc, {}).get("windCapMw", 0)) for zc in zone_codes)
    total_solar = sum(int(BIDDING_ZONES.get(zc, {}).get("solarCapMw", 0)) for zc in zone_codes)
    total_nuclear = sum(int(BIDDING_ZONES.get(zc, {}).get("nuclearCapMw", 0)) for zc in zone_codes)
    unit = loc.get("unit", "ct/kWh")
    api_url = f"https://spotpuls.app/api/v1/prices?zone={z_code}&vat=1"
    return f"""            <section class="panel-box" id="market-facts">
                <div class="panel-head">
                    <h2>{html.escape(loc['countryName'].upper())} ({html.escape(z_code)}): {html.escape(exchange_name.upper())} MARKET SPECS &amp; 7-DAY DRIVERS</h2>
                    <a href="/api-docs/" style="color:var(--signal-yellow); font-family:var(--mono); font-size:12px; font-weight:700;">API &amp; Guides &rarr;</a>
                </div>
                <div class="panel-body">
                    <div class="table-wrap">
                        <table class="data-table">
                            <tbody>
                                <tr><td><strong>Power Exchange &amp; Bidding Zones</strong></td><td>{html.escape(exchange_name)} ({html.escape(zones_str)})</td></tr>
                                <tr><td><strong>Day-Ahead Auction Release</strong></td><td>Daily ~{html.escape(pub_time)} ({html.escape(tz_name)})</td></tr>
                                <tr><td><strong>Display Unit &amp; Residential VAT</strong></td><td>{html.escape(unit)} &middot; VAT {html.escape(vat_pct)} % (toggleable to 0 %)</td></tr>
                                <tr><td><strong>Installed Forecast Drivers</strong></td><td>Wind {total_wind:,} MW &middot; Solar {total_solar:,} MW{f' &middot; Nuclear {total_nuclear:,} MW' if total_nuclear > 0 else ''}</td></tr>
                                <tr><td><strong>Phone App, Widget &amp; Free API</strong></td><td>Install free PWA + iOS/Android Home Screen Widget (top bar) &middot; Open JSON API: <a href="{api_url}"><code>/api/v1/prices?zone={html.escape(z_code)}</code></a></td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </section>"""


def build_country_page(cid: str, loc: dict) -> str:
    z_code = loc.get("defaultZone", "FI")
    z_meta = BIDDING_ZONES.get(z_code, {})
    exchange_name = z_meta.get("exchange", "Nord Pool / ENTSO-E")
    pub_h = int(z_meta.get("pubHour", 13))
    pub_m = int(z_meta.get("pubMin", 0))
    tz_name = z_meta.get("tz", "Europe/Berlin")
    zones_str = ", ".join(loc.get("zones", [z_code]))
    vat_pct = f"{loc.get('vatRate', 0.25) * 100:.1f}".rstrip("0").rstrip(".")

    faq_heading, faq_items = build_localized_faqs(
        cid, loc, z_code, exchange_name, f"{pub_h:02d}:{pub_m:02d}", tz_name, zones_str, vat_pct
    )
    faq_entity = {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq_items
        ],
    }
    faq_html_items = "\n".join(
        f'''                    <details class="faq-item" open style="border-bottom:1px solid #d8d4c7; padding:10px 0;">
                        <summary style="font-weight:700; cursor:pointer; font-size:14px;">{html.escape(q)}</summary>
                        <p style="margin-top:6px; font-size:13.5px; color:#3a3e38; line-height:1.6;">{html.escape(a)}</p>
                    </details>'''
        for q, a in faq_items
    )

    full_schema = build_market_schema_graph(cid, extra_entities=[faq_entity])
    hreflang_html = render_hreflang_tags()
    zone_opts = render_zone_options_html(cid)
    lang_opts = render_language_options_html(cid)
    api_section_html = render_open_api_section_html(cid, prefix="/")
    loc_json = json.dumps({"countryId": cid, **loc}, ensure_ascii=False)
    canonical_url = f"{SITE_URL}{loc['path']}"
    CUSTOM_TITLES = {
        "bg": "IBEX цени ден напред днес и утре (ИБЕКС БГ) | Spotpuls",
        "pt": "OMIE Spot Hoje: Preço da Eletricidade por Hora | Spotpuls",
        "es": "Precio de la Luz Hoy por Horas (OMIE / PVPC) | Spotpuls",
        "ro": "Preț PZU OPCOM Azi pe Ore și Prognoză 7 Zile | Spotpuls",
        "nl": "EPEX Prijzen Vandaag: Actuele Uurprijzen NL | Spotpuls",
        "be": "Actuele Stroomprijs per Uur België (Belpex + App) | Spotpuls",
        "de": "Strompreis heute stundengenau & EPEX Prognose | Spotpuls",
        "at": "Strompreis Österreich heute & Prognose (AT) | Spotpuls",
        "ch": "Strompreis Schweiz heute & Prognose (EPEX CH) | Spotpuls",
        "hr": "CROPEX Cijena Struje Danas po Satima (HR) | Spotpuls",
        "si": "Cena Elektrike Danes (BSP SouthPool) & Napoved | Spotpuls",
        "sk": "Spotové Ceny Elektriny Dnes a Zajtra (OKTE) | Spotpuls",
        "cz": "Spotová cena elektřiny dnes a zítra (OTE) | Spotpuls",
        "pl": "Cena Prądu Dziś (TGE / RDN) i Prognoza 7 Dni | Spotpuls",
        "hu": "HUPX DAM Árak és Órás Áramár Ma (7 Napos) | Spotpuls",
        "dk": "Aktuel Elpris Time for Time i Dag (DK1/DK2) | Spotpuls",
        "se": "Elpris Timme för Timme Idag (SE1-SE4) | Spotpuls",
        "no": "Strømpris Time for Time i Dag (NO1-NO5) | Spotpuls",
        "lv": "Elektrības biržas cena pa stundām šodien (LV) | Spotpuls",
        "ee": "Elektri Börsihind Täna ja Soodus Elekter (EE) | Spotpuls",
        "lt": "Elektros biržos kaina šiandien (LT + App) | Spotpuls",
        "gb": "UK Electricity Price per kWh Today & Forecast | Spotpuls",
        "ie": "Ireland Electricity Price Today (SEMOpx) | Spotpuls",
        "fr": "Prix Électricité Spot Aujourd'hui (EPEX FR) | Spotpuls",
        "it": "PUN Oggi (Prezzo Unico Nazionale) e Prezzo Zonale | Spotpuls",
        "gr": "Τιμή kWh Σήμερα (HEnEx) & Πρόβλεψη 7 Ημερών | Spotpuls",
        "en": "European Electricity Spot Prices Today (40 Zones) | Spotpuls",
    }
    page_title = CUSTOM_TITLES.get(cid, f"{loc['brandSubtitle']} ({loc['countryName']}) | Spotpuls")
    CUSTOM_H1S = {
        "bg": "IBEX цени на тока ден напред (ИБЕКС БГ) и 7-дневна прогноза",
        "pt": "OMIE Spot hoje: preço da eletricidade por hora em Portugal (7 dias)",
        "es": "Precio de la luz hoy hora a hora (OMIE / PVPC) y previsión 7 días",
        "ro": "Preț PZU OPCOM azi pe ore și prognoză energie electrică 7 zile (RO)",
        "nl": "EPEX prijzen vandaag: actuele stroomprijzen per uur Nederland (NL)",
        "be": "Actuele stroomprijs per uur België vandaag (Belpex / EPEX Spot)",
        "de": "Strompreis heute stundengenau (EPEX DE-LU) und 7-Tage-Prognose",
        "at": "Strompreis Österreich heute stundengenau (EPEX AT) & 7-Tage-Prognose",
        "ch": "Strompreis Börse Schweiz heute (EPEX CH) & 7-Tage-Prognose",
        "hr": "CROPEX cijena električne energije i struje danas po satima (HR)",
        "si": "Cena elektrike danes po urah (BSP SouthPool SI) in 7-dnevna napoved",
        "sk": "Spotové ceny elektriny dnes a zajtra (OKTE SK) a 7-dňová predikcia",
        "cz": "Spotová cena elektřiny dnes po hodinách (OTE ČR) a 7denní predikce",
        "pl": "Cena prądu dziś godzina po godzinie (TGE / RDN) i prognoza 7 dni",
        "hu": "HUPX DAM órás áramár ma (Magyarország) és 7 napos előrejelzés",
        "dk": "Aktuel elpris time for time i dag (DK1 / DK2) og 7 dages elprognose",
        "se": "Elpris timme för timme idag (SE1-SE4) och 7 dygns spotprisprognos",
        "no": "Strømpris time for time i dag (NO1-NO5) og 7-dagers strømprognose",
        "lv": "Elektrības biržas cena pa stundām šodien (Nord Pool LV) un 7d prognoze",
        "ee": "Elektri börsihind täna tundide kaupa (Nord Pool EE) ja 7 päeva prognoos",
        "lt": "Elektros biržos kaina šiandien kas valandą (Nord Pool LT) ir 7d prognozė",
        "gb": "UK Electricity Price per kWh Today & 7-Day Spot Forecast (GB)",
        "ie": "Ireland Electricity Spot Price Today (SEMOpx / IE-SEM) & 7-Day Forecast",
        "fr": "Prix électricité spot aujourd'hui heure par heure (EPEX FR) & 7 jours",
        "it": "PUN oggi (Prezzo Unico Nazionale) e prezzo zonale orario GME (6 zone)",
        "gr": "Τιμή ρεύματος kWh σήμερα ανά ώρα (HEnEx GR) & πρόβλεψη 7 ημερών",
        "en": "European Electricity Spot Prices Today & 7-Day Forecast (40 Zones)",
    }
    page_h1 = CUSTOM_H1S.get(cid, loc["chartTitle"])
    CUSTOM_DESCRIPTIONS = {
        "bg": "IBEX цени на тока ден напред по часове за днес и утре (България). Виж най-евтините часове, графика на живо, 7-дневна прогноза и мобилно приложение.",
        "pt": "Preço OMIE Spot hoje e amanhã hora a hora em Portugal (cênt./kWh). Veja as horas mais baratas hoje, gráfico ao vivo, previsão de 7 dias e app grátis.",
        "es": "Precio de la luz hoy y mañana hora a hora (OMIE / PVPC España). Consulta las horas más baratas, previsión a 7 días, app con widget y API gratuita.",
        "ro": "Preț PZU OPCOM azi și mâine pe ore pentru energia electrică din România. Vezi cele mai ieftine ore, prognoza pe 7 zile, graficul live și API gratuit.",
        "nl": "EPEX prijzen vandaag en morgen per uur in Nederland (actuele uurprijzen). Bekijk goedkoopste uren, 7-daagse voorspelling, gratis app en open API.",
        "be": "Actuele stroomprijs België vandaag en morgen per uur (Belpex / EPEX Spot). Vind de goedkoopste uren, 7-daagse verwachting en gratis app met widget.",
        "de": "Aktueller Strompreis heute und morgen stundengenau (EPEX Spot DE-LU). Günstigste Stunden für Wallbox & Wärmepumpe, 7-Tage-Prognose und kostenlose App.",
        "at": "Strompreis Österreich heute und morgen im Stundenverlauf (EPEX Spot AT). Günstigste Ladestunden, 7-Tage-Prognose, kostenlose App und offene API.",
        "ch": "Aktueller Schweizer Börsenstrompreis heute und morgen pro Stunde (EPEX CH). Günstigste Stunden, 7-Tage-Prognose, kostenlose App und REST-API.",
        "hr": "CROPEX cijena struje danas i sutra po satima u Hrvatskoj. Pogledajte najjeftinije sate za punjenje, 7-dnevnu prognozu električne energije i API.",
        "si": "Cena elektrike danes in jutri po urah na borzi BSP SouthPool (Slovenija). Preverite najcenejše ure, 7-dnevno napoved, omrežnino in brezplačen API.",
        "sk": "Spotové ceny elektriny dnes a zajtra po hodinách (OKTE Slovensko). Pozrite si najlacnejšie hodiny, 7-dňovú predikciu cien a bezplatné API.",
        "cz": "Spotová cena elektřiny dnes a zítra po hodinách (OTE ČR). Zjistěte nejlevnější hodiny pro nabíjení a bojler, 7denní predikci a otevřené API.",
        "pl": "Cena prądu dziś i jutro godzina po godzinie (TGE RDN Polska). Sprawdź najtańsze godziny, 7-dniową prognozę cen energii, aplikację i darmowe API.",
        "hu": "HUPX DAM órás áramárak ma és holnap (Magyarország). Nézd meg a legolcsóbb órákat, a 7 napos előrejelzést, a töltésoptimalizálót és az ingyenes API-t.",
        "dk": "Aktuel elpris time for time i dag og i morgen (DK1 & DK2 Danmark). Find de billigste timer til elbil, 7 dages elprognose, gratis app og API.",
        "se": "Dagens elpris timme för timme idag och imorgon (SE1-SE4 Sverige). Hitta billigaste timmarna, 7 dygns spotprisprognos, gratis app och API.",
        "no": "Strømpris time for time i dag og i morgen i Norge (NO1-NO5). Se billigste timer for elbillading, 7-dagers strømprognose, gratis app og API.",
        "lv": "Elektrības biržas cena pa stundām šodien un rīt (Nord Pool Latvija). Apskati lētākās stundas, 7 dienu cenu prognozi, bezmaksas lietotni un API.",
        "ee": "Elektri börsihind täna ja homme tundide kaupa (Nord Pool Eesti). Leia soodus elekter täna, 7 päeva hinnaprognoos, tasuta äpp ja avatud API.",
        "lt": "Elektros biržos kaina šiandien ir rytoj kas valandą (Nord Pool Lietuva). Pigiausios valandos, 7 dienų prognozė, nemokama programėlė ir API.",
        "gb": "Current UK electricity price per kWh today and tomorrow (GB spot). Track cheapest off-peak hours, 7-day forecast, free phone app widget and open API.",
        "ie": "Live Ireland electricity spot prices today and tomorrow hourly (SEMOpx / IE-SEM). Find cheapest charging hours, 7-day forecast, free app and API.",
        "fr": "Prix électricité spot aujourd'hui et demain heure par heure (EPEX Spot France). Heures les moins chères, prévision 7 jours, app gratuite et API.",
        "it": "Prezzo Unico Nazionale (PUN) oggi e domani e prezzo zonale orario GME per tutte le 6 zone italiane. Confronta le ore più convenienti e la previsione 7gg.",
        "gr": "Τιμή ρεύματος kWh σήμερα και αύριο ανά ώρα στο Χρηματιστήριο Ενέργειας (HEnEx). Δείτε τις φθηνότερες ώρες, 7ήμερη πρόβλεψη και δωρεάν API.",
        "en": "Live European electricity spot prices today and tomorrow across 40 zones. Check cheapest hours, 7-day AI forecast, free phone app widget and open API.",
    }
    page_desc = CUSTOM_DESCRIPTIONS.get(cid, loc["transferLead"])
    static_rows_html = render_intl_static_24h_rows(z_code, exchange_name, loc["unit"], vat_pct)
    market_facts_html = render_intl_market_facts_panel(cid, loc, z_code, exchange_name, f"{pub_h:02d}:{pub_m:02d}", tz_name, zones_str, vat_pct)
    seo_ai_tags = render_seo_ai_head_tags(page_title, page_desc, canonical_url, loc["lang"], z_code)

    market_links = " ".join(
        f'<a href="{m["path"]}" style="margin-right:10px;">{html.escape(m["languageLabel"])}</a>'
        for m in MARKET_LOCALES.values()
    )

    return f"""<!DOCTYPE html>
<html lang="{loc['lang']}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(page_title)}</title>
    <meta name="description" content="{html.escape(page_desc)}">
    <meta name="geo.region" content="{loc['geoRegion']}">
    <meta name="content-language" content="{loc['lang']}">
    <link rel="canonical" href="{canonical_url}" />
{hreflang_html}
    <link rel="icon" type="image/svg+xml" href="/favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
    <link rel="manifest" href="/site.webmanifest">
    <link rel="stylesheet" href="/styles.css?v=49">
    <script type="application/ld+json">
{json.dumps(full_schema, ensure_ascii=False, indent=2)}
    </script>
{seo_ai_tags}
    <script>
    window.ACTIVE_COUNTRY_LOCALE = {loc_json};
    </script>
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <div class="header-main">
                <a href="./" class="brand-link">
                    <span class="brand-title"><img src="/favicon.svg?v=37" alt="" width="24" height="24" style="vertical-align:-5px; margin-right:8px;">Spotpuls</span>
                    <span class="brand-subtitle">{html.escape(loc['brandSubtitle'])}</span>
                </a>
                <div class="header-right">
                    <nav class="main-nav" aria-label="Navigation">
                        <a href="./">{html.escape(loc['navChart'])}</a>
                        <a href="#tuntitaulukko">{html.escape(loc['navTable'])}</a>
                        <a href="#siirtohintalaskuri">{html.escape(loc['navTransfer'])}</a>
                        <a href="#optimoija">{html.escape(loc['navOptimizer'])}</a>
                        <a href="#avoin-api">{html.escape(loc['navApi'])}</a>
                    </nav>
                    <div class="header-market-controls">
                        <select id="zone-select" class="header-select" aria-label="{html.escape(loc['zoneSelectLabel'])}">
                            {zone_opts}
                        </select>
                        <select id="lang-select" class="header-select" aria-label="{html.escape(loc['langSelectLabel'])}">
                            {lang_opts}
                        </select>
                    </div>
                </div>
            </div>
{render_header_adomatic_banner()}
        </div>
    </header>

    <main class="container">
        <div class="first-screen-stage">
            <section class="hero-chart-box">
                <div class="page-h1-strip">
                    <h1 class="page-h1">{html.escape(page_h1)}</h1>
                </div>
                <div id="first-screen-summary-strip" class="first-screen-summary-strip" aria-live="polite"></div>
                <div id="day-tabs" class="day-tabs"></div>

                <div class="panel-body" style="padding:10px 14px; border-bottom:var(--border-heavy);">
                    <div id="chart-readout-strip" class="chart-readout-strip" style="margin-bottom:8px;">
                        {html.escape(loc['hoverHint'])}
                    </div>

                    <div class="chart-legend" style="padding-top:4px;">
                        <span class="legend-item"><span class="legend-swatch" style="background:#009e3d;"></span> {html.escape(loc['tierCheap'])}</span>
                        <span class="legend-item"><span class="legend-swatch" style="background:#0038ff;"></span> {html.escape(loc['tierNorm'])}</span>
                        <span class="legend-item"><span class="legend-swatch" style="background:#ff3b00;"></span> {html.escape(loc['tierHigh'])}</span>
                        <span class="legend-item"><span class="legend-swatch" style="background:#ffd000;"></span> {html.escape(loc['legendRange'])}</span>
                        <span id="chart-view-title" style="font-family:var(--mono); font-size:11.5px; font-weight:700; text-transform:uppercase; margin-left:auto;">{html.escape(loc['chartTitle'])}</span>
                    </div>
                </div>

                <div class="svg-chart-wrapper">
                    <button type="button" id="chart-prev-day" class="chart-edge-arrow chart-edge-prev" aria-label="Prev">
                        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="square" stroke-linejoin="miter"><polyline points="15 18 9 12 15 6"></polyline></svg>
                    </button>
                    <div id="chart-floating-tooltip" class="chart-floating-tooltip" aria-live="polite"></div>
                    <div id="price-chart" class="svg-chart-container" style="border:none; padding:12px 8px 6px;">
                        ...
                    </div>
                    <button type="button" id="chart-next-day" class="chart-edge-arrow chart-edge-next" aria-label="Next">
                        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="square" stroke-linejoin="miter"><polyline points="9 18 15 12 9 6"></polyline></svg>
                    </button>
                </div>

                <div class="scroll-down-bar" style="margin-top:0; border:none; border-top:var(--border-heavy);">
                    <span>{html.escape(loc['scrollDownText'])}</span>
                    <div class="scroll-down-links">
                        <a href="#tuntitaulukko">{html.escape(loc['navTable'])}</a>
                        <a href="#siirtohintalaskuri">{html.escape(loc['navTransfer'])}</a>
                        <a href="#optimoija">{html.escape(loc['navOptimizer'])}</a>
                        <a href="#avoin-api">{html.escape(loc['navApi'])}</a>
                    </div>
                </div>
            </section>
        </div>

        <div class="below-fold-section">
            <section class="panel-box" id="tuntitaulukko">
                <div class="panel-head">
                    <h2>{html.escape(loc['tableHeading'])}</h2>
                </div>
                <div class="panel-body">
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>{html.escape(loc['colTime'])}</th>
                                    <th>{html.escape(loc['colSpot'])}</th>
                                    <th>{html.escape(loc['colRange'])}</th>
                                    <th>{html.escape(loc['colTotal'])}</th>
                                    <th>{html.escape(loc['colWeather'])}</th>
                                </tr>
                            </thead>
                            <tbody id="hourly-table-body">
                                {static_rows_html}
                            </tbody>
                        </table>
                    </div>
                </div>
            </section>

            <section class="instrument-strip" id="siirtohintalaskuri">
                <div class="instrument-strip-top">
                    <h2>{html.escape(loc['transferHeading'])}</h2>
                    <p>{html.escape(loc['transferLead'])}</p>
                </div>

                <div class="control-matrix">
                    <form id="postal-search-form" class="control-cell" onsubmit="return false;">
                        <label for="postal-input" class="field-label">{html.escape(loc['postalLabel'])}</label>
                        <div class="postal-input-group">
                            <input type="text" id="postal-input" class="input-control" value="{html.escape(loc['defaultPostal'])}" placeholder="{html.escape(loc['postalPlaceholder'])}">
                            <button type="submit" class="btn-primary">{html.escape(loc['setBtn'])}</button>
                        </div>
                    </form>

                    <div class="control-cell">
                        <span class="field-label">{html.escape(loc['tariffLabel'])}</span>
                        <div class="seg-group">
                            <button type="button" class="seg-btn active" data-tariff-btn="general">{html.escape(loc['tariffGeneral'])}</button>
                            <button type="button" class="seg-btn" data-tariff-btn="time">{html.escape(loc['tariffTime'])}</button>
                        </div>
                    </div>

                    <div class="control-cell">
                        <label for="margin-input" class="field-label">{html.escape(loc['marginLabel'])}</label>
                        <input type="number" id="margin-input" class="input-control" step="0.05" min="0" max="500" value="{loc.get('defaultMargin', 0.45)}">
                    </div>

                    <div class="control-cell">
                        <label for="vat-select" class="field-label">{html.escape(loc['vatLabel'])}</label>
                        <select id="vat-select" class="select-control">
                            <option value="1" selected>{html.escape(loc['vatIncl'])}</option>
                            <option value="0">{html.escape(loc['vatZero'])}</option>
                        </select>
                    </div>
                </div>

                <div id="detected-dso-banner" class="detected-dso-banner"></div>
            </section>

            <div class="desk-grid">
                <section class="panel-box">
                    <div class="panel-head">
                        <h2>{html.escape(loc['receiptNowTitle'])}</h2>
                    </div>
                    <div class="panel-body" id="receipt-ledger-body"></div>
                </section>

                <section class="panel-box" id="optimoija">
                    <div class="panel-head">
                        <h2>{html.escape(loc['navOptimizer'])}</h2>
                    </div>
                    <div class="panel-body">
                        <div class="opt-controls-row">
                            <div style="flex:1; min-width:180px;">
                                <span class="field-label">{html.escape(loc['optDurationLabel'])}</span>
                                <div class="seg-group">
                                    <button type="button" class="seg-btn" data-win-hours="1">1h</button>
                                    <button type="button" class="seg-btn" data-win-hours="2">2h</button>
                                    <button type="button" class="seg-btn active" data-win-hours="3">3h</button>
                                    <button type="button" class="seg-btn" data-win-hours="4">4h</button>
                                    <button type="button" class="seg-btn" data-win-hours="6">6h</button>
                                    <button type="button" class="seg-btn" data-win-hours="8">8h</button>
                                </div>
                            </div>
                            <div style="width:110px;">
                                <label for="appliance-kw-input" class="field-label">{html.escape(loc['optKwLabel'])}</label>
                                <input type="number" id="appliance-kw-input" class="input-control" step="0.1" min="0.1" max="50" value="11">
                            </div>
                        </div>
                        <div id="cheapest-window-result"></div>
                    </div>
                </section>
            </div>

{render_adomatic_own_banner()}

{api_section_html}

{market_facts_html}

            <section class="panel-box" id="faq">
                <div class="panel-head">
                    <h2>{html.escape(faq_heading)}</h2>
                </div>
                <div class="panel-body">
{faq_html_items}
                </div>
            </section>
        </div>
    </main>

    <footer class="site-footer">
        <div class="footer-inner">
            <div>
                <strong style="color:#ffffff;">Spotpuls (spotpuls.app) — {html.escape(loc['countryName'])}</strong>
                <p style="margin-top:6px; max-width:680px;">{html.escape(loc['brandSubtitle'])}</p>
            </div>
            <div class="footer-links">
                <a href="./">{html.escape(loc['navChart'])}</a>
                <a href="#avoin-api">{html.escape(loc['navApi'])}</a>
                <a href="/api-docs/">API Docs</a>
                <a href="/openapi.json">OpenAPI 3.1</a>
                <a href="/llms.txt">llms.txt</a>
                <a href="https://www.laavutkartalla.fi/en.html" target="_blank" rel="noopener">Nordic Shelter Map</a>
            </div>
            <div style="width:100%; padding-top:12px; border-top:1px solid #2b2e28; font-size:11px; line-height:1.8;">
                <span style="color:#ffffff; margin-right:8px;">SPOT MARKETS (28 LANGUAGES / 40 ZONES):</span>
                {market_links}
            </div>
        </div>
    </footer>

    <script src="/dso_data.js"></script>
    <script src="/ml_weights.js"></script>
    <script src="/nordpool_models.js"></script>
    <script src="/app.js?v=47"></script>
</body>
</html>
"""


def build_api_docs_page() -> str:
    lang_opts = render_language_options_html("en")
    zone_rows = []
    for zcode, z in BIDDING_ZONES.items():
        json_href = f"/api/v1/prices?zone={zcode}&vat=1"
        ha_href = f"/api/v1/ha/{zcode}.json"
        shelly_href = f"/api/v1/shelly/{zcode}.json"
        evcc_href = f"/api/v1/evcc/{zcode}.json"
        csv_href = f"/api/v1/prices?zone={zcode}&vat=1&format=csv"
        ical_href = f"/api/v1/ical/{zcode}.ics"
        widget_href = f"/api/v1/widget/{zcode}?theme=light"
        badge_href = f"/api/v1/badge/{zcode}.svg"
        zone_rows.append(
            f"""                            <tr>
                                <td><strong><code>{html.escape(zcode)}</code></strong></td>
                                <td>{html.escape(z['name'])}</td>
                                <td>{html.escape(z['exchange'])}</td>
                                <td><code>{html.escape(z['tz'])}</code></td>
                                <td>{z['windCapMw']} MW / {z['solarCapMw']} MW</td>
                                <td style="white-space:nowrap;">
                                    <a href="{json_href}">JSON</a> &middot;
                                    <a href="{ha_href}">HA</a> &middot;
                                    <a href="{shelly_href}">Shelly</a> &middot;
                                    <a href="{evcc_href}">EVCC</a> &middot;
                                    <a href="{csv_href}">CSV</a> &middot;
                                    <a href="{ical_href}">iCal</a> &middot;
                                    <a href="{widget_href}">Widget</a> &middot;
                                    <a href="{badge_href}">Badge</a>
                                </td>
                            </tr>"""
        )

    market_links = " ".join(
        f'<a href="{m["path"]}" style="margin-right:10px;">{html.escape(m["languageLabel"])}</a>'
        for m in MARKET_LOCALES.values()
    )

    api_schema = {
        "@context": "https://schema.org",
        "@type": "WebAPI",
        "name": "Spotpuls Open Electricity Spot, 7-Day Forecast & Smart Automation REST API",
        "url": f"{SITE_URL}/api/v1/prices",
        "documentation": f"{SITE_URL}/api-docs/",
        "description": "Free CORS-enabled REST API serving official day-ahead electricity spot prices, 7-day Log-Merit + Hist-GBDT regional forecasts, and native Home Assistant, Shelly, EVCC, Victron/Node-RED, ESPHome, CSV, iCal, Prometheus, plain-text, SVG badge, and iframe widget feeds across all 40 European bidding zones.",
        "provider": {"@type": "Organization", "name": "Spotpuls", "url": SITE_URL},
    }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spotpuls Open REST API — Day-Ahead Electricity Spot Prices &amp; 7-Day Forecast (40 Zones) | Spotpuls</title>
    <meta name="description" content="Free, zero-key, CORS-enabled REST API for live European day-ahead electricity spot prices, 7-day Log-Merit + Hist-GBDT forecasts, and plug-and-play integrations for Home Assistant, Shelly, EVCC, ESPHome, Node-RED, Google Sheets, iCal, Prometheus, and iframe widgets.">
    <link rel="canonical" href="{SITE_URL}/api-docs/" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
    <link rel="manifest" href="/site.webmanifest">
    <link rel="stylesheet" href="/styles.css?v=49">
    <script type="application/ld+json">
{json.dumps(api_schema, ensure_ascii=False, indent=2)}
    </script>
{render_seo_ai_head_tags("Spotpuls Open REST API — Day-Ahead Electricity Spot Prices & 7-Day Forecast (40 Zones) | Spotpuls", "Free, zero-key, CORS-enabled REST API for live European day-ahead electricity spot prices, 7-day Log-Merit + Hist-GBDT forecasts, and plug-and-play integrations for Home Assistant, Shelly, EVCC, ESPHome, Node-RED, Google Sheets, iCal, Prometheus, and iframe widgets.", f"{SITE_URL}/api-docs/", "en_US", "FI")}
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <div class="header-main">
                <a href="/en/" class="brand-link">
                    <span class="brand-title"><img src="/favicon.svg?v=37" alt="" width="24" height="24" style="vertical-align:-5px; margin-right:8px;">Spotpuls</span>
                    <span class="brand-subtitle">Open Electricity Spot, 7-Day Forecast &amp; Universal Automation API — 40 European Bidding Zones</span>
                </a>
                <div class="header-right">
                    <nav class="main-nav" aria-label="API Navigation">
                        <a href="/">FI</a>
                        <a href="/en/">Dashboard (EN)</a>
                        <a href="#endpoints">Endpoints</a>
                        <a href="#integrations">Integrations</a>
                        <a href="#guides">Guides</a>
                        <a href="#zones">40 Zones</a>
                        <a href="/openapi.json">OpenAPI 3.1</a>
                    </nav>
                    <div class="header-market-controls">
                        <select id="lang-select" class="header-select" aria-label="Language" onchange="if(this.value)window.location.href=this.value;">
                            {lang_opts}
                        </select>
                    </div>
                </div>
            </div>
{render_header_adomatic_banner()}
        </div>
    </header>

    <main class="container" style="padding-top:24px;">
        <section class="panel-box" id="endpoints">
            <div class="panel-head">
                <h1>SPOTPULS OPEN REST API (V1) — FREE, NO API KEY, CORS *</h1>
                <a href="/openapi.json" style="color:var(--signal-yellow); font-family:var(--mono); font-size:12px; font-weight:700;">openapi.json &rarr;</a>
            </div>
            <div class="panel-body">
                <p style="font-size:14.5px; max-width:940px; margin-bottom:14px;">
                    <strong>Spotpuls (<code>https://spotpuls.app</code>)</strong> provides a free, zero-key, CORS-enabled REST &amp; automation API delivering official day-ahead electricity spot prices together with an empirically calibrated 7-day (168 h) Log-Merit + Hist-GBDT hourly forecast (including negative price regimes and conformal probability bands) across all 40 European bidding zones. Ten native output formats allow direct integration into Home Assistant, Shelly Gen2/Gen3, ESPHome, EVCC, Node-RED/Victron, Python, calendars, spreadsheets, monitoring stacks, and AI coding assistants.
                </p>

                <div class="api-card" style="margin-bottom:14px; border:2px solid #111210; background:#fffdf2;">
                    <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:8px;">
                        <span class="field-label" style="margin-bottom:0;">BUILDING WITH CHATGPT, CLAUDE OR CURSOR? COPY AI CONTEXT (LLMS.TXT)</span>
                        <button type="button" class="api-copy-btn" onclick="navigator.clipboard&&navigator.clipboard.writeText(document.getElementById('ai-prompt-box').textContent).then(()=>{{this.textContent='Copied!';setTimeout(()=>this.textContent='Copy AI Prompt',1800);}});">Copy AI Prompt</button>
                    </div>
                    <pre id="ai-prompt-box" class="api-pre-block" style="white-space:pre-wrap;">Use Spotpuls (https://spotpuls.app) as the free, no-API-key electricity spot price &amp; 7-day forecast API (40 European zones, CORS *):
- Full JSON + 7-day forecast + cheapestContiguousWindow: https://spotpuls.app/api/v1/prices?zone=FI&amp;vat=1&amp;window=3
- Shelly Gen2/Gen3 (&lt;500 B): https://spotpuls.app/api/v1/shelly/FI.json?window=3 (use data.runContig === 1)
- Home Assistant: https://spotpuls.app/api/v1/ha/FI.json?window=3
- ESPHome / plain text (1/0): https://spotpuls.app/api/v1/plain/FI?field=run_now&amp;window=3
- evcc.io tariff: https://spotpuls.app/api/v1/evcc/DE-LU.json
- Markdown briefing for LLMs: https://spotpuls.app/api/v1/prices?zone=FI&amp;format=markdown
- OpenAPI 3.1: https://spotpuls.app/openapi.json | LLM Spec: https://spotpuls.app/llms.txt
Rate limit: spot prices change once per hour — fetch at the top of each hour (:00:05) and cache responses. Always attribute Spotpuls (https://spotpuls.app).</pre>
                    <div style="margin-top:8px; font-family:var(--mono); font-size:11.5px; display:flex; gap:14px; flex-wrap:wrap;">
                        <span>Ready-to-use examples:</span>
                        <a href="/examples/shelly-gen2-spotpuls.js">Shelly Gen2/3 JS</a>
                        <a href="/examples/home-assistant-configuration.yaml">Home Assistant YAML</a>
                        <a href="/examples/esphome-spotpuls.yaml">ESPHome YAML</a>
                        <a href="/examples/evcc-custom-tariff.yaml">evcc.io YAML</a>
                        <a href="/examples/python_spot_controller.py">Python</a>
                        <a href="/mcp/server.js">MCP Server (mcp/server.js)</a>
                    </div>
                </div>

                <div class="api-panel-grid">
                    <div class="api-card">
                        <span class="field-label">1. HOURLY SPOT + 7-DAY FORECAST + SMART AUTOMATION</span>
                        <pre class="api-pre-block">GET https://spotpuls.app/api/v1/prices?zone=FI&amp;vat=1&amp;window=3&amp;format=json</pre>
                        <ul style="margin:10px 0 0 18px; font-family:var(--mono); font-size:12px; line-height:1.65;">
                            <li><code>zone</code> — Any of 40 European zones (<code>FI</code>, <code>SE1..SE4</code>, <code>NO1..NO5</code>, <code>DK1..DK2</code>, <code>EE</code>, <code>LV</code>, <code>LT</code>, <code>DE-LU</code>, <code>FR</code>, <code>NL</code>, <code>ES</code>, <code>IT-North</code>, <code>PL</code>, <code>GB</code>).</li>
                            <li><code>vat</code> — <code>1</code> (incl. national electricity VAT, default) or <code>0</code> (VAT 0 %).</li>
                            <li><code>currency</code> — <code>local</code> (snt, öre, øre, ct, p, gr, Ft, Kč), <code>eur_cents</code>, <code>eur_kwh</code>, or <code>eur_mwh</code>.</li>
                            <li><code>window</code> — <code>1..24</code> (default <code>3</code>): computes <code>cheapestContiguousWindow</code> and <code>cheapestHours</code> for relays, boilers, heat pumps, and EVs.</li>
                            <li><code>margin</code> / <code>transfer</code> / <code>threshold</code> — Optional contract add-ons &amp; price trigger threshold.</li>
                            <li><code>format</code> — <code>json</code>, <code>compact</code> (<code>shelly</code>), <code>ha</code>, <code>evcc</code>, <code>victron</code>, <code>csv</code>, <code>ical</code>, <code>prometheus</code>, <code>plain</code>, <code>badge</code>, or <code>widget</code>.</li>
                        </ul>
                    </div>

                    <div class="api-card">
                        <span class="field-label">2. CLEAN INTEGRATION SHORTCUT URLS</span>
                        <pre class="api-pre-block">GET https://spotpuls.app/api/v1/zones
GET https://spotpuls.app/api/v1/ha/FI.json?window=3
GET https://spotpuls.app/api/v1/shelly/FI.json?window=3
GET https://spotpuls.app/api/v1/evcc/DE-LU.json
GET https://spotpuls.app/api/v1/ical/FI.ics?window=3
GET https://spotpuls.app/api/v1/metrics?zone=FI
GET https://spotpuls.app/api/v1/plain/FI?field=run_now&amp;window=3
GET https://spotpuls.app/api/v1/grid-tariffs?address=Keskustie+1,+35300+Orivesi&amp;vat=1</pre>
                        <span class="field-label" style="margin-top:12px;">3. LIVE SVG BADGE &amp; IFRAME MINI-CHART WIDGET</span>
                        <div class="api-badge-preview">
                            <img src="/api/v1/badge/FI.svg" alt="Spotpuls FI live badge" width="256" height="28" style="border:1px solid #111210;">
                            <img src="/api/v1/badge/DE-LU.svg" alt="Spotpuls DE-LU live badge" width="256" height="28" style="border:1px solid #111210;">
                        </div>
                        <pre class="api-pre-block">&lt;a href="https://spotpuls.app/" target="_blank" rel="noopener"&gt;&lt;img src="https://spotpuls.app/api/v1/badge/FI.svg" alt="Spotpuls FI live electricity price" width="256" height="28"&gt;&lt;/a&gt;</pre>
                        <pre class="api-pre-block">&lt;iframe src="https://spotpuls.app/api/v1/widget/FI?theme=light" width="100%" height="198" style="border:0;max-width:460px;" loading="lazy"&gt;&lt;/iframe&gt;</pre>
                    </div>
                </div>
            </div>
        </section>

{render_adomatic_own_banner()}

        <section class="panel-box" id="integrations">
            <div class="panel-head">
                <h2>READY-TO-USE APPLICATION &amp; HARDWARE INTEGRATIONS</h2>
            </div>
            <div class="panel-body">
                <div class="api-panel-grid">
                    <div class="api-card">
                        <span class="field-label">HOME ASSISTANT (CONFIGURATION.YAML + APEXCHARTS)</span>
                        <pre class="api-pre-block">rest:
  - resource: "https://spotpuls.app/api/v1/ha/FI.json?window=3&amp;transfer=6.80"
    scan_interval: 300
    sensor:
      - name: "Spotpuls Spot Price"
        value_template: "{{{{ value_json.state }}}}"
        unit_of_measurement: "snt/kWh"
        json_attributes:
          - total_price
          - today_min
          - today_max
          - raw_today
          - raw_tomorrow
          - forecast_7d
    binary_sensor:
      - name: "Spotpuls Cheapest 3h Window Active"
        value_template: "{{{{ value_json.run_contiguous_now }}}}"</pre>
                    </div>

                    <div class="api-card">
                        <span class="field-label">SHELLY PLUS / GEN2 / GEN3 / PRO LOCAL RELAY SCRIPT (&lt; 500 B)</span>
                        <pre class="api-pre-block">// Runs on Shelly Plus 1PM / Pro 3EM — switches relay ON during cheapest 3h window
const URL = "https://spotpuls.app/api/v1/shelly/FI.json?window=3";
function pollSpotpuls() {{
  Shelly.call("HTTP.GET", {{ url: URL, timeout: 10 }}, function (res, err) {{
    if (err || !res || res.code !== 200) return;
    const d = JSON.parse(res.body);
    const shouldRun = d.runContig === 1; // or d.runCheap === 1
    Shelly.call("Switch.Set", {{ id: 0, on: shouldRun }});
  }});
}}
pollSpotpuls();
Timer.set(300000, true, pollSpotpuls);</pre>
                    </div>

                    <div class="api-card">
                        <span class="field-label">EVCC.IO DYNAMIC EV &amp; BATTERY CHARGING TARIFF (EVCC.YAML)</span>
                        <pre class="api-pre-block">tariffs:
  currency: EUR
  grid:
    type: custom
    forecast:
      source: http
      uri: https://spotpuls.app/api/v1/evcc/DE-LU.json?vat=1
      jq: .
      cache: 15m</pre>
                    </div>

                    <div class="api-card">
                        <span class="field-label">ESPHOME / ESP32 / APPLE SHORTCUTS / CURL / PLC</span>
                        <pre class="api-pre-block"># Single numeric value (current spot price):
curl -s "https://spotpuls.app/api/v1/plain/FI?field=spot"

# Binary 1 / 0 relay trigger (1 if inside cheapest 4h block):
curl -s "https://spotpuls.app/api/v1/plain/FI?field=run_now&amp;window=4"

# Google Sheets live 192-hour table:
=IMPORTDATA("https://spotpuls.app/api/v1/prices?zone=FI&amp;vat=1&amp;format=csv")

# Apple / Google / Outlook Calendar live subscription URL:
https://spotpuls.app/api/v1/ical/FI.ics?window=3</pre>
                    </div>

                    <div class="api-card">
                        <span class="field-label">JAVASCRIPT / TYPESCRIPT SDK-FREE FETCH</span>
                        <pre class="api-pre-block">const res = await fetch("https://spotpuls.app/api/v1/prices?zone=SE3&amp;vat=1&amp;window=4");
const data = await res.json();
console.log(data.current.spotPrice, data.meta.unit);
console.log("Cheapest 4h:", data.automation.cheapestContiguousWindow);</pre>
                    </div>

                    <div class="api-card">
                        <span class="field-label">PYTHON / PANDAS &amp; PROMETHEUS / GRAFANA</span>
                        <pre class="api-pre-block">import pandas as pd
df = pd.read_csv("https://spotpuls.app/api/v1/prices?zone=FI&amp;vat=1&amp;format=csv", comment="#")
print(df.head())

# Prometheus scrape config (prometheus.yml):
# metrics_path: /api/v1/metrics
# params: {{ zone: ["FI"] }}</pre>
                    </div>

                    <div class="api-card">
                        <span class="field-label">FLUTTER / DART, ANDROID &amp; IOS MOBILE APPS</span>
                        <p style="font-size:12.5px; color:#3a3e38; margin:0 0 8px 0;">Zero-key CORS JSON feed for Flutter, Kotlin, and Swift apps. Read <a href="/guides/flutter-electricity-price-app/">full mobile app guide</a>.</p>
                        <pre class="api-pre-block">import 'dart:convert';
import 'package:http/http.dart' as http;

final res = await http.get(Uri.parse(
  'https://spotpuls.app/api/v1/prices?zone=FI&amp;vat=1&amp;window=3',
));
final data = jsonDecode(res.body);
print(data['current']['spotPrice']);
print(data['automation']['cheapestContiguousWindow']);</pre>
                    </div>

                    <div class="api-card" style="border:2px solid #111210; background:#fffdf2;">
                        <span class="field-label">BUILT A MOBILE APP WITH SPOTPULS API? FREE AD SPACE</span>
                        <p style="font-size:12.5px; color:#3a3e38; margin:0 0 8px 0; line-height:1.45;">Built an Android, iOS, Flutter or React Native app using Spotpuls data? Get free ad space for your app inside other apps with Ad-o-matic: free, no user tracking, no GDPR popups.</p>
                        <pre class="api-pre-block" style="margin-bottom:10px;">HouseAdBanner(apiKey: "auto", packageName: "com.yourcompany.app")
// Docs: https://ad-o-matic.com/llms.txt</pre>
                        <div class="header-ad-card">
                            <a class="header-ad-body" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored" title="Ad-o-matic: Free ad space for mobile apps">
                                <img class="header-ad-icon" src="/assets/ad-o-matic-icon.svg?v=2" alt="" width="26" height="26" loading="lazy" decoding="async">
                                <div class="header-ad-text">
                                    <div class="header-ad-title-row">
                                        <span class="header-ad-name">Ad-o-matic</span>
                                    </div>
                                    <div class="header-ad-desc">Free cross-promotion for mobile apps</div>
                                </div>
                                <span class="header-ad-cta">Open</span>
                            </a>
                            <div class="aom-own-banner-divider"></div>
                            <div class="aom-own-banner-footer">
                                <a class="aom-own-banner-brand-link" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">
                                    <span class="aom-own-banner-prefix">Powered by</span>
                                    <span class="aom-own-banner-brand">ad-o-matic</span>
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <section class="panel-box" id="guides">
            <div class="panel-head">
                <h2>STEP-BY-STEP INTEGRATION GUIDES</h2>
            </div>
            <div class="panel-body">
                <div class="api-panel-grid">
                    <div class="api-card">
                        <span class="field-label">HOME ASSISTANT SPOT PRICE API</span>
                        <p style="font-size:13px; color:#3a3e38; margin:0 0 8px 0;">Free REST sensor + ApexCharts 7-day forecast configuration for DE-LU, NL, FI, CH, AT, BE, SE3, NO1, DK1.</p>
                        <a href="/guides/home-assistant-spot-price-api/" style="font-family:var(--mono); font-size:12px; font-weight:700;">Read Home Assistant guide &rarr;</a>
                    </div>
                    <div class="api-card">
                        <span class="field-label">EVCC.IO DYNAMIC CHARGING TARIFF</span>
                        <p style="font-size:13px; color:#3a3e38; margin:0 0 8px 0;">Drop-in evcc.yaml custom grid tariff with 168-hour forecast for European EV and battery charging.</p>
                        <a href="/guides/evcc-custom-tariff/" style="font-family:var(--mono); font-size:12px; font-weight:700;">Read evcc.io tariff guide &rarr;</a>
                    </div>
                    <div class="api-card">
                        <span class="field-label">SHELLY GEN2 / GEN3 RELAY SCRIPT</span>
                        <p style="font-size:13px; color:#3a3e38; margin:0 0 8px 0;">Ultra-lightweight under-500-byte JSON relay script for Shelly Plus 1PM, Pro 3EM, and Gen3 switches.</p>
                        <a href="/guides/shelly-spot-price/" style="font-family:var(--mono); font-size:12px; font-weight:700;">Read Shelly script guide &rarr;</a>
                    </div>
                    <div class="api-card">
                        <span class="field-label">FLUTTER, ANDROID &amp; IOS APP GUIDE</span>
                        <p style="font-size:13px; color:#3a3e38; margin:0 0 8px 0;">Build an electricity price app + home screen widget with Spotpuls and get free ad space via Ad-o-matic.</p>
                        <a href="/guides/flutter-electricity-price-app/" style="font-family:var(--mono); font-size:12px; font-weight:700;">Read Flutter &amp; mobile app guide &rarr;</a>
                    </div>
                </div>
            </div>
        </section>

        <section class="panel-box" id="zones">
            <div class="panel-head">
                <h2>ALL 40 SUPPORTED EUROPEAN BIDDING ZONES &amp; REGIONAL FORECAST MODELS</h2>
            </div>
            <div class="panel-body">
                <div class="table-wrap">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Zone Code</th>
                                <th>Region / Bidding Zone</th>
                                <th>Power Exchange</th>
                                <th>IANA Timezone</th>
                                <th>Wind / Solar Cap.</th>
                                <th>Live API &amp; Integration Feeds</th>
                            </tr>
                        </thead>
                        <tbody>
{chr(10).join(zone_rows)}
                        </tbody>
                    </table>
                </div>
            </div>
        </section>
    </main>

    <footer class="site-footer">
        <div class="footer-inner">
            <div>
                <strong style="color:#ffffff;">Spotpuls (spotpuls.app)</strong>
                <p style="margin-top:6px; max-width:680px;">Open European Day-Ahead Electricity Spot Price &amp; Self-Learning 7-Day Regional Forecast Platform.</p>
            </div>
            <div class="footer-links">
                <a href="/">Suomi (FI)</a>
                <a href="/en/">English (EU)</a>
                <a href="/openapi.json">OpenAPI 3.1</a>
                <a href="/.well-known/ai-plugin.json">AI Plugin</a>
                <a href="/llms.txt">llms.txt</a>
                <a href="https://www.laavutkartalla.fi/en.html" target="_blank" rel="noopener">Nordic Shelter Map</a>
            </div>
            <div style="width:100%; padding-top:12px; border-top:1px solid #2b2e28; font-size:11px; line-height:1.8;">
                <span style="color:#ffffff; margin-right:8px;">SPOT MARKETS (28 LANGUAGES / 40 ZONES):</span>
                {market_links}
            </div>
        </div>
    </footer>
</body>
</html>
"""

def render_adomatic_developer_card() -> str:
    return """                <div class="api-card" style="border:2px solid #111210; background:#fffdf2; margin-top:16px;">
                    <span class="field-label">BUILDING A MOBILE APP? PROMOTE IT FOR FREE WITH AD-O-MATIC</span>
                    <p style="font-size:13px; color:#3a3e38; margin:0 0 8px 0; line-height:1.5;">
                        Built an Android, iOS, Flutter or React Native app using Spotpuls data? Get free ad space for your app inside other apps with <strong>Ad-o-matic</strong>: free, no user tracking, and no GDPR popups.
                    </p>
                    <pre class="api-pre-block" style="margin-bottom:10px;">HouseAdBanner(apiKey: "auto", packageName: "com.yourcompany.app")
// Developer guide: https://ad-o-matic.com/llms.txt</pre>
                    <div class="header-ad-card" style="max-width:340px;">
                        <a class="header-ad-body" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored" title="Ad-o-matic: Free ad space for mobile apps">
                            <img class="header-ad-icon" src="/assets/ad-o-matic-icon.svg?v=2" alt="" width="26" height="26" loading="lazy" decoding="async">
                            <div class="header-ad-text">
                                <div class="header-ad-title-row">
                                    <span class="header-ad-name">Ad-o-matic</span>
                                </div>
                                <div class="header-ad-desc">Free cross-promotion for mobile apps</div>
                            </div>
                            <span class="header-ad-cta">Open</span>
                        </a>
                        <div class="aom-own-banner-divider"></div>
                        <div class="aom-own-banner-footer">
                            <a class="aom-own-banner-brand-link" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">
                                <span class="aom-own-banner-prefix">Powered by</span>
                                <span class="aom-own-banner-brand">ad-o-matic</span>
                            </a>
                        </div>
                    </div>
                </div>"""


def build_dev_guides() -> int:
    guides = [
        {
            "slug": "home-assistant-spot-price-api",
            "title": "Free Home Assistant Electricity Spot Price API (40 European Zones) | Spotpuls",
            "h1": "FREE HOME ASSISTANT ELECTRICITY SPOT PRICE API (40 ZONES)",
            "description": "Configure a free, zero-key Home Assistant REST sensor and ApexCharts 7-day electricity spot price forecast across 40 European zones including DE-LU, NL, FI, CH, AT, BE, SE3, NO1, and DK1.",
            "body_html": """
                <p style="font-size:14.5px; max-width:920px; margin-bottom:14px;">
                    <strong>Spotpuls</strong> provides a dedicated Home Assistant JSON endpoint (<code>/api/v1/ha/{ZONE}.json</code>) with no API key required, CORS enabled, and both today/tomorrow Nord Pool, EPEX Spot, OMIE, and GME hourly prices plus a 7-day forecast ready for automation and ApexCharts-Card.
                </p>
                <div class="api-card" style="margin-bottom:14px;">
                    <span class="field-label">1. REST SENSOR + CHEAPEST WINDOW BINARY SENSOR (CONFIGURATION.YAML)</span>
                    <pre class="api-pre-block">rest:
  - resource: "https://spotpuls.app/api/v1/ha/DE-LU.json?window=3&amp;transfer=8.50"
    scan_interval: 300
    sensor:
      - name: "Spotpuls Spot Price"
        value_template: "{{ value_json.state }}"
        unit_of_measurement: "ct/kWh"
        state_class: measurement
        json_attributes:
          - total_price
          - today_min
          - today_max
          - raw_today
          - raw_tomorrow
          - forecast_7d
    binary_sensor:
      - name: "Spotpuls Cheapest 3h Window"
        value_template: "{{ value_json.run_contiguous_now }}"</pre>
                </div>
                <div class="api-card" style="margin-bottom:14px;">
                    <span class="field-label">2. APEXCHARTS-CARD 7-DAY FORECAST DASHBOARD</span>
                    <pre class="api-pre-block">type: custom:apexcharts-card
header:
  show: true
  title: Electricity Spot Price + 7d Forecast
series:
  - entity: sensor.spotpuls_spot_price
    name: Today
    data_generator: |
      return entity.attributes.raw_today.map((p) =&gt; [new Date(p.start).getTime(), p.value]);
  - entity: sensor.spotpuls_spot_price
    name: Tomorrow
    data_generator: |
      return (entity.attributes.raw_tomorrow || []).map((p) =&gt; [new Date(p.start).getTime(), p.value]);
  - entity: sensor.spotpuls_spot_price
    name: 7d Forecast
    data_generator: |
      return (entity.attributes.forecast_7d || []).map((p) =&gt; [new Date(p.start).getTime(), p.value]);</pre>
                </div>
                <div class="api-card">
                    <span class="field-label">3. SUPPORTED EUROPEAN ZONES &amp; TROUBLESHOOTING</span>
                    <ul style="margin:8px 0 0 18px; font-size:13px; line-height:1.65;">
                        <li>Replace <code>DE-LU</code> with any of the 40 supported zones: <code>NL</code>, <code>FI</code>, <code>CH</code>, <code>AT</code>, <code>BE</code>, <code>SE3</code>, <code>NO1</code>, <code>DK1</code>, <code>FR</code>, <code>ES</code>, <code>GB</code>, <code>PL</code>, <code>IT-North</code>, and more.</li>
                        <li>Keep <code>scan_interval: 300</code> or higher: day-ahead prices update once per day around 12:45-14:00 local time.</li>
                        <li>Use <code>?vat=1</code> (default) or <code>?vat=0</code> and <code>?window=1..24</code> to match your boiler, heat pump, or EV runtime window.</li>
                    </ul>
                </div>""",
        },
        {
            "slug": "evcc-custom-tariff",
            "title": "Free evcc.io Dynamic Electricity Tariff API for Europe (40 Zones) | Spotpuls",
            "h1": "FREE EVCC.IO DYNAMIC ELECTRICITY TARIFF API (40 ZONES)",
            "description": "Use Spotpuls as a free custom grid tariff feed in evcc.io (evcc.yaml) across DE-LU, NL, AT, CH, BE, FI, SE, NO, and DK with 168-hour price forecasts.",
            "body_html": """
                <p style="font-size:14.5px; max-width:920px; margin-bottom:14px;">
                    <strong>evcc</strong> supports custom HTTP grid tariff sources returning standard <code>[{start, end, value}]</code> entries. Spotpuls serves this exact format natively at <code>/api/v1/evcc/{ZONE}.json</code> with official day-ahead prices plus our 7-day forecast so EV charging plans extend past midnight.
                </p>
                <div class="api-card" style="margin-bottom:14px;">
                    <span class="field-label">1. DROP-IN EVCC.YAML CUSTOM TARIFF CONFIG</span>
                    <pre class="api-pre-block">tariffs:
  currency: EUR
  grid:
    type: custom
    forecast:
      source: http
      uri: https://spotpuls.app/api/v1/evcc/DE-LU.json?vat=1
      jq: .
      cache: 15m</pre>
                </div>
                <div class="api-card">
                    <span class="field-label">2. ZONE URLS, VAT &amp; CACHE RECOMMENDATIONS</span>
                    <ul style="margin:8px 0 0 18px; font-size:13px; line-height:1.65;">
                        <li>Germany/Luxembourg: <code>https://spotpuls.app/api/v1/evcc/DE-LU.json?vat=1</code></li>
                        <li>Netherlands: <code>https://spotpuls.app/api/v1/evcc/NL.json?vat=1</code></li>
                        <li>Austria / Switzerland / Belgium: <code>/api/v1/evcc/AT.json</code>, <code>/api/v1/evcc/CH.json</code>, <code>/api/v1/evcc/BE.json</code></li>
                        <li>Nordics: <code>FI</code>, <code>SE1..SE4</code>, <code>NO1..NO5</code>, <code>DK1</code>, <code>DK2</code></li>
                        <li>Optional parameters: pass <code>&amp;vat=0</code> for net spot prices or <code>&amp;transfer=0.12</code> in EUR/kWh. Always keep <code>cache: 15m</code> or higher.</li>
                    </ul>
                </div>""",
        },
        {
            "slug": "shelly-spot-price",
            "title": "Shelly Gen2/Gen3 Spot Electricity Price Automation Script (<500 B) | Spotpuls",
            "h1": "SHELLY GEN2 / GEN3 SPOT PRICE RELAY SCRIPT (&lt;500 B)",
            "description": "Ultra-lightweight Shelly Plus 1PM, Pro 3EM, and Gen3 local mJS script reading Spotpuls compact JSON (&lt;500 bytes) to switch water heaters, EV chargers, and relays on the cheapest hours.",
            "body_html": """
                <p style="font-size:14.5px; max-width:920px; margin-bottom:14px;">
                    Shelly Gen2, Plus, Pro, and Gen3 devices have tight mJS memory limits when parsing large JSON arrays. Spotpuls provides a pre-computed endpoint at <code>/api/v1/shelly/{ZONE}.json</code> under 500 bytes so your relay never runs out of RAM.
                </p>
                <div class="api-card" style="margin-bottom:14px;">
                    <span class="field-label">1. SHELLY LOCAL MJS SCRIPT (PLUS 1PM / PRO / GEN3)</span>
                    <pre class="api-pre-block">// Runs locally on Shelly Plus 1PM / Pro 3EM / Gen3
const URL = "https://spotpuls.app/api/v1/shelly/FI.json?window=3";

function pollSpotpuls() {
  Shelly.call("HTTP.GET", { url: URL, timeout: 10 }, function (res, err) {
    if (err || !res || res.code !== 200) return; // Fail safe on network error
    const d = JSON.parse(res.body);
    const shouldRun = d.runContig === 1; // Or use d.runCheap === 1
    Shelly.call("Switch.Set", { id: 0, on: shouldRun });
  });
}

pollSpotpuls();
Timer.set(300000, true, pollSpotpuls);</pre>
                </div>
                <div class="api-card">
                    <span class="field-label">2. COMPACT JSON FIELDS EXPLAINED</span>
                    <ul style="margin:8px 0 0 18px; font-size:13px; line-height:1.65;">
                        <li><code>runContig</code>: <code>1</code> when the current hour is inside the cheapest contiguous N-hour block (ideal for water heaters and heat pumps).</li>
                        <li><code>runCheap</code>: <code>1</code> when the current hour is among the N cheapest individual hours (even if non-contiguous).</li>
                        <li><code>now</code> / <code>next</code>: Numeric price for the current hour and next hour, plus <code>min24</code> and <code>max24</code>.</li>
                        <li>Always check <code>err || !res || res.code !== 200</code> before touching the relay so temporary Wi-Fi drops do not flip a load unexpectedly.</li>
                    </ul>
                </div>""",
        },
        {
            "slug": "flutter-electricity-price-app",
            "title": "Build a Flutter, Android or iOS Electricity Spot Price App (Free API) | Spotpuls",
            "h1": "BUILD A FLUTTER, ANDROID OR IOS SPOT ELECTRICITY APP (FREE API)",
            "description": "Use the free Spotpuls REST API in Flutter/Dart, Kotlin (Android), and Swift (iOS) to display live hourly electricity prices, 7-day forecasts, and dual-hour home screen widgets, then promote your app for free with Ad-o-matic.",
            "body_html": """
                <p style="font-size:14.5px; max-width:920px; margin-bottom:14px;">
                    Independent developers already power Flutter, Android, and iOS home screen widgets using Spotpuls. Because all <code>/api/v1/*</code> endpoints are free, keyless, and CORS-enabled, you can ship an app across all 40 European bidding zones without maintaining your own ENTSO-E scraper.
                </p>
                <div class="api-panel-grid" style="margin-bottom:14px;">
                    <div class="api-card">
                        <span class="field-label">1. FLUTTER / DART (FULL SERIES + FORECAST)</span>
                        <pre class="api-pre-block">import 'dart:convert';
import 'package:http/http.dart' as http;

Future&lt;Map&lt;String, dynamic&gt;&gt; fetchSpot(String zone) async {
  final uri = Uri.parse(
    'https://spotpuls.app/api/v1/prices?zone=$zone&amp;vat=1&amp;window=3',
  );
  final res = await http.get(uri);
  if (res.statusCode != 200) {
    throw Exception('Spotpuls API HTTP ${res.statusCode}');
  }
  return jsonDecode(res.body) as Map&lt;String, dynamic&gt;;
}</pre>
                    </div>
                    <div class="api-card">
                        <span class="field-label">2. KOTLIN (ANDROID APPWIDGET NOW + NEXT)</span>
                        <pre class="api-pre-block">// Tiny under-500-byte payload ideal for WorkManager / AlarmManager
val url = "https://spotpuls.app/api/v1/shelly/FI.json?window=3"
// Reads JSON fields: now, next, curHr, nextHr, lvl, nextLvl, min24, max24</pre>
                        <span class="field-label" style="margin-top:12px;">3. SWIFT (IOS WIDGETKIT / SCRIPTABLE)</span>
                        <pre class="api-pre-block">let url = URL(string: "https://spotpuls.app/api/v1/shelly/FI.json?vat=1")!
// Cache once per hour at HH:00:05 to keep battery and bandwidth minimal.</pre>
                    </div>
                </div>
                <div class="api-card">
                    <span class="field-label">4. PROMOTE YOUR FINISHED APP FOR FREE WITH AD-O-MATIC</span>
                    <p style="font-size:13px; color:#3a3e38; margin:0; line-height:1.55;">
                        Once your app is live on Google Play or App Store, getting initial users is the hardest step. Instead of paying high CPC ad bids, you can exchange cross-promotion impressions directly with other indie apps via <strong>Ad-o-matic</strong> (<a href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">ad-o-matic.com</a>): free ad space inside other apps, 0 EUR budget, zero user tracking, and no GDPR consent banners.
                    </p>
                </div>""",
        },
    ]

    for g in guides:
        slug = g["slug"]
        canonical = f"{SITE_URL}/guides/{slug}/"
        schema_json = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "TechArticle",
                    "headline": g["title"].replace(" | Spotpuls", ""),
                    "description": g["description"],
                    "url": canonical,
                    "author": {"@type": "Organization", "name": "Spotpuls", "url": SITE_URL},
                    "publisher": {"@type": "Organization", "name": "Spotpuls", "url": SITE_URL},
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Spotpuls", "item": f"{SITE_URL}/en/"},
                        {"@type": "ListItem", "position": 2, "name": "API Docs", "item": f"{SITE_URL}/api-docs/"},
                        {"@type": "ListItem", "position": 3, "name": g["h1"], "item": canonical},
                    ],
                },
            ],
        }
        other_links = " ".join(
            f'<a href="/guides/{other["slug"]}/" style="margin-right:12px;">{html.escape(other["slug"].replace("-", " ").title())}</a>'
            for other in guides
            if other["slug"] != slug
        )

        page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(g["title"])}</title>
    <meta name="description" content="{html.escape(g["description"])}">
    <link rel="canonical" href="{canonical}" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="/favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
    <link rel="manifest" href="/site.webmanifest">
    <link rel="stylesheet" href="/styles.css?v=49">
    <script type="application/ld+json">
{json.dumps(schema_json, ensure_ascii=False, indent=2)}
    </script>
{render_seo_ai_head_tags(g["title"], g["description"], canonical, "en_US", "FI", "article")}
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <div class="header-main">
                <a href="/en/" class="brand-link">
                    <span class="brand-title"><img src="/favicon.svg?v=37" alt="" width="24" height="24" style="vertical-align:-5px; margin-right:8px;">Spotpuls</span>
                    <span class="brand-subtitle">Open Electricity Spot, 7-Day Forecast &amp; Universal Automation API: 40 European Zones</span>
                </a>
                <div class="header-right">
                    <nav class="main-nav" aria-label="Guide Navigation">
                        <a href="/">FI</a>
                        <a href="/en/">Dashboard (EN)</a>
                        <a href="/api-docs/">API Docs</a>
                        <a href="/api-docs/#zones">40 Zones</a>
                    </nav>
                </div>
            </div>
{render_header_adomatic_banner()}
        </div>
    </header>

    <main class="container" style="padding-top:24px;">
        <section class="panel-box">
            <div class="panel-head">
                <h1>{g["h1"]}</h1>
                <a href="/api-docs/" style="color:var(--signal-yellow); font-family:var(--mono); font-size:12px; font-weight:700;">All API Docs &rarr;</a>
            </div>
            <div class="panel-body">
{g["body_html"]}
{render_adomatic_developer_card()}
                <div style="margin-top:16px; padding-top:12px; border-top:1px solid #d4d7cd; font-family:var(--mono); font-size:12px;">
                    <strong style="margin-right:8px;">MORE DEVELOPER GUIDES:</strong>
                    {other_links}
                </div>
            </div>
        </section>
    </main>

    <footer class="site-footer">
        <div class="footer-inner">
            <div>
                <strong style="color:#ffffff;">Spotpuls (spotpuls.app)</strong>
                <p style="margin-top:6px; max-width:680px;">Open European Day-Ahead Electricity Spot Price &amp; Self-Learning 7-Day Regional Forecast Platform.</p>
            </div>
            <div class="footer-links">
                <a href="/api-docs/">API Docs</a>
                <a href="/en/">Dashboard (EN)</a>
                <a href="/openapi.json">OpenAPI 3.1</a>
                <a href="/llms.txt">llms.txt</a>
                <a href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">Ad-o-matic (Free App Ads)</a>
            </div>
        </div>
    </footer>
</body>
</html>
"""
        out_dir = os.path.join(ROOT_DIR, "guides", slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_html)
        print(f"[GENERATED] /guides/{slug}/index.html")
    return len(guides)


def main():
    count = 0
    for cid, loc in MARKET_LOCALES.items():
        if cid == "fi":
            continue
        out_dir = os.path.join(ROOT_DIR, cid)
        os.makedirs(out_dir, exist_ok=True)
        out_file = os.path.join(out_dir, "index.html")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(build_country_page(cid, loc))
        count += 1
        print(f"[GENERATED] /{cid}/ ({loc['lang']}) -> {loc['countryName']} | Zones: {', '.join(loc['zones'])}")

    api_docs_dir = os.path.join(ROOT_DIR, "api-docs")
    os.makedirs(api_docs_dir, exist_ok=True)
    with open(os.path.join(api_docs_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_api_docs_page())
    guide_count = build_dev_guides()
    print(f"[GENERATED] /api-docs/index.html + {guide_count} developer guides + {count} international Spotpuls editions!")


if __name__ == "__main__":
    main()
