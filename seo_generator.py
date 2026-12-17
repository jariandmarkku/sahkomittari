# -*- coding: utf-8 -*-
"""
Ohjelmallinen SEO- ja sivustogeneraattori: Spotpuls (https://spotpuls.app) — 40 Euroopan sähköpörssialuetta, oppiva 7 vrk ennustemalli, postinumeropohjainen siirtohintalaskuri ja avoin REST API.
"""

import html
import json
import os
import re
import sys
from datetime import datetime, timezone

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dso_data import (
    DSO_COMPANIES,
    MUNICIPALITIES,
    ELECTRICITY_TAX_INCL_VAT,
    export_dso_js,
)
from global_markets_config import (
    SITE_URL,
    MARKET_LOCALES,
    render_hreflang_tags,
    render_language_options_html,
    render_zone_options_html,
    render_open_api_section_html,
    build_market_schema_graph,
    render_seo_ai_head_tags,
)

SITE_NAME = "Spotpuls — Pörssisähkö, 7 vrk Ennuste & Siirtohintalaskuri"


def slugify(text: str) -> str:
    s = (text or "").lower().strip()
    s = s.replace("ä", "a").replace("ö", "o").replace("å", "a")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "index"


def fmt_c(val: float) -> str:
    return f"{val:.2f}".replace(".", ",")


def render_header(prefix: str = "", transfer_val: float | None = None) -> str:
    zone_opts = render_zone_options_html("fi")
    lang_opts = render_language_options_html("fi")
    transfer_txt = f"{fmt_c(transfer_val)} snt/kWh" if transfer_val is not None else "— snt/kWh"
    return f"""    <div class="telemetry-bar">
        <div class="telemetry-inner">
            <div class="telemetry-items">
                <span class="telemetry-item"><span class="telemetry-status-dot"></span>MARKKINA-ALUE: <strong>FI (NORD POOL)</strong></span>
                <span class="telemetry-item">SPOT NYT: <strong id="tel-spot">— snt/kWh</strong></span>
                <span class="telemetry-item">SIIRTO + VERO: <strong id="tel-transfer">{transfer_txt}</strong></span>
                <span class="telemetry-item">TUULIVOIMA: <strong id="tel-wind">— MW</strong></span>
            </div>
            <div>AIKAVYÖHYKE: EUROPE/HELSINKI (ALV 25,5 %)</div>
        </div>
    </div>
    <header class="site-header">
        <div class="header-inner">
            <div class="header-main">
                <a href="{prefix}index.html" class="brand-link">
                    <span class="brand-title"><img src="{prefix}favicon.svg?v=37" alt="" width="24" height="24" style="vertical-align:-5px; margin-right:8px;">Spotpuls</span>
                    <span class="brand-subtitle">Pörssisähkön spot-hinta, itseoppiva 7 vrk ennuste ja siirtohinta postinumerolla</span>
                </a>
                <div class="header-right">
                    <nav class="main-nav" aria-label="Päävalikko">
                        <a href="{prefix}index.html">Spot-kaavio</a>
                        <a href="{prefix}index.html#tuntitaulukko">Tuntitaulukko</a>
                        <a href="{prefix}index.html#siirtohintalaskuri">Siirtohintalaskuri</a>
                        <a href="{prefix}index.html#optimoija">Kuorman ajoitus</a>
                        <a href="{prefix}index.html#avoin-api">Avoin API</a>
                        <a href="{prefix}verkkoyhtiot/index.html">Verkkoyhtiöt</a>
                    </nav>
                    <div class="header-market-controls">
                        <select id="zone-select" class="header-select" aria-label="Hinta-alue">
                            {zone_opts}
                        </select>
                        <select id="lang-select" class="header-select" aria-label="Maa / Kieli">
                            {lang_opts}
                        </select>
                    </div>
                </div>
            </div>
{render_header_adomatic_banner(prefix)}
        </div>
    </header>"""


def render_header_adomatic_banner(prefix: str = "") -> str:
    return f"""            <aside class="header-ad-slot" aria-label="Mainos: Ad-o-matic">
                <div class="header-ad-card" data-aom-slot="inhouse">
                    <a class="header-ad-body sp-inhouse-fb-link" href="https://ad-o-matic.com/fi/" target="_blank" rel="noopener sponsored" title="Ad-o-matic">
                        <img class="header-ad-icon" src="https://ad-o-matic.com/icon-192.png?v=2" alt="Ad-o-matic" width="38" height="38" decoding="async">
                        <div class="header-ad-text">
                            <div class="header-ad-title-row"><span class="header-ad-name sp-inhouse-fb-title">Ad-o-matic</span></div>
                            <div class="header-ad-desc sp-inhouse-fb-desc">Ilmainen ristiinmainonta mobiilisovelluksille ja verkkosivuille</div>
                        </div>
                        <span class="header-ad-cta">Avaa</span>
                    </a>
                    <div class="aom-own-banner-divider"></div>
                    <div class="aom-own-banner-footer">
                        <a class="aom-own-banner-brand-link" href="https://ad-o-matic.com/" target="_blank" rel="noopener sponsored">
                            <span class="aom-own-banner-prefix">Powered by </span><span class="aom-own-banner-brand">ad-o-matic</span>
                        </a>
                    </div>
                </div>
                <script async src="https://ad-o-matic.com/ad-widget.js?v=10" data-api-key="aom_inhouse_spotpuls" data-app-id="app.spotpuls.web" data-inhouse="1" data-banner-size="468x60" data-rotate-seconds="25" data-theme="dark" data-lang="fi"></script>
                <script>(function(){{if(window.__spInhouseFb)return;window.__spInhouseFb=1;var items=[{{href:'https://ad-o-matic.com/fi/',title:'Ad-o-matic',desc:'Ilmainen ristiinmainonta mobiilisovelluksille ilman seurantaa'}},{{href:'https://ad-o-matic.com/fi/#genesis-members',title:'Ad-o-matic · Genesis-ryhmä',desc:'Avoinna vain 50 ensimmäiselle sovellukselle: pysyvä kruunu'}},{{href:'https://ad-o-matic.com/fi/#websites',title:'Ad-o-matic · Verkkosivuille',desc:'Ilmainen banneri verkkosivullesi tekoälyagentilla ilman lomakkeita'}}];var i=0;setInterval(function(){{if(document.visibilityState==='hidden')return;var s=document.querySelector('[data-aom-slot="inhouse"]');if(!s||s.getAttribute('data-aom-hydrated')==='1')return;i=(i+1)%items.length;var a=s.querySelector('.sp-inhouse-fb-link'),t=s.querySelector('.sp-inhouse-fb-title'),d=s.querySelector('.sp-inhouse-fb-desc');if(!a||!t||!d)return;a.href=items[i].href;a.title=items[i].title;t.textContent=items[i].title;d.textContent=items[i].desc;}},12000);}})();</script>
            </aside>"""


