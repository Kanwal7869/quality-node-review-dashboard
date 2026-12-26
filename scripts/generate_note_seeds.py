"""Build data/note-seeds.json for every Quality Node doc (tabbed UAE + global research)."""
import json
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "data" / "documents.json"
OUT = ROOT / "data" / "note-seeds.json"
CLOUD = ROOT / "data" / "cloud-research.json"

STANDARD_TABS = [
    {"id": "overview", "label": "Overview", "ref": "personal"},
    {"id": "uae-kw", "label": "UAE keywords", "ref": None},  # filled per doc
    {"id": "global-kw", "label": "Global keywords", "ref": None},
    {"id": "uae-comp", "label": "UAE competitors", "ref": None},
    {"id": "global-comp", "label": "Global competitors", "ref": None},
    {"id": "cloud", "label": "Cloud important research", "ref": None},
    {"id": "manual", "label": "My manual search", "ref": None},
]

CLOUD_EMPTY = (
    "<p><em>Curated cloud research links can be pre-filled from "
    "<code>data/cloud-research.json</code> (global + per document). "
    "Paste additional links in the editor below.</em></p>"
)

UAE_BENCHMARK = """
<h3>UAE market context (sourced volumes)</h3>
<p>Google Keyword Planner, UAE, English — summarized by <a href="https://www.bmmarketing.ae/yacht-charter-marketing-dubai/" target="_blank" rel="noopener">BM Digital Marketing</a> &amp; <a href="https://bigalc.ae/blog/google-ads-cost-yacht-rental-dubai" target="_blank" rel="noopener">Big AL</a> (Nov 2026). Related long-tails below are typical query patterns (autocomplete / SERP), not invented volumes.</p>
<ul>
<li>yacht rental dubai ~14,800/mo</li>
<li>yacht party dubai ~2,400</li>
<li>yacht trip dubai ~1,900</li>
<li>boat rental dubai ~1,000</li>
<li>yacht dubai marina ~1,000</li>
<li>yacht charter dubai ~880</li>
<li>luxury yacht rental dubai ~590</li>
<li>yacht rental dubai price ~320</li>
</ul>
"""


def ul(items):
    if not items:
        return "<p><em>No fixed list — add your manual research in the tab below.</em></p>"
    return "<ul>" + "".join(f"<li>{html.escape(str(x))}</li>" for x in items) + "</ul>"


def links(items):
    if not items:
        return "<p><em>Add competitor URLs you find manually.</em></p>"
    out = "<ul>"
    for it in items:
        url, label, note = it[0], it[1], it[2] if len(it) > 2 else ""
        out += (
            f'<li><a href="{html.escape(url)}" target="_blank" rel="noopener">'
            f"{html.escape(label)}</a>"
        )
        if note:
            out += f" — {html.escape(note)}"
        out += "</li>"
    return out + "</ul>"


def make_tabs(row: int):
    tabs = []
    for t in STANDARD_TABS:
        tc = dict(t)
        if tc["id"] == "uae-kw":
            tc["ref"] = f"seed-row{row}-uae-kw"
        elif tc["id"] == "global-kw":
            tc["ref"] = f"seed-row{row}-global-kw"
        elif tc["id"] == "uae-comp":
            tc["ref"] = f"seed-row{row}-uae-comp"
        elif tc["id"] == "global-comp":
            tc["ref"] = f"seed-row{row}-global-comp"
        elif tc["id"] == "cloud":
            tc["ref"] = f"seed-row{row}-cloud"
        tabs.append(tc)
    return tabs


def load_cloud_catalog():
    if not CLOUD.is_file():
        return {"global": [], "docs": {}}
    return json.loads(CLOUD.read_text(encoding="utf-8"))