def render_adomatic_own_banner(prefix: str = "") -> str:
    return f"""            <aside class="aom-own-banner-slot" aria-label="Mainos: Ad-o-matic">
                <div class="aom-own-banner-inner">
                    <div class="aom-own-banner-meta">
                        <p class="aom-own-banner-copy"><strong>Teitkö mobiilisovelluksen?</strong> Saat ilmaista mainostilaa sovelluksellesi muissa sovelluksissa ilman seurantaa.</p>
                    </div>
                    <div class="aom-own-banner-card">
                        <a class="header-ad-body" href="https://ad-o-matic.com/fi/" target="_blank" rel="noopener sponsored" title="Ad-o-matic">
                            <img class="header-ad-icon" src="https://ad-o-matic.com/icon-192.png?v=2" alt="Ad-o-matic" width="38" height="38" loading="lazy" decoding="async">
                            <div class="header-ad-text">
                                <div class="header-ad-title-row"><span class="header-ad-name">Ad-o-matic</span></div>
                                <div class="header-ad-desc">Ilmainen ristiinmainonta sovelluksille ja verkkosivuille</div>
                            </div>
                            <span class="header-ad-cta">Avaa</span>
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


def render_footer(prefix: str = "") -> str:
    market_links = " ".join(
        f'<a href="{loc["path"]}" style="margin-right:10px;">{html.escape(loc["languageLabel"])}</a>'
        for loc in MARKET_LOCALES.values()
    )
    return f"""    <footer class="site-footer">
        <div class="footer-inner">
            <div>
                <strong style="color:#ffffff;">Spotpuls (spotpuls.app)</strong>
                <p style="margin-top:6px; max-width:580px;">
                    Reaaliaikainen pörssisähkön spot-hinta, itseoppiva aluekohtainen 7 vrk tuntiennuste (40 Euroopan tarjousaluetta), 33 suomalaisen jakeluverkkoyhtiön siirtohintalaskuri sekä avoin REST API.
                </p>
            </div>
            <div class="footer-links">
                <a href="{prefix}index.html">Etusivu</a>
                <a href="{prefix}api-docs/index.html">Avoin REST API</a>
                <a href="{prefix}verkkoyhtiot/index.html">Sähköverkkoyhtiöt</a>
                <a href="{prefix}paikkakunnat/index.html">Kunnat &amp; Postinumerot</a>
                <a href="{prefix}oppaat/porssisahko-ennuste-7-vrk-tuulivoima-ja-lampotila.html">Ennustemalli</a>
                <a href="{prefix}oppaat/sahkon-siirtohinta-postinumerolla-kaikki-verkkoyhtiot.html">Siirtohinnat</a>
                <a href="{prefix}oppaat/yleissiirto-yosiirto-vai-kausisiirto-vertailu.html">Siirtotuotteiden vertailu</a>
                <a href="https://www.laavutkartalla.fi/" target="_blank" rel="noopener">Laavut kartalla</a>
            </div>
            <div style="width:100%; padding-top:12px; border-top:1px solid #2b2e28; font-size:11px; line-height:1.8;">
                <span style="color:#ffffff; margin-right:8px;">SPOT-MARKKINAT (28 KIELTÄ / 40 ALUETTA):</span>
                {market_links}
            </div>
        </div>
    </footer>"""


def render_static_24h_placeholder_rows(general_fixed: float = 6.90, night_fixed: float = 5.78) -> str:
    rows = []
    for hr in range(24):
        h1 = f"{hr:02d}:00"
        h2 = f"{(hr + 1) % 24:02d}:00"
        is_night = hr < 7 or hr >= 22
        period_lbl = "Yöaika (klo 22–07)" if is_night else "Päiväaika (klo 07–22)"
        fixed_txt = f"{fmt_c(general_fixed)} snt/kWh (yösiirto {fmt_c(night_fixed)}) + spot" if is_night else f"{fmt_c(general_fixed)} snt/kWh + spot"
        rows.append(
            f"<tr><td>{h1} - {h2}</td><td>Nord Pool FI (live)</td><td>7 vrk malli</td><td>{fixed_txt}</td><td>{period_lbl}</td></tr>"
        )
    return "\n                                ".join(rows)


def render_interactive_dashboard_block(
    prefix: str,
    h1_text: str,
    lead_text: str,
    default_postal: str = "00100",
    general_fixed: float = 6.90,
    night_fixed: float = 5.78,
    priority_section_html: str = "",
) -> str:
    placeholder_rows = render_static_24h_placeholder_rows(general_fixed, night_fixed)
    return f"""        <div class="first-screen-stage">
            <section class="hero-chart-box">
                <div class="page-h1-strip">
                    <h1 class="page-h1">{html.escape(h1_text)}</h1>
                </div>
                <div id="first-screen-summary-strip" class="first-screen-summary-strip" aria-live="polite"></div>
                <div id="day-tabs" class="day-tabs"></div>

                <div class="panel-body" style="padding:10px 14px; border-bottom:var(--border-heavy);">
                    <div id="chart-readout-strip" class="chart-readout-strip" style="margin-bottom:8px;">
                        Vie hiiri tuntipylvään päälle nähdäksesi tunnin hinnan ja todennäköisen vaihteluvälin.
                    </div>

                    <div class="chart-legend" style="padding-top:4px;">
                        <span class="legend-item"><span class="legend-swatch" style="background:#009e3d;"></span> Edullinen (&lt; 3 snt/kWh)</span>
                        <span class="legend-item"><span class="legend-swatch" style="background:#0038ff;"></span> Normaali (3–8 snt/kWh)</span>
                        <span class="legend-item"><span class="legend-swatch" style="background:#ff3b00;"></span> Korkea (&gt; 8 snt/kWh)</span>
                        <span class="legend-item"><span class="legend-swatch" style="background:#ffd000;"></span> Ennusteen vaihteluväli (min–max snt/kWh)</span>
                        <span id="chart-view-title" style="font-family:var(--mono); font-size:11.5px; font-weight:700; text-transform:uppercase; margin-left:auto;">Pörssisähkön tuntihinta ja 7 vrk ennuste</span>
                    </div>
                </div>

                <div class="svg-chart-wrapper">
                    <button type="button" id="chart-prev-day" class="chart-edge-arrow chart-edge-prev" aria-label="Edellinen päivä">
                        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="square" stroke-linejoin="miter"><polyline points="15 18 9 12 15 6"></polyline></svg>
                    </button>
                    <div id="chart-floating-tooltip" class="chart-floating-tooltip" aria-live="polite"></div>
                    <div id="price-chart" class="svg-chart-container" style="border:none; padding:12px 8px 6px;">
                        Ladataan pörssisähkökaaviota...
                    </div>
                    <button type="button" id="chart-next-day" class="chart-edge-arrow chart-edge-next" aria-label="Seuraava päivä">
                        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="square" stroke-linejoin="miter"><polyline points="9 18 15 12 9 6"></polyline></svg>
                    </button>
                </div>

                <div class="scroll-down-bar" style="margin-top:0; border:none; border-top:var(--border-heavy);">
                    <span>Vieritä alas: tuntikohtainen hintataulukko, postinumeron siirtohintalaskuri, kuorman ajoitus ja avoin REST API</span>
                    <div class="scroll-down-links">
                        <a href="#tuntitaulukko">Tuntitaulukko</a>
                        <a href="#siirtohintalaskuri">Siirtohintalaskuri</a>
                        <a href="#optimoija">Kuorman ajoitus (36 h)</a>
                        <a href="#avoin-api">Avoin API</a>
                    </div>
                </div>
            </section>
        </div>

        <div class="below-fold-section">
{priority_section_html}
            <section class="panel-box" id="tuntitaulukko">
                <div class="panel-head">
                    <h2>Tuntikohtainen hinta-arvio ja todennäköinen vaihteluväli</h2>
                </div>
                <div class="panel-body">
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Kellonaika</th>
                                    <th>Pörssisähkö (arvio / hinta)</th>
                                    <th>Todennäköinen vaihteluväli</th>
                                    <th>Kokonaishinta siirtoineen</th>
                                    <th>Tuulivoima ja lämpötila</th>
                                </tr>
                            </thead>
                            <tbody id="hourly-table-body">
                                {placeholder_rows}
                            </tbody>
                        </table>
                    </div>
                </div>
            </section>

            <section class="instrument-strip" id="siirtohintalaskuri">
                <div class="instrument-strip-top">
                    <h2 id="transfer-calc-heading">{html.escape(h1_text)}</h2>
                    <p id="transfer-calc-lead">{html.escape(lead_text)}</p>
                </div>

                <div class="control-matrix">
                    <form id="postal-search-form" class="control-cell" onsubmit="return false;">
                        <label for="postal-input" class="field-label">Postinumero tai kunta</label>
                        <div class="postal-input-group">
                            <input type="text" id="postal-input" class="input-control" value="" placeholder="Syötä postinumero, esim. 00100, 33100...">
                            <button type="submit" class="btn-primary">Aseta</button>
                        </div>
                    </form>

                    <div class="control-cell">
                        <span class="field-label">Verkkoyhtiön siirtotariffi</span>
                        <div class="seg-group">
                            <button type="button" class="seg-btn active" data-tariff-btn="general">Yleissiirto</button>
                            <button type="button" class="seg-btn" data-tariff-btn="time">Yösiirto (07–22 / 22–07)</button>
                            <button type="button" class="seg-btn" data-tariff-btn="season">Kausisiirto</button>
                        </div>
                    </div>

                    <div class="control-cell">
                        <label for="margin-input" class="field-label">Myyjän marginaali (snt/kWh)</label>
                        <input type="number" id="margin-input" class="input-control" step="0.01" min="0" max="3" value="0.45">
                    </div>

                    <div class="control-cell">
                        <label for="vat-select" class="field-label">Arvonlisäverokanta</label>
                        <select id="vat-select" class="select-control">
                            <option value="1" selected>Sis. ALV 25,5 %</option>
                            <option value="0">Veroton (ALV 0 %)</option>
                        </select>
                    </div>
                </div>

                <div id="detected-dso-banner" class="detected-dso-banner">
                    Haetaan postinumeron jakeluverkkoyhtiötä...
                </div>
            </section>

            <div class="desk-grid">
                <section class="panel-box">
                    <div class="panel-head">
                        <h2>PISTORASIAHINNAN ERITTELY NYT</h2>
                    </div>
                    <div class="panel-body" id="receipt-ledger-body">
                        Lasketaan tuntihintaa...
                    </div>
                </section>

                <section class="panel-box" id="optimoija">
                    <div class="panel-head">
                        <h2>KUORMAN AJOITUSLASKURI (36 H)</h2>
                    </div>
                    <div class="panel-body">
                        <p style="font-size:12.5px; color:var(--ink-secondary); margin-bottom:10px;">
                            Etsii edullisimman yhtäjaksoisen käyttöajan yhdistämällä pörssisähkön spot-hinnan ja kello 22:00 alkavan edullisemman yösiirron.
                        </p>
                        <div class="preset-pills">
                            <button type="button" class="preset-pill" data-preset-kw="11" data-preset-hrs="4">Sähköauto 11 kW (4 h)</button>
                            <button type="button" class="preset-pill" data-preset-kw="3.6" data-preset-hrs="6">Hybridi 3,6 kW (6 h)</button>
                            <button type="button" class="preset-pill" data-preset-kw="3" data-preset-hrs="3">Varaaja 3 kW (3 h)</button>
                            <button type="button" class="preset-pill" data-preset-kw="8" data-preset-hrs="1">Kiuas 8 kW (1 h)</button>
                            <button type="button" class="preset-pill" data-preset-kw="2" data-preset-hrs="2">Pesukone 2 kW (2 h)</button>
                        </div>

                        <div class="opt-controls-row">
                            <div style="flex:1; min-width:180px;">
                                <span class="field-label">Käyttöjakson kesto</span>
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
                                <label for="appliance-kw-input" class="field-label">Teho (kW)</label>
                                <input type="number" id="appliance-kw-input" class="input-control" step="0.1" min="0.1" max="50" value="11">
                            </div>
                        </div>

                        <div id="cheapest-window-result"></div>
                    </div>
                </section>
            </div>

            <section class="panel-box" id="vuosivertailu">
                <div class="panel-head">
                    <h2>SIIRTOSOPIMUKSEN VALINTALASKURI: YLEISSIIRTO, YÖSIIRTO VAI KAUSISIIRTO POSTINUMEROLLESI</h2>
                </div>
                <div class="panel-body">
                    <div class="opt-controls-row">
                        <div style="width:240px;">
                            <label for="annual-kwh-input" class="field-label">Vuosikulutus (kWh / vuosi)</label>
                            <input type="number" id="annual-kwh-input" class="input-control" step="500" min="1000" max="60000" value="12000">
                        </div>
                        <div style="flex:1; min-width:240px;">
                            <label for="night-share-input" class="field-label">Yöajan (klo 22–07) osuus kulutuksesta: <span id="night-share-label">55 %</span></label>
                            <input type="range" id="night-share-input" style="width:100%; margin-top:8px;" min="10" max="90" step="5" value="55">
                        </div>
                    </div>
                    <div id="annual-comparison-result" class="comp-grid"></div>
                </div>
            </section>

            <section class="panel-box" id="local-dso-info-panel">
                <div class="panel-head">
                    <h2 id="local-dso-info-heading">SÄHKÖNSIIRTO JA PAIKALLINEN JAKELUVERKKOYHTIÖ</h2>
                </div>
                <div class="panel-body" id="local-dso-info-body">
                    <p>
                        Kun syötät käyttöpaikan postinumeron tai paikkakunnan yllä olevaan siirtohintalaskuriin, ohjelma hakee automaattisesti alueesi ensisijaisen jakeluverkkoyhtiön sekä voimassa olevat yleissiirron, yösiirron ja sähköveron tiedot.
                    </p>
                </div>
            </section>

{render_adomatic_own_banner(prefix)}

{render_open_api_section_html("fi", prefix=prefix)}
        </div>"""


def build_index_page() -> str:
    dso_rows = []
    for comp in sorted(DSO_COMPANIES.values(), key=lambda x: x["general_c_kwh"]):
        slug = slugify(comp["short_name"])
        total_with_tax = comp["general_c_kwh"] + ELECTRICITY_TAX_INCL_VAT
        dso_rows.append(
            f"""                        <tr>
                            <td><a href="verkkoyhtiot/{slug}.html"><strong>{html.escape(comp["name"])}</strong></a><br><span class="muted-range">{html.escape(comp["region_desc"])}</span></td>
                            <td><strong>{fmt_c(comp["general_c_kwh"])} snt/kWh</strong></td>
                            <td>{fmt_c(comp["day_c_kwh"])} / {fmt_c(comp["night_c_kwh"])} snt/kWh</td>
                            <td>{fmt_c(comp["general_base_eur"])} €/kk</td>
                            <td><strong>{fmt_c(total_with_tax)} snt/kWh</strong> + spot</td>
                        </tr>"""
        )

    faq_items = [
        (
            "Mikä on pörssisähkön hinta tänään ja milloin huomisen hinnat julkaistaan?",
            "Spotpuls näyttää Suomen (FI) ja 39 muun Euroopan hinta-alueen viralliset Nord Pool -tuntihinnat reaaliajassa sekä arvonlisäverollisena (25,5 %) että verottomana. Seuraavan vuorokauden vahvistetut tuntihinnat julkaistaan päivittäin noin klo 13.45–14.00 Suomen aikaa, ja ne päivittyvät kaavioon välittömästi julkaisun jälkeen.",
        ),
        (
            "Miten Spotpulsin 7 vuorokauden pörssisähköennuste lasketaan?",
            "Spotpuls (spotpuls.app) laskee jokaiselle 40 Euroopan sähköpörssialueelle oman aluekohtaisen 7 vrk (168 h) tuntiennusteen käyttäen Log-Merit + Hist-GBDT -mallia, 100 m tuulennopeuksia, aurinkosäteilyä, lämpötilaa ja itseoppivaa NLMS-jäännösvirhekorjausta (mukaan lukien negatiiviset spot-hinnat ja min–max-vaihteluväli).",
        ),
        (
            "Miten postinumero vaikuttaa pörssisähkön kokonaishintaan?",
            "Suomessa paikallinen jakeluverkkoyhtiö määräytyy käyttöpaikan postinumeron mukaan. Todellinen pistorasiahinta on pörssisähkön spot-hinta + myyjän marginaali + paikallisen sähköverkkoyhtiön siirtomaksu + sähkövero (2,83 snt/kWh sis. ALV 25,5 %). Spotpuls kattaa 33 sähköverkkoyhtiötä ja 158 kuntaa.",
        ),
        (
            "Milloin sähköauto kannattaa ladata tai lämminvesivaraaja lämmittää?",
            "Kuorman ajoituslaskuri (36 h) etsii edullisimman yhtäjaksoisen N tunnin jakson huomioiden sekä pörssisähkön spot-hinnan että klo 22.00 jälkeen alkavan edullisemman yösiirron ja kausisiirron. Näin vältyt maksamasta kallista päiväsiirtoa halvan illan spot-tunnin aikana.",
        ),
        (
            "Voiko pörssisähkön spot-hinnat ja 7 vrk ennusteen hakea ilmaisella API:lla?",
            "Kyllä. Spotpuls tarjoaa avoimen, ilmaisen ja CORS-tuetun REST API -rajapinnan osoitteessa https://spotpuls.app/api/v1/prices?zone=FI ilman API-avainta. Tuettuja muotoja ovat JSON, Home Assistant, Shelly, EVCC, Victron, CSV, iCal, Prometheus, Markdown ja upotettava SVG-hintamerkki.",
        ),
        (
            "Onko Spotpulsista ilmaista pörssisähkö-sovellusta ja aloitusnäytön widgettiä?",
            "Kyllä. Spotpuls toimii ilmaisena puhelinsovelluksena (PWA) Android- ja iPhone-puhelimissa suoraan selaimesta. Yläpalkin Sovellus & Widget -painikkeesta saat myös iPhone Scriptable -widgetin ja Android-aloitusnäytön widgetin, jotka näyttävät tämän ja seuraavan tunnin pörssisähkön hinnan.",
        ),
    ]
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
    full_schema = build_market_schema_graph("fi", extra_entities=[faq_entity])
    hreflang_html = render_hreflang_tags()
    idx_title = "Pörssisähkö nyt ja huomenna: Hinta, 7 vrk & App | Spotpuls"
    idx_desc = "Pörssisähkön hinta nyt, tänään ja huomenna snt/kWh sekä 7 vrk ennuste. Ilmainen puhelinsovellus ja widget, siirtohintalaskuri postinumerolla ja avoin API."
    seo_ai_tags = render_seo_ai_head_tags(idx_title, idx_desc, f"{SITE_URL}/", "fi_FI", "FI")

    dashboard_html = render_interactive_dashboard_block(
        prefix="",
        h1_text="Pörssisähkön hinta tänään, 7 vrk ennuste ja siirtohintalaskuri (FI)",
        lead_text="Syötä postinumerosi laskeaksesi sähkön todellisen pistorasiahinnan (Spot + paikallinen jakeluverkko + sähkövero 2,83 snt/kWh) sekä tuulivoima- ja lämpötilahistoriasta opitun 7 vuorokauden tuntiennusteen.",
        default_postal="00100",
    )

    return f"""<!DOCTYPE html>