def cloud_links_for(qid: str, catalog: dict) -> list:
    doc_links = (catalog.get("docs") or {}).get(qid, [])
    global_links = catalog.get("global") or []
    merged = []
    seen = set()
    for batch in (global_links, doc_links):
        for it in batch:
            url = it[0] if isinstance(it, (list, tuple)) else it.get("url", "")
            if url and url not in seen:
                seen.add(url)
                if isinstance(it, (list, tuple)):
                    merged.append(it)
                else:
                    merged.append([it.get("url", ""), it.get("label", url), it.get("note", "")])
    return merged


def cloud_body(qid: str, catalog: dict) -> str:
    items = cloud_links_for(qid, catalog)
    if not items:
        return (
            "<h2>Cloud important research</h2>"
            "<p>Shared research you store in the cloud (Sheets, Drive, Notion, etc.) — "
            "link list for quick access during review.</p>"
            + CLOUD_EMPTY
        )
    return (
        "<h2>Cloud important research</h2>"
        "<p>Pre-loaded cloud links for this document (from "
        "<code>data/cloud-research.json</code>).</p>"
        + links(items)
    )


def entry(eid, etype, title, body):
    return {"id": eid, "type": etype, "title": title, "body": body}


def build_seed(
    row,
    intent_para,
    uae_queries,
    global_queries,
    uae_comp,
    global_comp,
    qid,
    catalog,
    extra_uae_html="",
):
    r = row
    uae_body = (
        f"<h2>UAE / Dubai search queries for this topic</h2>{UAE_BENCHMARK}"
        f"<h3>Topic-specific queries (UAE English)</h3>{ul(uae_queries)}"
        f"{extra_uae_html}"
        "<h3>FAQ / PAA-style (UAE renters)</h3>"
        "<p>Answer how this topic affects <strong>booking a yacht in Dubai</strong> — crew, Marina/Harbour, ID, season, AED pricing.</p>"
    )
    global_body = (
        "<h2>Global informational queries</h2>"
        "<p>Supporting section for E-E-A-T; shorter than UAE block unless topic is purely global.</p>"
        f"<h3>Core query patterns</h3>{ul(global_queries)}"
    )
    personal = (
        f"<p><strong>Row {r} · Quality Node review</strong> "
        "(Mala — yacht rental Dubai)</p>" + intent_para
    )
    return {
        "tabs": make_tabs(r),
        "reviewStatus": "in-progress",
        "personalNote": personal,
        "entries": [
            entry(f"seed-row{r}-uae-kw", "long-research", "UAE keywords", uae_body),
            entry(f"seed-row{r}-global-kw", "long-research", "Global keywords", global_body),
            entry(f"seed-row{r}-uae-comp", "competitor", "UAE competitors", links(uae_comp)),
            entry(
                f"seed-row{r}-global-comp",
                "competitor",
                "Global competitors",
                links(global_comp),
            ),
            entry(
                f"seed-row{r}-cloud",
                "sources",
                "Cloud important research",
                cloud_body(qid, catalog),
            ),
        ],
    }


def ensure_cloud_tab(seed: dict, row: int, qid: str, catalog: dict) -> dict:
    """Add cloud tab to seeds saved before this tab existed (e.g. Row 17)."""
    tabs = list(seed.get("tabs") or [])
    if not any(t.get("id") == "cloud" for t in tabs):
        manual_idx = next(
            (i for i, t in enumerate(tabs) if t.get("id") == "manual"), len(tabs)
        )
        tabs.insert(
            manual_idx,
            {"id": "cloud", "label": "Cloud important research", "ref": f"seed-row{row}-cloud"},
        )
        seed["tabs"] = tabs
    entries = list(seed.get("entries") or [])
    cid = f"seed-row{row}-cloud"
    if not any(e.get("id") == cid for e in entries):
        entries.append(
            entry(cid, "sources", "Cloud important research", cloud_body(qid, catalog))
        )
        seed["entries"] = entries
    return seed


# --- Per-document research (authentic query patterns + real URLs where cited in prior research) ---