<html lang="fi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script>
    /* Kielen automaattivalinta: ohjaa vain etusivun ensikäynnillä käyttäjän selainkielen mukaan (ei hakukonebotteja, ei käyttäjän aiemmin valitsemaa kieltä) */
    (function () {{
        try {{
            var p = location.pathname;
            if (p !== '/' && p !== '/index.html') return;
            if (navigator.webdriver || /bot|crawl|spider|slurp|lighthouse|headless|pagespeed|facebookexternalhit|preview|inspect/i.test(navigator.userAgent || '')) return;
            var pref = null;
            try {{ pref = localStorage.getItem('ps_lang_pref'); }} catch (e) {{}}
            if (pref) {{
                if (pref !== '/' && pref.charAt(0) === '/' && pref.length < 8) location.replace(pref + location.search + location.hash);
                return;
            }}
            var MAP = {{
                'fi': '/', 'en': '/en/', 'en-gb': '/gb/', 'en-ie': '/ie/', 'sv': '/se/', 'nb': '/no/', 'nn': '/no/', 'no': '/no/',
                'da': '/dk/', 'et': '/ee/', 'lv': '/lv/', 'lt': '/lt/', 'de': '/de/', 'de-at': '/at/', 'de-ch': '/ch/', 'de-li': '/ch/',
                'nl': '/nl/', 'nl-be': '/be/', 'fr-be': '/be/', 'fr': '/fr/', 'es': '/es/', 'pt': '/pt/', 'it': '/it/', 'pl': '/pl/',
                'cs': '/cz/', 'sk': '/sk/', 'hu': '/hu/', 'ro': '/ro/', 'bg': '/bg/', 'sl': '/si/', 'hr': '/hr/', 'el': '/gr/'
            }};
            var langs = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || 'en'];
            var target = null;
            for (var i = 0; i < langs.length && target === null; i++) {{
                var l = String(langs[i] || '').toLowerCase();
                var t = MAP[l];
                if (t === undefined) t = MAP[l.split('-')[0]];
                if (t !== undefined) target = t;
            }}
            if (target === null) target = '/en/';
            if (target !== '/') location.replace(target + location.search + location.hash);
        }} catch (e) {{}}
    }})();
    </script>
    <title>{html.escape(idx_title)}</title>
    <meta name="description" content="{html.escape(idx_desc)}">
    <meta name="geo.region" content="FI">
    <meta name="content-language" content="fi-FI">
    <link rel="canonical" href="{SITE_URL}/" />
{hreflang_html}
    <link rel="icon" type="image/svg+xml" href="favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
    <link rel="manifest" href="site.webmanifest">
    <link rel="stylesheet" href="styles.css?v=52">
    <script type="application/ld+json">
{json.dumps(full_schema, ensure_ascii=False, indent=2)}
    </script>
{seo_ai_tags}
</head>
<body>
{render_header("")}

    <main class="container">
{dashboard_html}

        <section class="panel-box">
            <div class="panel-head">
                <h2>SUOMEN SÄHKÖVERKKOYHTIÖIDEN SIIRTOHINNAT 2026 (EDULLISIMMASTA KALLEIMPAAN)</h2>
            </div>
            <div class="panel-body">
                <div class="table-wrap">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Sähköverkkoyhtiö ja toiminta-alue</th>
                                <th>Yleissiirto</th>
                                <th>Yösiirto (Päivä / Yö)</th>
                                <th>Perusmaksu (3x25A)</th>
                                <th>Siirto + Sähkövero yht.</th>
                            </tr>
                        </thead>
                        <tbody>
{chr(10).join(dso_rows)}
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

        <section class="panel-box">
            <div class="panel-head">
                <h2>MENETELMÄOPPAAT JA TAUSTA-ANALYYSI</h2>
            </div>
            <div class="panel-body">
                <div class="directory-grid">
                    <a href="oppaat/porssisahko-ennuste-7-vrk-tuulivoima-ja-lampotila.html" class="dir-pill">
                        <span>Miten 7 vrk pörssisähköennuste toimii?</span>
                    </a>
                    <a href="oppaat/sahkon-siirtohinta-postinumerolla-kaikki-verkkoyhtiot.html" class="dir-pill">
                        <span>Sähkön siirtohinta postinumerolla</span>
                    </a>
                    <a href="oppaat/yleissiirto-yosiirto-vai-kausisiirto-vertailu.html" class="dir-pill">
                        <span>Yleissiirto, yösiirto vai kausisiirto?</span>
                    </a>
                    <a href="oppaat/sahkoauton-lataus-ja-lamminvesivaraaja-porssisahkolla.html" class="dir-pill">
                        <span>Sähköauton ja varaajan optimointi</span>
                    </a>
                </div>
            </div>
        </section>

        <section class="panel-box" id="faq">
            <div class="panel-head">
                <h2>USEIN KYSYTYT KYSYMYKSET PÖRSSISÄHKÖSTÄ (UKK / FAQ)</h2>
            </div>
            <div class="panel-body">
{faq_html_items}
            </div>
        </section>
    </main>

{render_footer("")}
    <script src="dso_data.js"></script>
    <script src="ml_weights.js"></script>
    <script src="nordpool_models.js"></script>
    <script src="app.js?v=50"></script>
</body>
</html>
"""


def render_tariff_table_rows(comp: dict) -> str:
    return f"""                            <tr>
                                <td><strong>Yleissiirto (verkkopalvelumaksu)</strong></td>
                                <td>{fmt_c(comp['general_c_kwh'])} snt/kWh</td>
                                <td>{fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh</td>
                                <td><strong>{fmt_c(comp['general_c_kwh'] + ELECTRICITY_TAX_INCL_VAT)} snt/kWh</strong></td>
                                <td>{fmt_c(comp['general_base_eur'])} €/kk</td>
                            </tr>
                            <tr>
                                <td><strong>Yösiirto — Päivä (klo 07–22)</strong></td>
                                <td>{fmt_c(comp['day_c_kwh'])} snt/kWh</td>
                                <td>{fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh</td>
                                <td><strong>{fmt_c(comp['day_c_kwh'] + ELECTRICITY_TAX_INCL_VAT)} snt/kWh</strong></td>
                                <td>{fmt_c(comp['time_base_eur'])} €/kk</td>
                            </tr>
                            <tr>
                                <td><strong>Yösiirto — Yö (klo 22–07)</strong></td>
                                <td>{fmt_c(comp['night_c_kwh'])} snt/kWh</td>
                                <td>{fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh</td>
                                <td><strong>{fmt_c(comp['night_c_kwh'] + ELECTRICITY_TAX_INCL_VAT)} snt/kWh</strong></td>
                                <td>{fmt_c(comp['time_base_eur'])} €/kk</td>
                            </tr>
                            <tr>
                                <td><strong>Kausisiirto — Talviarkipäivä</strong></td>
                                <td>{fmt_c(comp['winter_day_c_kwh'])} snt/kWh</td>
                                <td>{fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh</td>
                                <td><strong>{fmt_c(comp['winter_day_c_kwh'] + ELECTRICITY_TAX_INCL_VAT)} snt/kWh</strong></td>
                                <td>{fmt_c(comp['season_base_eur'])} €/kk</td>
                            </tr>
                            <tr>
                                <td><strong>Kausisiirto — Muu aika</strong></td>
                                <td>{fmt_c(comp['other_c_kwh'])} snt/kWh</td>
                                <td>{fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh</td>
                                <td><strong>{fmt_c(comp['other_c_kwh'] + ELECTRICITY_TAX_INCL_VAT)} snt/kWh</strong></td>
                                <td>{fmt_c(comp['season_base_eur'])} €/kk</td>
                            </tr>"""


def render_faq_and_schema(faq_items: list, breadcrumb_items: list, heading: str) -> tuple[str, str]:
    faq_html = "\n".join(
        f'''                    <details class="faq-item" open style="border-bottom:1px solid #d8d4c7; padding:10px 0;">
                        <summary style="font-weight:700; cursor:pointer; font-size:14px;">{html.escape(q)}</summary>
                        <p style="margin-top:6px; font-size:13.5px; color:#3a3e38; line-height:1.6;">{html.escape(a)}</p>
                    </details>'''
        for q, a in faq_items
    )
    section = f"""        <section class="panel-box" id="faq">
            <div class="panel-head">
                <h2>{html.escape(heading)}</h2>
            </div>
            <div class="panel-body">
{faq_html}
            </div>
        </section>"""
    schema_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": breadcrumb_items,
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faq_items
                ],
            },
        ],
    }
    return section, json.dumps(schema_obj, ensure_ascii=False)


def build_dso_page(comp: dict) -> str:
    slug = slugify(comp["short_name"])
    munis_in_dso = [
        m for m in MUNICIPALITIES if m["primary"] == comp["id"] or comp["id"] in (m.get("alt") or [])
    ]
    sample_postal = munis_in_dso[0]["postal"] if munis_in_dso else "00100"
    sample_city = munis_in_dso[0]["name"] if munis_in_dso else comp["region_desc"]
    total_fixed_gen = comp["general_c_kwh"] + ELECTRICITY_TAX_INCL_VAT
    total_fixed_night = comp["night_c_kwh"] + ELECTRICITY_TAX_INCL_VAT
    total_fixed_winter = comp["winter_day_c_kwh"] + ELECTRICITY_TAX_INCL_VAT

    muni_links = "".join(
        f'<a href="../paikkakunnat/{slugify(m["name"])}.html" class="dir-pill"><span>{html.escape(m["name"])} ({m["postal"]})</span><span class="dir-pill-sub">{m["postal_range"]}</span></a>'
        for m in munis_in_dso
    )

    t_cand = f"{comp['short_name']} siirtohinnasto 2026: {fmt_c(comp['general_c_kwh'])} snt/kWh + perusmaksu"
    if len(t_cand) > 62:
        t_cand = f"{comp['short_name']} siirtohinnasto 2026: {fmt_c(comp['general_c_kwh'])} snt/kWh"
    if len(t_cand) > 62:
        t_cand = f"{comp['short_name']} siirtohinta 2026 ({fmt_c(comp['general_c_kwh'])} snt)"
    page_title = t_cand

    d_cand = (
        f"{comp['name']} siirtohinta 2026: yleissiirto {fmt_c(comp['general_c_kwh'])} snt/kWh, "
        f"perusmaksu {fmt_c(comp['general_base_eur'])} €/kk, yösiirto {fmt_c(comp['night_c_kwh'])} snt/kWh. Laske kokonaishinta."
    )
    if len(d_cand) > 158:
        d_cand = (
            f"{comp['short_name']} siirtohinta 2026: yleissiirto {fmt_c(comp['general_c_kwh'])} snt/kWh, "
            f"perusmaksu {fmt_c(comp['general_base_eur'])} €/kk, yösiirto {fmt_c(comp['night_c_kwh'])} snt/kWh. Katso hinta."
        )
    page_desc = d_cand

    muni_names_preview = ", ".join(m["name"] for m in munis_in_dso[:8]) or comp["region_desc"]
    dso_faqs = [
        (
            f"Mikä on {comp['name']} siirtohinta ja verkkopalvelumaksu vuonna 2026?",
            f"Yhtiön {comp['name']} yleissiirron energiamaksu (verkkopalvelumaksu) on {fmt_c(comp['general_c_kwh'])} snt/kWh ja perusmaksu 3x25A liittymälle {fmt_c(comp['general_base_eur'])} €/kk (sis. ALV 25,5 %). Yhdessä sähköveron ({fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh) kanssa siirtomaksu on {fmt_c(total_fixed_gen)} snt/kWh.",
        ),
        (
            f"Paljonko on {comp['short_name']} yösiirto ja kausisiirron talviarkipäivä?",
            f"Yösiirrossa päiväsähkön siirtomaksu (klo 07–22) on {fmt_c(comp['day_c_kwh'])} snt/kWh ja yöhinta (klo 22–07) {fmt_c(comp['night_c_kwh'])} snt/kWh (perusmaksu {fmt_c(comp['time_base_eur'])} €/kk). Kausisiirrossa talviarkipäivän (1.11.–31.3. ma–la klo 07–22) siirtohinta on {fmt_c(comp['winter_day_c_kwh'])} snt/kWh (veron kanssa {fmt_c(total_fixed_winter)} snt/kWh) ja muun ajan {fmt_c(comp['other_c_kwh'])} snt/kWh.",
        ),
        (
            f"Mitkä kunnat kuuluvat yhtiön {comp['short_name']} jakeluverkkoon?",
            f"Jakeluverkkoyhtiö {comp['name']} palvelee alueella: {comp['region_desc']} (esimerkiksi {muni_names_preview}). Tarkista oma yhtiösi syöttämällä postinumero yllä olevaan laskuriin.",
        ),
        (
            f"Paljonko sähkövero ja siirtomaksu tekevät yhteensä pörssisähkön päälle?",
            f"Suomessa yleisen sähköveroluokan I sähkövero huoltovarmuusmaksuineen on {fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh (sis. ALV 25,5 %). Yhtiön {comp['short_name']} verkkopalvelumaksu huomioiden kiinteä lisä spot-hinnan päälle on yleissiirrossa {fmt_c(total_fixed_gen)} snt/kWh ja yösiirron yötunteina {fmt_c(total_fixed_night)} snt/kWh.",
        ),
    ]
    breadcrumbs = [
        {"@type": "ListItem", "position": 1, "name": "Spotpuls", "item": f"{SITE_URL}/"},
        {"@type": "ListItem", "position": 2, "name": "Sähköverkkoyhtiöt", "item": f"{SITE_URL}/verkkoyhtiot/index.html"},
        {"@type": "ListItem", "position": 3, "name": comp["name"], "item": f"{SITE_URL}/verkkoyhtiot/{slug}.html"},
    ]
    faq_section_html, schema_json = render_faq_and_schema(
        dso_faqs,
        breadcrumbs,
        f"USEIN KYSYTYT KYSYMYKSET: {comp['short_name'].upper()} SIIRTOHINNASTO",
    )

    dso_priority_html = f"""            <section class="panel-box" id="dso-hinnasto">
                <div class="panel-head">
                    <h2>{html.escape(comp['name']).upper()}: SIIRTOHINNASTO JA PERUSMAKSUT 2026 (SIS. ALV 25,5 %)</h2>
                </div>
                <div class="panel-body">
                    <p style="margin-bottom:12px; font-size:13.5px; color:#3a3e38;">
                        Toiminta-alue: {html.escape(comp['region_desc'])}. Yleissiirto on <strong>{fmt_c(comp['general_c_kwh'])} snt/kWh</strong> (perusmaksu {fmt_c(comp['general_base_eur'])} €/kk) ja yhdessä sähköveron ({fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh) kanssa kiinteä osuus pörssisähkön päälle on <strong>{fmt_c(total_fixed_gen)} snt/kWh</strong>.
                    </p>
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Siirtotuote</th>
                                    <th>Energiamaksu (snt/kWh)</th>
                                    <th>Sähkövero (luokka I)</th>
                                    <th>Siirto + vero yhteensä</th>
                                    <th>Perusmaksu (3x25A)</th>
                                </tr>
                            </thead>
                            <tbody>
{render_tariff_table_rows(comp)}
                            </tbody>
                        </table>
                    </div>
                </div>
            </section>"""

    dashboard_html = render_interactive_dashboard_block(
        prefix="../",
        h1_text=f"{comp['name']}: Siirtohinnasto 2026 ({fmt_c(comp['general_c_kwh'])} snt/kWh) ja pörssisähkö",
        lead_text=f"Toiminta-alue: {comp['region_desc']}. Hinnasto 2026: yleissiirto {fmt_c(comp['general_c_kwh'])} snt/kWh (perusmaksu {fmt_c(comp['general_base_eur'])} €/kk, veron kanssa {fmt_c(total_fixed_gen)} snt/kWh), yösiirto {fmt_c(comp['night_c_kwh'])} snt/kWh ja talviarkipäivä {fmt_c(comp['winter_day_c_kwh'])} snt/kWh.",
        default_postal=sample_postal,
        general_fixed=total_fixed_gen,
        night_fixed=total_fixed_night,
        priority_section_html=dso_priority_html,
    )

    return f"""<!DOCTYPE html>
<html lang="fi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(page_title)}</title>
    <meta name="description" content="{html.escape(page_desc)}">
    <link rel="canonical" href="{SITE_URL}/verkkoyhtiot/{slug}.html" />
    <meta name="geo.region" content="FI">
    <meta name="content-language" content="fi-FI">
    <link rel="icon" type="image/svg+xml" href="../favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="../favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">
    <link rel="manifest" href="../site.webmanifest">
    <link rel="stylesheet" href="../styles.css?v=52">
    {render_seo_ai_head_tags(page_title, page_desc, f"{SITE_URL}/verkkoyhtiot/{slug}.html", "fi_FI", "FI")}
    <script type="application/ld+json">
{schema_json}
    </script>
</head>
<body data-preset-dso="{comp['id']}" data-preset-postal="{sample_postal}" data-preset-city="{html.escape(sample_city)}">
{render_header("../", transfer_val=total_fixed_gen)}

    <main class="container">
{dashboard_html}

        <section class="panel-box">
            <div class="panel-head">
                <h2>PAIKKAKUNNAT JA POSTINUMEROALUEET: {html.escape(comp['short_name']).upper()}</h2>
            </div>
            <div class="panel-body">
                <div class="directory-grid">
                    {muni_links or '<p>Katso kaikki kunnat paikkakuntahakemistosta.</p>'}
                </div>
            </div>
        </section>

{faq_section_html}
    </main>

{render_footer("../")}
    <script src="../dso_data.js"></script>
    <script src="../ml_weights.js"></script>
    <script src="../nordpool_models.js"></script>
    <script src="../app.js?v=50"></script>
</body>
</html>
"""


def build_municipality_page(m: dict) -> str:
    mslug = slugify(m["name"])
    comp = DSO_COMPANIES[m["primary"]]
    comp_slug = slugify(comp["short_name"])
    display_muni = "Pedersöre (Pedersören kunta)" if m["name"] == "Pedersöre" else m["name"]
    alt_names = [DSO_COMPANIES[a]["name"] for a in (m.get("alt") or []) if a in DSO_COMPANIES]
    alt_sentence = (
        f" Kunnan reuna- tai haja-asutusalueilla verkosta vastaa osittain myös {', '.join(alt_names)}."
        if alt_names
        else ""
    )
    total_fixed = comp["general_c_kwh"] + ELECTRICITY_TAX_INCL_VAT
    total_fixed_night = comp["night_c_kwh"] + ELECTRICITY_TAX_INCL_VAT

    t_cand = f"Sähkösopimus & sähkön hinta {m['name']} 2026 ({fmt_c(comp['general_c_kwh'])} snt)"
    if len(t_cand) > 60:
        t_cand = f"Sähkösopimus & hinta {m['name']} 2026 ({fmt_c(comp['general_c_kwh'])} snt)"
    page_title = t_cand

    d_cand = (
        f"Sähkösopimus ja pörssisähkön hinta {m['name']} ({m['postal_range']}): "
        f"{comp['short_name']} siirto {fmt_c(comp['general_c_kwh'])} snt/kWh + vero. Katso tuntihinta ja 7 vrk ennuste."
    )
    if len(d_cand) > 158:
        d_cand = (
            f"Sähkösopimus ja sähkön hinta {m['name']}: {comp['short_name']} siirto {fmt_c(comp['general_c_kwh'])} snt/kWh + vero. "
            f"Katso pörssisähkön tuntihinta ja 7 vrk ennuste."
        )
    page_desc = d_cand

    muni_faqs = [
        (
            f"Mikä sähkösopimus ja sähkötarjous kannattaa valita paikkakunnalla {m['name']}?",
            f"Paikkakunnalla {display_muni} ({m['postal_range']}) voit kilpailuttaa sähkömyyjän vapaasti: pörssisähkösopimus (spot-hinta + n. 0,40–0,45 snt/kWh marginaali) on pitkällä aikavälillä yleensä kiinteää määräaikaista sähkötarjousta edullisempi, kun kulutusta ohjataan edullisimmille tunneille.",
        ),
        (
            f"Mikä on sähkön siirtohinta ja sähköverkkoyhtiö paikkakunnalla {m['name']} ({m['postal_range']})?",
            f"Paikkakunnalla {display_muni} ({m['region']}) ensisijainen jakeluverkkoyhtiö on {comp['name']}.{alt_sentence} Yleissiirron siirtomaksu on {fmt_c(comp['general_c_kwh'])} snt/kWh ja kuukausiperusmaksu (3x25A) {fmt_c(comp['general_base_eur'])} €/kk (sis. ALV 25,5 %).",
        ),
        (
            f"Kannattaako valita yleissiirto, yösiirto vai kausisiirto paikkakunnalla {m['name']}?",
            f"Alle 6 000 kWh vuosikulutuksessa {comp['short_name']} Yleissiirto on usein edullisin pienen perusmaksun vuoksi. Yli 10 000 kWh sähkölämmittäjälle tai sähköautoilijalle Yösiirto ({fmt_c(comp['night_c_kwh'])} snt/kWh klo 22–07) tai Kausisiirto tuo selvää säästöä.",
        ),
        (
            f"Miten pörssisähkön kokonaishinta muodostuu paikkakunnalla {m['name']}?",
            f"Sähkön todellinen pistorasiahinta paikkakunnalla {display_muni} on Nord Pool FI -spot-hinta + sähkömyyjän marginaali + {comp['short_name']} siirtomaksu + sähkövero ({fmt_c(ELECTRICITY_TAX_INCL_VAT)} snt/kWh sis. ALV 25,5 %). Kiinteä siirto + vero -osuus spot-hinnan päälle on yleissiirrossa {fmt_c(total_fixed)} snt/kWh ja yösiirron yötunteina {fmt_c(total_fixed_night)} snt/kWh.",
        ),
    ]
    breadcrumbs = [
        {"@type": "ListItem", "position": 1, "name": "Spotpuls", "item": f"{SITE_URL}/"},
        {"@type": "ListItem", "position": 2, "name": "Paikkakunnat", "item": f"{SITE_URL}/paikkakunnat/index.html"},
        {"@type": "ListItem", "position": 3, "name": m["name"], "item": f"{SITE_URL}/paikkakunnat/{mslug}.html"},
    ]
    faq_section_html, schema_json = render_faq_and_schema(
        muni_faqs,
        breadcrumbs,
        f"USEIN KYSYTYT KYSYMYKSET: SÄHKÖSOPIMUS, HINTA JA SIIRTO — {m['name'].upper()}",
    )

    muni_priority_html = f"""            <section class="panel-box" id="paikkakunta-hinnasto">
                <div class="panel-head">
                    <h2>PAIKALLINEN SÄHKÖVERKKOYHTIÖ {html.escape(m['name']).upper()}: {html.escape(comp['name']).upper()} (SIIRTOHINNASTO 2026)</h2>
                    <a href="../verkkoyhtiot/{comp_slug}.html" style="color:var(--signal-yellow); font-family:var(--mono); font-size:12px; font-weight:700; text-decoration:underline;">Katso koko yhtiösivu &rarr;</a>
                </div>
                <div class="panel-body">
                    <p style="margin-bottom:12px; font-size:13.5px; color:#3a3e38;">
                        Postinumeroalueella {html.escape(m['postal_range'])} ({html.escape(display_muni)}) jakeluverkosta vastaa <a href="../verkkoyhtiot/{comp_slug}.html"><strong>{html.escape(comp['name'])}</strong></a>.{html.escape(alt_sentence)} Kaikki taulukon siirtohinnat sisältävät arvonlisäveron 25,5 %.
                    </p>
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Siirtotuote</th>
                                    <th>Energiamaksu (snt/kWh)</th>
                                    <th>Sähkövero (luokka I)</th>
                                    <th>Siirto + vero yhteensä</th>
                                    <th>Perusmaksu (3x25A)</th>
                                </tr>
                            </thead>
                            <tbody>
{render_tariff_table_rows(comp)}
                            </tbody>
                        </table>
                    </div>
                </div>
            </section>

            <section class="panel-box">
                <div class="panel-head">
                    <h2>SÄHKÖSOPIMUS JA SÄHKÖTARJOUS {html.escape(m['name']).upper()}: PÖRSSISÄHKÖ VAI KIINTEÄ?</h2>
                </div>
                <div class="panel-body" style="font-size:13.5px; color:#3a3e38; line-height:1.65;">
                    <p style="margin-bottom:8px;">
                        Kun vertailet uutta <strong>sähkösopimusta</strong> tai <strong>sähkötarjousta</strong> alueella {html.escape(display_muni)} ({html.escape(m['postal_range'])}), sähkölasku koostuu aina kahdesta osasta: vapaasti kilpailutetusta sähköenergiasta (esim. pörssisähkö ~0,40-0,45 snt/kWh marginaalilla tai määräaikainen kiinteä sopimus) sekä paikallisen verkkoyhtiön ({html.escape(comp['name'])}) sähkönsiirrosta ({fmt_c(comp['general_c_kwh'])} snt/kWh yleissiirto tai {fmt_c(comp['night_c_kwh'])} snt/kWh yösiirto klo 22-07).
                    </p>
                    <p>
                        Käyttämällä yllä olevaa kaaviota ja alla olevaa laskuria näet heti, kuinka paljon pörssisähkön ja yösiirron avulla voit säästää paikkakunnalla {html.escape(m['name'])} verrattuna kiinteähintaiseen sähkötarjoukseen.
                    </p>
                </div>
            </section>"""

    dashboard_html = render_interactive_dashboard_block(
        prefix="../",
        h1_text=f"Sähkösopimus, pörssisähkö ja siirtohinta {display_muni} 2026 ({comp['short_name']})",
        lead_text=f"Kilpailuta sähkösopimus ja tarkista pörssisähkön kokonaishinta paikkakunnalla {display_muni} ({m['region']}). Jakeluverkkoyhtiö on {comp['name']}.{alt_sentence} Yleissiirron ja sähköveron kiinteä osuus on yhteensä {fmt_c(total_fixed)} snt/kWh pörssisähkön spot-hinnan päälle.",
        default_postal=m["postal"],
        general_fixed=total_fixed,
        night_fixed=total_fixed_night,
        priority_section_html=muni_priority_html,
    )

    return f"""<!DOCTYPE html>
<html lang="fi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(page_title)}</title>
    <meta name="description" content="{html.escape(page_desc)}">
    <link rel="canonical" href="{SITE_URL}/paikkakunnat/{mslug}.html" />
    <meta name="geo.region" content="FI">
    <meta name="content-language" content="fi-FI">
    <link rel="icon" type="image/svg+xml" href="../favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="../favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">
    <link rel="manifest" href="../site.webmanifest">
    <link rel="stylesheet" href="../styles.css?v=52">
{render_seo_ai_head_tags(page_title, page_desc, f"{SITE_URL}/paikkakunnat/{mslug}.html", "fi_FI", "FI")}
    <script type="application/ld+json">
{schema_json}
    </script>
</head>
<body data-preset-dso="{comp['id']}" data-preset-postal="{m['postal']}" data-preset-city="{html.escape(m['name'])}">
{render_header("../", transfer_val=total_fixed)}

    <main class="container">
{dashboard_html}

{faq_section_html}
    </main>

{render_footer("../")}
    <script src="../dso_data.js"></script>
    <script src="../ml_weights.js"></script>
    <script src="../nordpool_models.js"></script>
    <script src="../app.js?v=50"></script>
</body>
</html>
"""


def build_directory_page(title: str, lead: str, cards_html: str, canonical_path: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="fi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)} | Spotpuls</title>
    <meta name="description" content="{html.escape(lead)}">
    <link rel="canonical" href="{SITE_URL}/{canonical_path}" />
    <meta name="geo.region" content="FI">
    <meta name="content-language" content="fi-FI">
    <link rel="icon" type="image/svg+xml" href="../favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="../favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">
    <link rel="manifest" href="../site.webmanifest">
    <link rel="stylesheet" href="../styles.css?v=52">
{render_seo_ai_head_tags(f"{title} | Spotpuls", lead, f"{SITE_URL}/{canonical_path}", "fi_FI", "FI")}
</head>
<body>
{render_header("../")}
    <main class="container">
        <section class="panel-box">
            <div class="panel-head">
                <h1>{html.escape(title)}</h1>
            </div>
            <div class="panel-body">
                <p style="margin-bottom:14px; color:#4a4f4a;">{html.escape(lead)}</p>
                <div class="directory-grid">
                    {cards_html}
                </div>
            </div>
        </section>
{render_adomatic_own_banner("../")}
    </main>
{render_footer("../")}
</body>
</html>
"""


def build_guide_page(slug: str, title: str, meta_desc: str, body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="fi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)} | Spotpuls</title>
    <meta name="description" content="{html.escape(meta_desc)}">
    <link rel="canonical" href="{SITE_URL}/oppaat/{slug}.html" />
    <meta name="geo.region" content="FI">
    <meta name="content-language" content="fi-FI">
    <link rel="icon" type="image/svg+xml" href="../favicon.svg?v=37">
    <link rel="icon" type="image/x-icon" href="../favicon.ico">
    <link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">
    <link rel="manifest" href="../site.webmanifest">
    <link rel="stylesheet" href="../styles.css?v=52">
{render_seo_ai_head_tags(f"{title} | Spotpuls", meta_desc, f"{SITE_URL}/oppaat/{slug}.html", "fi_FI", "FI", og_type="article")}
    <script type="application/ld+json">
{json.dumps({"@context": "https://schema.org", "@graph": [{"@type": "Article", "headline": title, "description": meta_desc, "url": f"{SITE_URL}/oppaat/{slug}.html", "inLanguage": "fi-FI", "author": {"@type": "Organization", "name": "Spotpuls", "url": SITE_URL}, "publisher": {"@type": "Organization", "name": "Spotpuls", "url": SITE_URL}}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Spotpuls", "item": f"{SITE_URL}/"}, {"@type": "ListItem", "position": 2, "name": title, "item": f"{SITE_URL}/oppaat/{slug}.html"}]}]}, ensure_ascii=False)}
    </script>
</head>
<body>
{render_header("../")}
    <main class="container">
        <article class="panel-box">
            <div class="panel-head">
                <h1>{html.escape(title)}</h1>
            </div>
            <div class="panel-body" style="max-width:860px; font-size:15px; line-height:1.75;">
                <p style="font-weight:600; margin-bottom:16px;">{html.escape(meta_desc)}</p>
                {body_html}
                <div style="margin-top:24px; padding-top:16px; border-top:1px solid #cbc7ba;">
                    <a href="../index.html" class="btn-primary" style="display:inline-block; text-decoration:none;">Avaa pörssisähkö- ja siirtohintalaskuri</a>
                </div>
            </div>
        </article>
{render_adomatic_own_banner("../")}
    </main>
{render_footer("../")}
</body>
</html>
"""


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    export_dso_js(os.path.join(base_dir, "dso_data.js"))

    os.makedirs(os.path.join(base_dir, "verkkoyhtiot"), exist_ok=True)
    os.makedirs(os.path.join(base_dir, "paikkakunnat"), exist_ok=True)
    os.makedirs(os.path.join(base_dir, "oppaat"), exist_ok=True)

    urls = [f"{SITE_URL}/"]

    with open(os.path.join(base_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_index_page())

    dso_pills = []
    for comp in sorted(DSO_COMPANIES.values(), key=lambda x: x["name"]):
        cslug = slugify(comp["short_name"])
        out_path = os.path.join(base_dir, "verkkoyhtiot", f"{cslug}.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(build_dso_page(comp))
        urls.append(f"{SITE_URL}/verkkoyhtiot/{cslug}.html")
        dso_pills.append(
            f'<a href="{cslug}.html" class="dir-pill"><span>{html.escape(comp["short_name"])}</span><span class="dir-pill-sub">{fmt_c(comp["general_c_kwh"])} snt/kWh</span></a>'
        )

    with open(os.path.join(base_dir, "verkkoyhtiot", "index.html"), "w", encoding="utf-8") as f:
        f.write(
            build_directory_page(
                "Suomen sähköverkkoyhtiöt ja siirtohinnat 2026",
                "Valitse oma paikallinen jakeluverkkoyhtiösi tarkistaaksesi yleissiirron, yösiirron ja kausisiirron hinnat sekä pörssisähkön reaaliaikaisen kokonaishinnan.",
                "\n".join(dso_pills),
                "verkkoyhtiot/index.html",
            )
        )
    urls.append(f"{SITE_URL}/verkkoyhtiot/index.html")

    muni_pills = []
    for m in sorted(MUNICIPALITIES, key=lambda x: x["name"]):
        mslug = slugify(m["name"])
        out_path = os.path.join(base_dir, "paikkakunnat", f"{mslug}.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(build_municipality_page(m))
        urls.append(f"{SITE_URL}/paikkakunnat/{mslug}.html")
        dso_short = DSO_COMPANIES[m["primary"]]["short_name"]
        muni_pills.append(
            f'<a href="{mslug}.html" class="dir-pill"><span>{html.escape(m["name"])} ({m["postal"]})</span><span class="dir-pill-sub">{html.escape(dso_short)}</span></a>'
        )

    with open(os.path.join(base_dir, "paikkakunnat", "index.html"), "w", encoding="utf-8") as f:
        f.write(
            build_directory_page(
                "Sähkön siirtohinta & pörssisähkö kunnittain 2026",
                "Valitse kuntasi tai etsi postinumerolla nähdäksesi paikallisen sähköverkkoyhtiön ja pörssisähkön kokonaishinnan.",
                "\n".join(muni_pills),
                "paikkakunnat/index.html",
            )
        )
    urls.append(f"{SITE_URL}/paikkakunnat/index.html")

    guides = [
        (
            "porssisahko-ennuste-7-vrk-tuulivoima-ja-lampotila",
            "Miten pörssisähkön 7 vuorokauden oppiva hintaennuste toimii?",
            "Katsaus siihen, miten Suomen 8 450 MW tuulivoimakapasiteetti, 100 metrin tuulennopeudet ja pakkasasteet määräävät tulevien päivien pörssisähkön hinnan.",
            """<p style="margin-bottom:14px;">Nord Pool julkaisee seuraavan vuorokauden viralliset tuntihinnat päivittäin vasta noin kello 13.45–14.00 Suomen aikaa. Sähköauton latausta, varaavaa lämmitystä tai lämminvesivaraajan ajoitusta suunnittelevalle pelkkä huomisen hinta ei usein riitä.</p>
            <h2 style="margin:18px 0 8px; font-family:Georgia,serif;">Tuulivoima on Suomen pörssisähkön suurin yksittäinen hinnanmuodostaja</h2>
            <p style="margin-bottom:14px;">Suomen asennettu tuulivoimakapasiteetti on kasvanut yli 8 450 megawattiin. Kun Pohjanmaan, Pohjois-Pohjanmaan (Kalajoki, Pyhäjoki, Raahe) ja Perämeren rannikon tuulipuistoissa 100 metrin napakorkeuden tuulennopeus nousee yli 9–11 m/s, tuulivoima kattaa suuren osan Suomen sähkönkulutuksesta ja painaa spot-hinnan usein lähelle nollaa.</p>
            <h2 style="margin:18px 0 8px; font-family:Georgia,serif;">Lämpötilan ja kulutusprofiilin yhteisvaikutus</h2>
            <p style="margin-bottom:14px;">Kun lämpötila laskee Suomessa pakkasen puolelle, sähkölämmityksen ja lämpöpumppujen kulutus kasvaa sadoilla megawateilla jokaista pakkasastetta kohden. Oppiva Ridge-regressiomallimme on koulutettu kahden vuoden toteutuneilla Nord Pool FI -tuntihinnoilla, 100 metrin tuulennopeuksilla ja lämpötiloilla, ja se päivittää painokertoimiaan jatkuvasti uusien havaintojen saapuessa.</p>""",
        ),
        (
            "sahkon-siirtohinta-postinumerolla-kaikki-verkkoyhtiot",
            "Sähkön siirtohinta postinumerolla — miksi asuinpaikka ratkaisee puolet sähkölaskusta?",
            "Suomessa toimii yli 70 paikallista sähköverkkoyhtiötä. Katso miten postinumero määrää jakeluverkkoyhtiösi ja kuinka suuri ero kaupunkien ja maaseutuverkkojen välillä on.",
            """<p style="margin-bottom:14px;">Sähkölasku koostuu Suomessa kolmesta osasta: myyjältä ostettavasta sähköenergiasta (esim. pörssisähkö + marginaali), paikallisen sähköverkkoyhtiön perimästä sähkönsiirrosta sekä valtion sähköverosta (2,8275 snt/kWh sis. ALV 25,5 %).</p>
            <h2 style="margin:18px 0 8px; font-family:Georgia,serif;">Kaupunkiverkko vs. haja-asutusalueen verkko</h2>
            <p style="margin-bottom:14px;">Tiheästi rakennetuissa kaupungeissa (kuten Helsinki, Espoo, Vantaa, Tampere, Turku, Oulu ja Seinäjoki) yhtä asiakasta kohden tarvitaan vain vähän sähköverkkoa, jolloin yleissiirron hinta on tyypillisesti 3,4–4,1 snt/kWh ja perusmaksu 5–15 €/kk. Laajoilla haja-asutus- ja järvialueilla (esim. Järvi-Suomen Energia, Savon Voima, PKS, Kajave, Elenia ja Caruna Oy) verkkoa on kymmeniä metrejä asukasta kohden, jolloin siirtohinta on 5,0–5,7 snt/kWh ja perusmaksu 25–32 €/kk.</p>""",
        ),
        (
            "yleissiirto-yosiirto-vai-kausisiirto-vertailu",
            "Yleissiirto, yösiirto vai kausisiirto — mikä kannattaa pörssisähkön rinnalla?",
            "Vaikka sähköverkkoyhtiötä ei voi kilpailuttaa, siirtotuotteen voi valita. Näin lasket, säästääkö yösiirto tai kausisiirto rahaa sähkölämmittäjälle ja sähköautoilijalle.",
            """<p style="margin-bottom:14px;">Moni pörssisähkön käyttäjä kohdistaa kulutustaan automaattisesti kello 22:00–07:00 välisille yötunneille, koska spot-hinta on silloin edullisimmillaan. Tällöin myös sähkönsiirrossa <strong>yösiirto (aikasiirto)</strong> tai <strong>kausisiirto</strong> tulee usein yleissiirtoa halvemmaksi.</p>
            <h2 style="margin:18px 0 8px; font-family:Georgia,serif;">Nyrkkisääntö siirtotuotteen valintaan</h2>
            <p style="margin-bottom:14px;">Jos vuosikulutuksesi on alle 6 000 kWh (esim. kerrostalo tai kaukolämmitteinen rivitalo ilman sähköautoa), <strong>Yleissiirto</strong> on lähes aina edullisin pienemmän kuukausittaisen perusmaksun ansiosta. Jos vuosikulutuksesi ylittää 10 000–12 000 kWh ja pystyt ohjaamaan lämminvesivaraajan, lämmityksen tai sähköauton latauksen kello 22:00 jälkeiseen yöaikaan, <strong>Yösiirto</strong> säästää tyypillisesti 80–250 euroa vuodessa.</p>""",
        ),
        (
            "sahkoauton-lataus-ja-lamminvesivaraaja-porssisahkolla",
            "Sähköauton lataus ja lämminvesivaraaja: miksi pelkkä spot-hinta voi hämätä?",
            "Jos lataat sähköautoa klo 20–22 pelkän spot-hinnan perusteella, saatat maksaa päiväsiirrosta turhaan. Näin optimoit latauksen todellisella kokonaishinnalla.",
            """<p style="margin-bottom:14px;">Yösiirtoa tai kausisiirtoa käyttävässä taloudessa siirtohinta putoaa kello 22:00 tyypillisesti 1,5–2,6 snt/kWh. Jos pörssisähkön spot-hinta on esimerkiksi kello 21:00 2,0 snt/kWh ja kello 22:00 2,8 snt/kWh, pelkkää spot-hintaa seuraava automaatio luulee kello 21:00 tuntia halvemmaksi, vaikka todellinen kokonaishinta siirron kanssa on kello 22:00 jälkeen selvästi edullisempi.</p>""",
        ),
    ]

    for gslug, gtitle, gdesc, gbody in guides:
        with open(os.path.join(base_dir, "oppaat", f"{gslug}.html"), "w", encoding="utf-8") as f:
            f.write(build_guide_page(gslug, gtitle, gdesc, gbody))
        urls.append(f"{SITE_URL}/oppaat/{gslug}.html")

    for cid, loc in MARKET_LOCALES.items():
        if cid != "fi":
            urls.append(f"{SITE_URL}{loc['path']}")
    urls.append(f"{SITE_URL}/api-docs/")
    urls.append(f"{SITE_URL}/guides/home-assistant-spot-price-api/")
    urls.append(f"{SITE_URL}/guides/evcc-custom-tariff/")
    urls.append(f"{SITE_URL}/guides/shelly-spot-price/")
    urls.append(f"{SITE_URL}/guides/flutter-electricity-price-app/")

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    locale_urls = {f"{SITE_URL}{loc['path']}" for loc in MARKET_LOCALES.values()}
    hreflang_xml_lines = []
    for loc_item in MARKET_LOCALES.values():
        hreflang_xml_lines.append(
            f'    <xhtml:link rel="alternate" hreflang="{loc_item["hreflang"]}" href="{SITE_URL}{loc_item["path"]}" />'
        )
    hreflang_xml_lines.append(
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/en/" />'
    )
    hreflang_xml_block = "\n".join(hreflang_xml_lines)

    sitemap_entries = []
    for u in urls:
        if u in locale_urls:
            sitemap_entries.append(
                f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{today_str}</lastmod>\n{hreflang_xml_block}\n  </url>"
            )
        else:
            sitemap_entries.append(
                f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{today_str}</lastmod>\n  </url>"
            )
    sitemap_items = "\n".join(sitemap_entries)
    with open(os.path.join(base_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{sitemap_items}\n</urlset>\n'
        )

    print(f"Generated {len(urls)} pages in {base_dir}!")


if __name__ == "__main__":
    main()