def research_for(section: str, row: int, title: str, catalog: dict) -> dict:
    qid = f"{section}-row-{row}"
    """Return seed dict for one document."""
    t = title
    dubai = "Dubai" in t or "dubai" in t
    abu = "Abu Dhabi" in t

    # Defaults by category
    uae_comp_dubai = [
        ("https://www.beno.com/yachts/", "Beno Yachts", "Dubai charter fleet & blogs"),
        ("https://yachtsindubai.com/blog/", "YachtsInDubai", "Dubai rental SEO content hub"),
        ("https://100yachts.ae/en/", "100 Yachts", "Pricing / duration transparency"),
        ("https://dubaiyachtbooking.com/blog/", "Dubai Yacht Booking", "Packing, routes, comparisons"),
        ("https://yachtrentalsdubai.ae/", "YachtRentalsDubai.ae", "Terminology & charter explainers"),
    ]
    uae_comp_abu = [
        ("https://www.miral.ae/", "Miral / Yas", "Abu Dhabi leisure context"),
        ("https://www.visitabudhabi.ae/", "Visit Abu Dhabi", "Official tourism"),
    ]
    global_yacht = [
        ("https://www.yachtworld.com/research/", "YachtWorld Research", "Definition & market articles"),
        ("https://www.boats.com/", "boats.com", "Boating editorial"),
        ("https://www.yachtingmagazine.com/", "Yachting Magazine", "Lifestyle / how-to"),
    ]

    intent = (
        f"<p><strong>Mala / yacht rental Dubai — Row {row}:</strong> "
        f"<em>{html.escape(t)}</em></p>"
        "<p><strong>Goal:</strong> Informational trust + internal links to booking pages. "
        "UAE intent first; global definitions second where relevant.</p>"
    )

    if section == "awaiting-review" and row == 17:
        return None  # preserve from existing file

    # Row-specific blocks
    specs = {
        18: (
            "<p><strong>Intent:</strong> Purpose-driven comparison (pleasure vs commerce), not size alone. Tie to Rows 17 &amp; 19.</p>",
            [
                "difference between yacht and ship",
                "yacht vs ship dubai",
                "is a yacht a ship",
                "when does a boat become a ship",
                "superyacht vs ship",
                "yacht vs cruise ship",
            ],
            [
                "yacht vs boat vs ship",
                "what is the difference between a yacht and a ship",
                "can a yacht be called a ship",
                "ship vs boat vs yacht size",
                "purpose of a ship vs yacht",
            ],
            uae_comp_dubai,
            [
                ("https://krmyacht.com/blog/yacht-vs-boat-vs-ship/", "KRM Yacht", "Purpose vs size (2025)"),
                ("https://sailstarter.com/blog/sailboat-vs-yacht-vs-ship/", "SailStarter", "No universal size threshold"),
            ],
        ),
        19: (
            "<p><strong>Intent:</strong> Motor vs sail confusion for Dubai renters (most charters are motor).</p>",
            [
                "sailing yacht vs motor yacht dubai",
                "yacht vs sailboat",
                "can a sailboat be a yacht",
                "sailboat rental dubai",
                "yacht charter dubai sail or motor",
            ],
            [
                "difference between yacht and sailboat",
                "sailing yacht vs yacht",
                "is every sailboat a yacht",
                "motor yacht vs sailing yacht charter",
            ],
            uae_comp_dubai,
            [
                ("https://www.boatsetter.com/boating-resources/yacht-vs-boat", "Boatsetter", "Yacht vs boat baseline"),
            ],
        ),
        20: (
            "<p><strong>Intent:</strong> B2B/education — brokers vs operators; Dubai renters rarely need a broker for day charter but search the term.</p>",
            [
                "yacht charter broker dubai",
                "yacht broker dubai",
                "yacht charter agent uae",
                "what does a yacht broker do",
            ],
            [
                "what is a yacht charter broker",
                "yacht broker vs charter company",
                "yacht charter broker commission",
                "central agent yacht charter",
                "yacht broker MLS charter index",
            ],
            uae_comp_dubai,
            [
                ("https://www.yachting-pages.com/articles/what-are-keywords-and-why-are-they-important.html", "Yachting Pages", "Marine SEO / keywords"),
                ("https://www.johnbelesis.com/post/seo-for-yachts", "John Belesis", "Broker keyword types"),
                ("https://agent.charterindex.com/charter-broker-mls-service/", "Charter Index MLS", "Broker tooling"),
            ],
        ),
        21: (
            "<p><strong>Intent:</strong> Map “crewed luxury” to Dubai private charter (captain/crew included).</p>",
            [
                "crewed yacht charter dubai",
                "luxury yacht charter dubai",
                "private crewed yacht dubai",
                "full crew yacht rental dubai",
                "yacht with captain dubai",
            ],
            [
                "what is a crewed luxury yacht charter",
                "crewed vs bareboat charter",
                "luxury yacht charter explained",
                "what is included crewed charter",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        22: (
            "<p><strong>Intent:</strong> Expedition niche — differentiate from Dubai party/day charter; link to long-range brands if relevant.</p>",
            [
                "expedition yacht charter",
                "explorer yacht dubai",
                "expedition yacht vs motor yacht",
            ],
            [
                "what is an expedition yacht",
                "explorer yacht definition",
                "expedition yacht vs superyacht",
                "ice class expedition yacht",
            ],
            uae_comp_dubai[:3],
            [
                ("https://www.boatinternational.com/", "Boat International", "Explorer yacht coverage"),
            ],
        ),
        23: (
            "<p><strong>Intent:</strong> Tender = support craft; Dubai guests may see jet ski/tender on charter listings.</p>",
            [
                "yacht tender dubai",
                "what is a yacht tender used for",
                "tender boat yacht charter",
            ],
            [
                "what is a yacht tender",
                "yacht tender vs dinghy",
                "tender garage yacht",
            ],
            uae_comp_dubai[:3],
            global_yacht,
        ),
        25: (
            "<p><strong>Intent:</strong> Glossary hub — anchor internal links from all terminology docs.</p>",
            [
                "yacht terminology charter glossary",
                "yacht charter terms meaning",
                "bareboat vs crewed dubai",
                "yacht charter abbreviations",
            ],
            [
                "yacht charter glossary",
                "yachting terms explained",
                "charter party yacht meaning",
                "APA yacht charter",
            ],
            uae_comp_dubai,
            [
                ("https://www.yachtworld.com/research/", "YachtWorld Research", "Glossary-style articles"),
            ],
        ),
        26: (
            "<p><strong>Intent:</strong> Types of charter — day vs term; Dubai = mostly day/hourly private.</p>",
            [
                "types of yacht charter dubai",
                "day charter vs weekly charter",
                "private yacht charter dubai types",
                "corporate yacht charter dubai",
            ],
            [
                "types of yacht charters explained",
                "bareboat charter",
                "crewed charter",
                "cabin charter vs private charter",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        31: (
            "<p><strong>Intent:</strong> Lifestyle/occasion — modest Dubai-appropriate dress; link Row 34–35.</p>",
            [
                "what to wear on a yacht dubai women",
                "yacht outfit dubai party",
                "yacht dress code dubai marina",
            ],
            [
                "yacht outfit ideas for women",
                "what to wear on a yacht party",
                "yacht fashion dress code",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        32: (
            "<p><strong>Intent:</strong> Men’s dress — breathable fabrics, soft soles; Dubai heat.</p>",
            [
                "what to wear on a yacht dubai men",
                "yacht party outfit men dubai",
                "yacht dress code men",
            ],
            [
                "yacht outfit ideas for men",
                "what to wear on a boat men",
                "yacht party attire men",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        33: (
            "<p><strong>Intent:</strong> Etiquette explainer — teak/deck protection; UAE operators often barefoot-on-deck.</p>",
            [
                "why remove shoes on yacht",
                "barefoot on yacht dubai",
                "yacht etiquette shoes deck",
            ],
            [
                "why do people take shoes off on a yacht",
                "yacht shoe rules",
                "no shoes on boat deck",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        34: (
            "<p><strong>Intent:</strong> High-intent Dubai practical guide — ID, sun, soft bag; strong local SERP competition.</p>",
            [
                "what to bring on a yacht trip dubai",
                "what to bring yacht charter dubai checklist",
                "what to wear yacht dubai packing list",
                "emirates id yacht charter",
            ],
            [
                "what to bring on a yacht trip",
                "yacht charter packing list",
                "what not to bring on a yacht",
            ],
            [
                ("https://dubaiyachtbooking.com/blog/best-things-to-bring-on-a-yacht-charter-in-dubai", "Dubai Yacht Booking", "Packing list 2026"),
                ("https://odyssia.ae/guides/what-to-bring-on-a-yacht-charter-in-dubai", "Odyssia", "ID + essentials"),
                ("https://rentyachtsdubai.ae/blog/what-to-bring-yacht-charter-dubai-checklist", "Rent Yachts Dubai", "Included vs bring"),
                ("https://marsafleet.com/blog/what-to-bring-on-a-yacht-in-dubai", "Marsa Fleet", "Wear + bring"),
            ],
            global_yacht,
        ),
        35: (
            "<p><strong>Intent:</strong> Pre-boarding guest guide — safety briefing, crew respect, alcohol rules (Mala policy).</p>",
            [
                "yacht etiquette dubai",
                "yacht guest etiquette before boarding",
                "yacht rules for guests dubai",
            ],
            [
                "yacht etiquette what guests should know",
                "yacht boarding etiquette",
                "yacht charter guest rules",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        37: (
            "<p><strong>Intent:</strong> Commercial-adjacent why-rent — bridge to yacht rental dubai money page.</p>",
            [
                "why rent a yacht in dubai",
                "benefits of yacht rental dubai",
                "yacht experience dubai",
                "private yacht dubai advantages",
            ],
            [
                "why charter a yacht",
                "benefits of yacht vacation",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        38: (
            "<p><strong>Intent:</strong> Party occasion — overlaps yacht party dubai (~2,400/mo UAE).</p>",
            [
                "yacht party dubai",
                "luxury yacht party dubai",
                "birthday yacht party dubai",
                "why yacht for party dubai",
            ],
            [
                "luxury yacht party ideas",
                "yacht party vs venue",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        39: (
            "<p><strong>Intent:</strong> Activities upsell — jet ski, BBQ, swim stops, skyline routes.</p>",
            [
                "yacht activities dubai",
                "things to do on a yacht dubai",
                "water sports yacht dubai",
                "yacht BBQ dubai",
            ],
            [
                "activities on a yacht charter",
                "yacht water toys",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        40: (
            "<p><strong>Intent:</strong> Party décor — balloons rules, deck safety, operator policies.</p>",
            [
                "decorate yacht party dubai",
                "yacht party decoration dubai",
                "yacht birthday decoration dubai",
            ],
            [
                "how to decorate a yacht for a party",
                "yacht party decorations ideas",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        41: (
            "<p><strong>Intent:</strong> Choice guide — fleet size, hours, occasion; hub for conversions.</p>",
            [
                "how to choose yacht dubai",
                "best yacht experience dubai",
                "which yacht to rent dubai",
                "yacht size for group dubai",
            ],
            [
                "how to choose a yacht charter",
                "choosing the right yacht size",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        42: (
            "<p><strong>Intent:</strong> Dining/catering on charter — chef, BBQ, halal, BYO food rules.</p>",
            [
                "yacht dining dubai",
                "yacht catering dubai",
                "BBQ yacht dubai",
                "yacht dinner cruise dubai",
            ],
            [
                "yacht charter dining options",
                "yacht catering menu charter",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        43: (
            "<p><strong>Intent:</strong> Photoshoot — skyline, Golden Hour, permits if commercial shoot.</p>",
            [
                "yacht photoshoot dubai",
                "yacht photography dubai marina",
                "instagram yacht dubai",
            ],
            [
                "yacht photoshoot ideas",
                "yacht charter for photo shoot",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        45: (
            "<p><strong>Intent:</strong> Safety trust page — DMCA / operator compliance; mandatory briefing.</p>",
            [
                "yacht safety dubai",
                "yacht charter safety dubai",
                "life jacket yacht dubai rules",
            ],
            [
                "yacht safety guide charter guests",
                "yacht passenger safety",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        46: (
            "<p><strong>Intent:</strong> Abu Dhabi variant of Row 45 — Yas, Corniche routes.</p>",
            [
                "yacht safety abu dhabi",
                "yacht charter abu dhabi safety",
                "boat safety abu dhabi",
            ],
            [
                "yacht safety guide",
                "passenger safety briefing yacht",
            ],
            uae_comp_abu + uae_comp_dubai[:2],
            global_yacht,
        ),
        47: (
            "<p><strong>Intent:</strong> Equipment list — life rafts, EPIRB, fire fighting; trust/E-E-A-T.</p>",
            [
                "yacht safety equipment dubai",
                "life jackets yacht charter uae",
                "yacht emergency equipment list",
            ],
            [
                "yacht safety equipment list",
                "SOLAS yacht safety gear",
                "yacht liferaft requirements",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        48: (
            "<p><strong>Intent:</strong> Briefing script topics — muster, swim policy, man overboard.</p>",
            [
                "yacht safety briefing dubai",
                "passenger safety instructions yacht",
            ],
            [
                "yacht safety briefing checklist",
                "what is covered in yacht safety briefing",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        49: (
            "<p><strong>Intent:</strong> Dubai maritime rules — DMCA, speed zones, alcohol, swim zones.</p>",
            [
                "dubai maritime rules yacht",
                "yacht rules dubai marina",
                "DMCA yacht regulations",
                "swimming rules yacht dubai",
            ],
            [
                "maritime rules recreational boat",
                "yacht operator passenger rules",
            ],
            uae_comp_dubai,
            [
                ("https://www.dcaa.gov.ae/", "DCAA", "Verify current aviation/marine adjacent regs"),
            ],
        ),
        50: (
            "<p><strong>Intent:</strong> Abu Dhabi maritime — AD Maritime / local operator rules.</p>",
            [
                "abu dhabi maritime rules yacht",
                "yacht regulations abu dhabi",
            ],
            [
                "maritime rules passengers yacht",
            ],
            uae_comp_abu,
            global_yacht,
        ),
        51: (
            "<p><strong>Intent:</strong> Jet ski, donut, swim — captain permission, weather.</p>",
            [
                "water sports yacht dubai safety",
                "jet ski yacht charter dubai rules",
                "snorkeling yacht dubai",
            ],
            [
                "water sports safety yacht charter",
                "jet ski from yacht safety",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        4: (
            "<p><strong>Intent:</strong> Commercial — <strong>2h minimum</strong> is market norm; Fri–Sun sunset often 3h (sourced operator pages).</p>",
            [
                "minimum yacht rental duration dubai",
                "minimum hours yacht charter dubai",
                "can you rent yacht 1 hour dubai",
                "yacht rental 2 hours dubai price",
            ],
            [
                "minimum yacht charter length",
                "how long minimum yacht rental",
            ],
            [
                ("https://100yachts.ae/en/cheapest-yacht-rental-dubai/", "100 Yachts", "2h weekday / 3h sunset Fri–Sun"),
                ("https://www.arabiansafariroyal.com/yacht-rental-dubai/", "Arabian Safari Royal", "2h minimum stated"),
                ("https://www.beno.com/yachts/", "Beno", "2h minimum FAQ"),
                ("https://goyacht.com/hourly-yacht-rental-dubai", "GoYacht", "Hourly durations table"),
            ],
            global_yacht,
        ),
        8: (
            "<p><strong>Intent:</strong> Price page support — AED/hour by length; overlaps cheapest yacht rental dubai (~390/mo).</p>",
            [
                "yacht rental prices dubai",
                "yacht rental dubai price per hour",
                "yacht rental price by size dubai",
                "cheapest yacht rental dubai",
                "luxury yacht price dubai per hour",
            ],
            [
                "yacht charter prices explained",
                "how yacht rental pricing works",
            ],
            [
                ("https://100yachts.ae/en/prices/", "100 Yachts prices", "Catalog AED/hour"),
                ("https://bigalc.ae/blog/google-ads-cost-yacht-rental-dubai", "Big AL", "CPC + volume table"),
            ],
            global_yacht,
        ),
        11: (
            "<p><strong>Intent:</strong> First-timer funnel — what to expect, Marina meet point, crew tips.</p>",
            [
                "first time yacht charter dubai",
                "first yacht rental dubai tips",
                "beginner yacht charter dubai",
            ],
            [
                "first time yacht charter guide",
                "what to expect first yacht charter",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        12: (
            "<p><strong>Intent:</strong> Pre-charter checklist — global + Dubai ID/capacity rules.</p>",
            [
                "what to know before chartering yacht dubai",
                "before you book yacht dubai",
            ],
            [
                "what to know before chartering a yacht",
                "questions to ask yacht charter",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        13: (
            "<p><strong>Intent:</strong> Duration choice — 2h skyline vs 4h Burj Al Arab / swim.</p>",
            [
                "how long to rent yacht dubai",
                "best yacht rental duration dubai",
                "3 hour vs 4 hour yacht dubai",
            ],
            [
                "how long should you charter a yacht",
                "yacht charter length recommendation",
            ],
            uae_comp_dubai,
            global_yacht,
        ),
        15: (
            "<p><strong>Intent:</strong> Abu Dhabi booking — Yas Marina, Corniche; separate from Dubai Marina SEO.</p>",
            [
                "how to book yacht abu dhabi",
                "yacht rental abu dhabi",
                "yacht charter abu dhabi",
                "book yacht yas marina",
            ],
            [
                "how to book a yacht charter",
                "yacht charter booking process",
            ],
            uae_comp_abu + uae_comp_dubai[:2],
            global_yacht,
        ),
    }

    if row in specs:
        s = specs[row]
        return build_seed(row, s[0], s[1], s[2], s[3], s[4], qid, catalog)

    # Generic fallback from title
    slug = t.lower()
    uae_q = [f"{slug} dubai", f"{slug} uae"]
    if dubai:
        uae_q.insert(0, f"yacht rental dubai {slug[:40]}")
    global_q = [slug, f"what is {slug[:50]}"]
    return build_seed(row, intent, uae_q, global_q, uae_comp_dubai, global_yacht, qid, catalog)


def main():
    data = json.loads(DOCS.read_text(encoding="utf-8"))
    existing = {}
    if OUT.is_file():
        existing = json.loads(OUT.read_text(encoding="utf-8"))

    catalog = load_cloud_catalog()
    seeds = {}
    for sec in data["sections"]:
        sid = sec["id"]
        for doc in sec["documents"]:
            row = doc["row"]
            qid = f"{sid}-row-{row}"
            if qid == "awaiting-review-row-17" and qid in existing:
                seeds[qid] = ensure_cloud_tab(existing[qid], row, qid, catalog)
                continue
            seeds[qid] = research_for(sid, row, doc["title"], catalog)
            seeds[qid] = ensure_cloud_tab(seeds[qid], row, qid, catalog)

    OUT.write_text(json.dumps(seeds, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(seeds)} doc seeds to {OUT}")


if __name__ == "__main__":
    main()