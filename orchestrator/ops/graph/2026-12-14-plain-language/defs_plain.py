"""Capability definitions in plain words (maintainer review 2026-12-14 of
AI-generated wording): the function performed, with its technologies, in a
sentence or two; no registers, rubrics or plans standing in for the function.

    defs_plain.py API OUT/ --candidates [--apply]
        the 26 records corrected earlier today, shortened, and the food
        processing bundle split: butchery and dairy become their own records
    defs_plain.py API OUT/ --approved [--apply]
        the approved and gated records below: approved ones reopened, reworded
        and approved again; only on the maintainer's approval of the review
    defs_plain.py --review API FILE      before and after, as Markdown
    defs_plain.py --rollback OUT/ API"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "cc", os.path.join(HERE, "..", "2026-12-14-capability-approval", "capcorrect.py"))
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
call, cap_record, new_cap, previous = cc.call, cc.cap_record, cc.new_cap, cc.previous

DAY = "2026-12-14"
BY = "maintainer (review of AI-generated wording 2026-12-14, applied by Claude Code)"
PROPOSER = "Claude Code (claude-opus-5-5), plain capability definitions 2026-12-14"
WHY = "maintainer review 2026-12-14: plain, functional wording"

# code: (name or None to keep, description, purpose or None to keep)
TRIM = {
    "clo-knit-weave": (None,
        "Knitwear, fabric, blankets and felt made from yarn or fibre for warmth, wear and fit where "
        "making them is worth it over buying: knitting, weaving, felting or a regional maker.",
        "Textiles that cannot be bought suitably or affordably."),
    "food-pest-weed-management": (None,
        "Crop losses kept below what threatens the harvest. Pests: monitoring, nets, fences and "
        "barriers, treating only above a threshold. Diseases: resistant varieties, clean seed, "
        "rotation and removing infected plants. Weeds: cultivation, mulch and stale seedbeds while "
        "they compete most. Approved products only where needed, as labelled.",
        "Harvests not lost to pests, diseases or weeds."),
    "store-drying": (None,
        "Fruit, vegetables, herbs, grain and pulses dried by sun, solar or heated air to a measured "
        "safe endpoint and packed against moisture: a water activity that stops moulds for fruit "
        "and vegetables, the safe storage moisture for grain and seed. Meat and fish need a "
        "validated process with a heating step and are not covered.",
        "Shelf-stable food without cold."),
    "store-root-cellar": (None,
        "Roots, cabbage and apples kept cold and humid, onions and garlic cool and dry, squash "
        "warmer and dry, ethylene producers apart: in a root cellar or clamp, a store cooled with "
        "night air, an evaporative cooler in hot dry climates, or a refrigerated store.",
        "Fresh produce for months after harvest."),
    "san-excreta-treatment": (None,
        "Pathogens in faeces and faecal sludge reduced enough for safe handling and lawful "
        "disposal, by storage and drying, composting, anaerobic digestion or engineered treatment, "
        "shown by the time, temperature and dryness reached or by tests. Use on land is "
        "san-nutrient-recovery, with stricter limits.",
        "Excreta safe to handle and dispose of."),
    "san-stream-separation": (None,
        "Blackwater, greywater, urine, manure and organics held or carried without leaks, overflow "
        "or freezing until treated, and kept apart only where their treatment or use needs it, "
        "as with urine diversion or separate greywater.",
        "No waste stream escapes untreated."),
    "elec-demand-management": (None,
        "Loads scheduled, sequenced and made efficient so demand stays within what supply, storage "
        "and circuits deliver: starting surges managed, essential loads kept on when supply is "
        "short, flexible loads moved to times of surplus. Manual scheduling, efficient equipment "
        "or automatic load control.",
        "Use the electricity available without overload or outage."),
    "elec-site-distribution": (None,
        "Power carried from each supply to its loads through circuits and cables sized for current "
        "and voltage drop and protected from damage, with the voltage at each load within what the "
        "equipment needs. Installed by a qualified installer to local rules; AC standards 69, 88 "
        "and 89 assume it.",
        "Usable power where it is needed, without overloaded circuits."),
    "elec-protection-isolation-transfer": (None,
        "Every circuit protected against overcurrent and earth faults, earthed and bonded, and "
        "able to be isolated for safe work; tested by a qualified person. Where more than one "
        "supply can feed the installation, approved transfer equipment prevents backfeed and "
        "unintended parallel connection.",
        "Faults cleared, people protected, no backfeed."),
    "shel-frost-safe-foundation": (None,
        "Foundations that carry the building without harmful settlement, heave or sliding, designed "
        "for the bearing capacity, drainage, slope and clay of the site; below frost depth, or "
        "shallow and insulated, where the ground freezes.",
        "A building stable on its ground in every season."),
    "shel-heat-storage-distribution": (None,
        "Heat from an intermittent source (a wood fire, solar heat, off-peak power) stored in "
        "thermal mass, a buffer tank or a heat store for the hours it is off, and carried to the "
        "rooms by hydronic circuits, ducts or warm-air paths. Not needed with a continuous heater "
        "in each room.",
        "Heat when and where it is needed."),
    "space-heating-cold-climate": (None,
        "Living spaces kept at healthy temperatures through freezing winters by heating sized to "
        "the heat loss: heat pumps, district heat, masonry heaters, certified wood stoves or other "
        "approved heaters, with a fallback where an outage would leave the home unheated.",
        "Warmth and safety in winter."),
    "water-treatment-selection": (None,
        "Treatment chosen from source tests and the hazards found, set in order and shown to work: "
        "clarification and filtration, disinfection, and removal of specific contaminants such as "
        "arsenic, fluoride, nitrate, iron or manganese by adsorption, ion exchange or membranes; "
        "or an authorised safe supply instead.",
        "Water treated for the hazards present, and shown safe."),
    "water-filtration": (None,
        "Turbidity reduced below the limit of the disinfection that follows and, where the filter "
        "is relied on for safety, pathogens reduced by a stated log removal. Settling and cloth "
        "filters only clarify; mature biosand and slow sand filters, ceramic and membrane filters "
        "also remove pathogens (ceramic pots remove viruses poorly). No filter removes dissolved "
        "chemicals.",
        "Clear water for disinfection (SODIS below 30 NTU, chlorine below 5 NTU), and pathogen removal."),
    "ws-metal-fabrication-welding": (None,
        "Metal parts joined by arc, gas or resistance welding or by brazing, the process chosen for "
        "material, thickness and load, with fume extraction and fire controls and load-bearing "
        "welds checked. A welding shop is one route. Production library CAP01 and CAP03.",
        "Frames, brackets, implements and repairs."),
    "farm-traction-earthmoving": (None,
        "Implements and trailers pulled and powered, trenches and foundations dug, and soil, "
        "timber and snow lifted and loaded within rated capacity, by tractor, excavator, loader or "
        "a contractor, with rollover protection, guarding and a competent operator.",
        "Earthworks, timber and snow clearing beyond hand tools."),
    "food-processing-milling-pressing": ("Mill grain and press oil seed",
        "Clean, dry grain milled to flour and oil seed pressed and filtered, by hand or powered "
        "mills and screw presses, with dust controlled; flour kept from moisture and pests, oil "
        "from light and air. Butchery is food-butchery and dairy food-dairy-processing, separated "
        f"{DAY}.",
        "Flour and oil from local crops."),
    "food-small-ruminants-bees": ("Keep goats and sheep",
        "Goats and sheep kept for milk, meat and fibre with feed, water, shelter, health care and "
        "parasite control, secure fencing and breeding, and the registration and movement records "
        "the law requires.",
        "Milk, meat and fibre."),
    "mat-essential-chemicals": (None,
        "Chlorine solutions, soap and food acids bought or made to a known strength, labelled, "
        "stored away from food and incompatible chemicals, and used and disposed of safely.",
        "Disinfectant, soap and food acids for water, hygiene and preserving."),
    "mat-mineral-building-materials": ("Make building materials from local earth and stone",
        "Lime burned and slaked, earth tested and pressed into blocks or rammed, rock crushed and "
        "graded into aggregate, and concrete mixed to a design and cured, each checked for its "
        "use; kiln gases and caustic burns controlled for lime.",
        "Building materials from local feedstock."),
    "safety-fire-co-alarms": (None,
        "Fire and carbon monoxide detected early enough for everyone, including sleepers, to "
        "escape: smoke alarms, and carbon monoxide alarms wherever fuel is burned or a garage is "
        "attached, heard in bedrooms and working through power cuts.",
        "Warning in time to escape."),
    "trans-asset-tracking": (None,
        "Vehicles, machines and shared equipment found when needed and recovered after loss or "
        "theft, by a booking log, tags read at fixed points, or satellite trackers on cellular or "
        "radio links. People are tracked only with their consent.",
        "Find and recover vehicles, machines and shared equipment."),
    "trans-snow-travel": (None,
        "People and loads moved over snow and ice through the winter on snowshoes, skis and sleds, "
        "along cleared routes, or by tracked vehicles, snowmobiles and tractors with chains.",
        "Reach buildings, stores and land in winter."),
    "ws-casting-forging": (None,
        "Metal melted and cast into sand moulds, heated and forged by hammer or press, and tool "
        "steel hardened and tempered to a set hardness, with furnace gases, molten-metal splash, "
        "burns and quench-oil fires controlled. A foundry or smith is one route. Production "
        "library CAP06.",
        "Machine parts and tools from scrap and stock."),
    "food-beekeeping": (None,
        "Colonies kept for honey, wax and pollination: hives managed through the season, swarming "
        "controlled, varroa and brood disease treated, enough stores left for winter, honey "
        "extracted hygienically, and apiaries registered where required.",
        "Honey, wax and pollination."),
    "shel-domestic-hot-water": (None,
        "Hot water for washing, bathing, laundry and cooking in the amounts the household needs, "
        "from an electric or gas heater, a heat pump, a solar or wood-fired system or a district "
        "supply; stored water hot enough to control Legionella, taps cool enough not to scald, "
        "relief valves on closed stores.",
        "Hot water without scalding or Legionella."),
}
SPLIT = [
    new_cap("food-butchery", "Slaughter and butcher livestock",
            "Animals slaughtered lawfully and humanely, carcasses cut hygienically and chilled "
            "without a break in the cold chain, at home where the law allows or by an abattoir or "
            "mobile slaughter service.",
            "Meat from the household's own animals.",
            ["Meat contaminated in slaughter or cutting, or left warm too long.",
             "Home slaughter where the law requires an approved abattoir."], True,
            ["Local rules on home slaughter and on selling meat."]),
    new_cap("food-dairy-processing", "Make milk safe and process dairy foods",
            "Milk from healthy animals cooled promptly and pasteurised or otherwise made safe, "
            "above all for children, older people and during pregnancy, and made into butter, "
            "cheese and yoghurt hygienically.",
            "Safe milk, butter, cheese and yoghurt.",
            ["Raw milk carrying Listeria, E. coli, Brucella or tuberculosis.",
             "Milk left warm between milking and cooling or processing."], True,
            ["Local rules on raw milk and on selling dairy products."]),
]
SPLIT_LINKS = [
    ("food-butchery", "Food and nutrition", "supporting",
     f"Separated from food-processing-milling-pressing {DAY}; needed where animals are kept for meat."),
    ("food-dairy-processing", "Food and nutrition", "supporting",
     f"Separated from food-processing-milling-pressing {DAY}; needed where animals are milked."),
]

# Candidates on the candidate maps (built 2026-12-14), made consistent with their
# outcome-based acceptance before their independent review.
MAPCAPS = {
    "air-quality-assessment": (None,
        "Smoke and carbon monoxide from cooking and heating, fine particles, damp and mould, radon "
        "and fumes from indoor work traced to their sources and measured where it matters: "
        "low-cost monitors for fine particles, carbon dioxide and humidity, and a long-term radon test.",
        None),
    "air-respiratory-protection": (None,
        "Respiratory protective equipment chosen for the hazard (wood and mineral dust, smoke, "
        "welding fume, mould spores, chemical vapour), fitted and fit-checked, worn for the task and "
        "replaced as the maker advises; used where source control and ventilation do not remove the "
        "hazard, never instead of them.",
        None),
    "health-primary-care-access": (None,
        "Every household member registered with a primary care provider, such as a family doctor "
        "or health centre, and able to reach it in every season: appointments, a telephone advice "
        "line, remote consultation where offered. Long-term conditions, medicines and allergies "
        "noted at home for anyone who has them.",
        None),
    "safety-fire-response": (None,
        "Extinguishers and a fire blanket suited to the fires the home can have, kept by the "
        "kitchen, heater and workshop and serviced; two ways out of sleeping areas that everyone "
        "knows, a meeting point outside, and the rescue service called early.",
        None),
    "safety-home-hazard-control": (None,
        "Falls, burns and scalds, poisoning, drowning, electrical and tool injuries prevented in "
        "the home, yard and working areas: medicines, chemicals and fuels in their original "
        "containers out of children's reach, stairs and icy paths made safe, hot surfaces guarded, "
        "water made safe for small children, tools guarded and stored.",
        None),
    "food-basket-planning": (None,
        "What the household eats over the year compared with its energy and nutrient needs, using "
        "food composition tables, and with what is grown, stored and bought, so shortfalls show "
        "before they matter.",
        None),
}

# Approved and gated records: plain names and definitions, held for the maintainer's review.
PLAIN = {
    "gov-purpose-scope": (None, "Purpose, members, beneficiaries and limits agreed by those taking part.", None),
    "gov-ownership-legal": (None, "Who owns the assets and which legal form the group takes (association, cooperative, company or written agreement), chosen with legal, tax and insurance advice.", None),
    "gov-membership-rights": ("Agree who can join and what members can do", "Rules on who may join and leave, and members' rights and duties.", None),
    "gov-roles-authority": ("Agree who decides what", "Who may decide and spend what, how conflicts of interest are handled, and who acts in an emergency.", None),
    "gov-finance-controls": ("Manage the group's money", "Budget, bookkeeping, approval of spending and reserves, scaled to the money handled, with accounts open to members.", None),
    "gov-risk-accountability": ("Meet legal duties and insure the main risks", "Insurance, permits, tax and reporting duties, and the main risks of the activity, known and covered.", None),
    "gov-disputes-protection": (None, "A fair route for complaints and disputes, with mediation and outside escalation, and no retaliation.", None),
    "gov-review-reporting": ("Report to members", "Members' meetings and annual accounts, independently examined or audited where the law or the group's size requires.", None),
    "gov-succession-closure": ("Hand over roles and wind up fairly", "Roles handed over, members able to leave, and assets transferred or the group dissolved under its rules and the law.", None),
    "shr-demand-eligibility": ("Decide what to share and with whom", "Which equipment people need, how often and who may use it, given what can already be borrowed or hired.", None),
    "shr-ownership-custody": ("Agree who owns and looks after each item", "Each shared item has an owner and a keeper, with insurance and liability settled.", None),
    "shr-asset-inventory": ("Keep a list of what can be borrowed", "What can be borrowed, where it is, its condition and any limits on use, kept where users can see it.", None),
    "shr-access-allocation": ("Book and allocate shared items fairly", "Booking, priority, emergency use and overdue items handled by rules the users agree are fair.", None),
    "shr-competence-check": ("Check users can use hazardous items safely", "Induction, supervision or a check of qualification before anyone uses an item that can injure.", None),
    "shr-checkout-return": ("Lend, carry and take back items", "Items checked for condition out and back in, carried safely, with damage and incidents reported.", None),
    "shr-availability-condition": ("Keep shared items in working order", "Faulty items taken out of use and repaired or replaced, through the maintenance capabilities.", None),
    "shr-funding-renewal": ("Pay for running and replacing items", "Fees, subscriptions or grants covering running costs and replacement of the items the service depends on.", None),
    "liv-demand-evidence": ("Find customers who will pay", "Who would buy, what they use now, when they need it and at what price.", None),
    "liv-proposition": ("Choose a product or service", "A product or service the available skills and equipment can make lawfully, to the quality customers expect.", None),
    "liv-economics": ("Cost the work and set prices", "Materials, labour, equipment and overheads costed from trial batches and quotes, prices set, and the break-even volume known.", None),
    "liv-compliant-production": ("Produce lawfully and to quality", "Production meeting the food, product safety and tax rules that apply, with quality checked before sale.", None),
    "liv-market-delivery": ("Sell and deliver", "Customers reached through markets, shops, orders or direct sale, and goods or services delivered.", None),
    "liv-cash-management": ("Manage cash through the year", "Business money kept separate, seasonal gaps foreseen, and enough put by for tax, debts and worn-out equipment.", None),
    "liv-review-decision": ("Decide whether to continue, change or stop", "Results compared with the costing after a trial period, and the activity continued, changed or stopped.", None),
    "exc-demand-aggregation": ("Pool orders from several buyers", "Buyers' orders combined, and suppliers found, so goods are bought or sold in useful quantities.", None),
    "exc-terms-offers": ("Agree prices and terms", "Price lists, quotes and agreements setting quantity, quality, delivery, cancellation and returns.", None),
    "exc-procurement-orders": ("Place and take orders", "Orders placed within agreed budgets and what suppliers can deliver.", None),
    "exc-preparation-tracing": ("Pack, label and trace goods", "Goods packed and labelled, with batch records where food or regulated goods are sold.", None),
    "exc-delivery-collection": (None, "Goods handed over at a pickup point or market, on a shared round or by carrier, kept cold or protected where needed.", None),
    "exc-settlement": ("Take and record payments", "Payment by cash, transfer or a payment service, invoiced and recorded for tax.", None),
    "exc-dispute-resolution": ("Put wrong orders right", "Returns, replacements, refunds and complaints handled within consumer law.", None),
    "exc-performance-review": ("Check that pooled buying or selling pays", "Cost, delivery and fairness of pooled buying or selling compared with dealing alone.", None),
    "care-needs-preferences": (None, "The help a person wants, agreed with them, with their consent and privacy respected.", None),
    "care-accessible-facilities": ("Adapt the home to the person", "Bathroom, kitchen, entrances and stairs usable by the person, with critical adaptations such as grab rails, ramps and lifts fitted by competent people.", None),
    "care-household-help": ("Help with household tasks", "Shopping, meals, cleaning, errands and company, within what the person has agreed.", None),
    "care-childcare-access": ("Arrange childcare", "Childcare by family, registered childminders or nurseries, within local licensing.", None),
    "care-assistive-access": ("Arrange elder and disability support and aids", "Professional home support and approved mobility, hearing, vision and daily-living aids, assessed and fitted by qualified people; no improvised critical aids.", None),
    "care-service-access-transport": ("Get to appointments and services", "Appointments made and accessible transport arranged to health and public services.", None),
    "care-safeguarding": ("Protect people from abuse and neglect", "Abuse or neglect recognised and reported to the right authority; an organised service has a responsible person and a reporting route before it starts.", None),
    "care-carer-support": ("Give carers breaks and cover", "Breaks, cover when the usual carer cannot come, training and a manageable workload for those giving care.", None),
    "care-quality-review": (None, "The person says whether the help works for them, and needs are reassessed when they change.", None),
    "skl-task-skill-gaps": ("Identify the skills a task needs", "The skills, hazards and any legal qualification each task needs, and who has them.", None),
    "skl-learning-materials": ("Find good instructions and courses", "Manuals, extension bulletins, older practical texts and recognised courses, checked against current safety practice.", None),
    "skl-practice-environment": ("Practise safely", "A place, materials and equipment to practise without risk to the learner or others.", None),
    "skl-supervised-instruction": ("Learn from someone experienced", "Apprenticeship, demonstration, peer teaching or a course with a competent teacher.", None),
    "skl-competence-assessment": ("Show the task can be done safely", "The learner does the task to the standard it needs, observed in proportion to its hazard, or holds the qualification the law requires.", None),
    "skl-skill-records": ("Keep track of who is qualified", "Who may do hazardous or regulated tasks, and when their qualification needs renewing.", None),
    "skl-knowledge-retention": ("Keep knowledge from being lost", "Written instructions, teaching others and handover, so no essential task depends on one person.", None),
    "soil-zone-assessment": ("Assess the soil of each growing area", "Soil type, drainage, erosion, contamination and past use of each growing area.", None),
    "soil-rotation-planning": ("Rotate crops", "Crops rotated with cover crops to break pest cycles and keep fertility, following regional guidance.", None),
    "soil-nutrient-acidity": (None, "Lime and nutrients applied to the crop's needs from soil tests.", None),
    "soil-response-monitoring": ("Follow soil change over seasons", "Repeat soil tests, yields and trial plots compared over seasons, with weather in mind.", None),
    "con-service-criticality": ("Identify essential services", "The services the household or community cannot do without, who depends on them, and how long each can be lost.", None),
    "con-disruption-scenarios": (None, "The weather, power, supply and access failures likely in the area, and those that would take out several services at once.", None),
    "con-recovery-priorities": ("Decide what to restore first", "The order in which services are restored and what is shut down safely, vulnerable people first.", None),
    "con-fallback-supply": ("Keep a fallback for each essential service", "Backup power, water, heat or shelter of known capacity for the services that need it.", None),
    "con-essential-inventories": ("Keep stocks of essentials", "Food, fuel, medicines and spares stocked to cover a likely outage and used before they expire.", None),
    "con-warning-coordination": (None, "Warnings received and people contacted during outages, with offline contact lists and check-ins on vulnerable neighbours.", None),
    "con-safe-restoration": (None, "Services restored by competent repair, spares or temporary supply, with safe isolation before work.", None),
    "con-exercises": ("Test fallbacks and learn from events", "Fallbacks tried safely before they are needed, and lessons taken from real outages.", None),
    "mnt-asset-register": ("Know what needs maintaining", "Each asset that needs maintenance, where it is, its model and its instructions.", None),
    "mnt-criticality": ("Decide which failures matter most", "Assets ranked by what a failure would cost in safety, service and money, and whether there is a fallback.", None),
    "mnt-tasks-triggers": ("Decide what maintenance each asset needs", "Tasks and intervals from the manufacturer, statutory inspections or the asset's condition; no arbitrary schedule.", None),
    "mnt-defect-inspection": (None, "Defects found by operator checks, condition monitoring and specialist inspection, with criteria for stopping use.", None),
    "mnt-spares-services": (None, "Spares and consumables stocked or quickly available, and specialist services known.", None),
    "mnt-fault-response": ("Repair faults safely", "Faults repaired by competent people with safe isolation, or referred.", None),
    "mnt-restoration-records": ("Test before returning to use", "Repaired equipment tested or released by a qualified person before use, with a note of the work where it helps the next repair.", None),
    "mnt-reliability-renewal": ("Decide when to repair, improve or replace", "Repeated failures and rising costs used to change maintenance or replace the asset.", None),
    "elec-service-maintenance": (None, "Metering, periodic inspection, spares and service contracts, and a known way to restore supply after a fault.", None),
    "infra-site-assessment": (None, "The site's rights, utilities, watercourses, frost, groundwater, existing assets and permitted uses established.", None),
    "mob-trip-load-needs": (None, "The trips and loads to be served: distance, frequency, season, the user's abilities, load size and urgency.", None),
    "san-operation-maintenance": (None, "Inspection, servicing, testing and safe isolation, and a known response to failures and spills, with emergency contacts.", None),
    "store-fermentation-canning": (None, "Lactic fermentation and acidification following tested recipes, with salt, acidity and time controlled. Heat processing in jars is store-thermal-preservation.", None),
    "store-storage-planning": ("Decide what to store and how much", "Which foods to store, how much and for how long, and the conditions each needs.", None),
    "timber-sawmilling": (None, "Logs sawn to rough boards and scantlings with guarded equipment.", None),
    "timber-harvest-extraction": (None, "Logs felled and extracted by competent people with suitable equipment, felling zones and extraction routes planned; not needed for bought rough stock.", None),
    "clo-protective-clothing": ("Obtain protective clothing for the hazards", "Certified protective clothing chosen for the hazards of the work, fitted, and replaced as the maker advises.", None),
}
# Merge proposals: absorbed -> kept. Not applied by this script.
MERGES = [
    ("shr-portfolio-review", "shr-demand-eligibility", "deciding what to share includes revisiting it as use becomes known"),
    ("liv-capacity-costing", "liv-economics", "costing and capacity come from the same trial batches and quotes"),
    ("skl-performance-criteria", "skl-competence-assessment", "the standard is set where the task is assessed"),
    ("con-recovery-priorities", "con-service-criticality", "how long each service can be lost sets the order of restoration"),
    ("mnt-criticality", "mnt-tasks-triggers", "criticality decides how much maintenance a task gets"),
]


def rows(g, table):
    caps = {c["code"]: c for c in g["capabilities"]}
    out, problems = [], []
    for code, (name, desc, purpose) in table.items():
        c = caps.get(code)
        if not c:
            problems.append(f"{code} missing")
            continue
        rec = cap_record(c)
        if name:
            rec["name"] = name
        rec["description"] = desc
        if purpose:
            rec["purpose"] = purpose
        if len(desc) > 420:
            problems.append(f"{code} description {len(desc)} characters")
        out.append((c, rec))
    return out, problems


def main(argv):
    if argv[1] == "--rollback":
        return rollback(argv[2], argv[3].rstrip("/"))
    if argv[1] == "--review":
        return review(argv[2].rstrip("/"), argv[3])
    api, out = argv[1].rstrip("/"), argv[2]
    cand = "--candidates" in argv
    table = TRIM if cand else MAPCAPS if "--mapcaps" in argv else PLAIN
    os.makedirs(out, exist_ok=True)
    g = call(api, "GET", "/graph/export?candidates=true")
    json.dump(g, open(os.path.join(out, "pre.json"), "w"))
    plan, problems = rows(g, table)
    st = {}
    for c, _ in plan:
        st[c["status"]] = st.get(c["status"], 0) + 1
    if cand:
        problems += [f"{c['code']} is {c['status']}" for c, _ in plan if c["status"] != "candidate"]
        have = {c["code"] for c in g["capabilities"]}
        problems += [f"{c['code']} exists" for c in SPLIT if c["code"] in have]
    print("revision", g["graph_revision"], "| records", len(plan), st, "| new", len(SPLIT) if cand else 0)
    if problems:
        print("PROBLEMS:", *problems, sep="\n - ")
        return 1
    if "--apply" not in argv:
        return 0
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    base = {"origin": "maintainer", "proposed_by": PROPOSER}
    approved = [c for c, _ in plan if c["status"] == "approved"]
    for c in approved:
        call(api, "POST", f"/graph/capabilities/{ids[c['code']]}/decision",
             {"decision": "candidate", "decided_by": BY, "note": f"Reopened {DAY} for plain wording ({WHY})."})
    body = {**base, "summary": f"{WHY}: {'26 corrected records shortened, food processing split' if cand else 'approved and gated definitions'}",
            "capabilities": [r for _, r in plan] + (SPLIT if cand else [])}
    if cand:
        body["links"] = [{"capability": c, "category": cat, "need": None, "relevance": rel, "note": note}
                         for c, cat, rel, note in SPLIT_LINKS]
    r = call(api, "POST", "/graph/updates", body)
    print("update", r["update_id"], r["counts"], "| skipped", r["skipped"])
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    for c, rec in plan:
        what = (f"renamed from \"{c['name']}\", " if rec["name"] != c["name"] else "") + "definition in plain words"
        if c["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{ids[c['code']]}/decision", {
                "decision": "approved", "decided_by": BY,
                "note": (f"Approved again {DAY} by the maintainer after review: {what} ({WHY}; "
                         f"graph update {r['update_id']}); scope unchanged." + previous(c))[:2000],
                "independent_check": c.get("independent_check")})
        elif c.get("decided_by"):
            call(api, "POST", f"/graph/capabilities/{ids[c['code']]}/decision", {
                "decision": "candidate", "decided_by": c["decided_by"],
                "note": ((c.get("decision_note") or "") + f" {DAY}: {what} in graph update "
                         f"{r['update_id']} ({WHY}).").strip()[:2000]})
    if cand:
        for c in SPLIT:
            call(api, "POST", f"/graph/capabilities/{ids[c['code']]}/decision", {
                "decision": "candidate", "decided_by": BY,
                "note": f"Created {DAY} by splitting food-processing-milling-pressing, which bundled "
                        f"functions with materially different requirements ({WHY}); a candidate for "
                        f"the maintainer."})
    json.dump({"update_id": r["update_id"]}, open(os.path.join(out, "done.json"), "w"))
    after = call(api, "GET", "/graph/export?candidates=true")
    json.dump(after, open(os.path.join(out, "after.json"), "w"))
    b = {c["code"]: c["status"] for c in g["capabilities"]}
    a = {c["code"]: c["status"] for c in after["capabilities"]}
    changed = sorted(k for k in b if a.get(k) != b[k])
    print("revision", after["graph_revision"], "| status changed:", changed, "| problems", after["problems"])
    return 3 if changed or after["problems"] or r["skipped"] else 0


def review(api, path):
    g = call(api, "GET", "/graph/export?candidates=true")
    caps = {c["code"]: c for c in g["capabilities"]}
    lines = [f"# Plain capability definitions: review, graph revision {g['graph_revision']}", ""]
    for code, (name, desc, _) in PLAIN.items():
        c = caps[code]
        head = f"**{code}** ({c['status']}{', safety-critical' if c['safety_critical'] else ''})"
        lines.append(f"- {head}: {c['name']}" + (f" -> **{name}**" if name and name != c["name"] else ""))
        lines += [f"  - was: {c['description']}", f"  - now: {desc}"]
    lines += ["", "## Merges proposed (absorbed record kept, rejected as merged; its evidence moves to the kept record)", ""]
    for a, k, why in MERGES:
        lines.append(f"- {a} ({caps[a]['name']}) into {k} ({PLAIN.get(k, (None,))[0] or caps[k]['name']}): {why}")
    open(path, "w").write("\n".join(lines) + "\n")
    print("wrote", path, len(lines), "lines")
    return 0


def rollback(out, api):
    g = json.load(open(os.path.join(out, "pre.json")))
    by = f"{BY} (rollback)"
    caps = {c["code"]: c for c in g["capabilities"]}
    now = {c["code"]: c for c in call(api, "GET", "/graph/export?candidates=true")["capabilities"]}
    ids = {c["code"]: c["id"] for c in call(api, "GET", "/graph/capabilities")}
    codes = [k for k in list(TRIM) + list(PLAIN) + list(MAPCAPS)
             if k in caps and any(now[k].get(f) != caps[k].get(f) for f in ("name", "description", "purpose"))]
    for k in codes:
        if now[k]["status"] == "approved":
            call(api, "POST", f"/graph/capabilities/{ids[k]}/decision", {"decision": "candidate", "decided_by": by, "note": "rollback"})
    r = call(api, "POST", "/graph/updates", {"origin": "maintainer", "proposed_by": by, "summary": "rollback: plain definitions",
                                              "capabilities": [cap_record(caps[k]) for k in codes]})
    print("rollback update", r["counts"], r["skipped"])
    for k in codes:
        c = caps[k]
        if c["status"] == "candidate" and not c.get("decided_by"):
            continue
        call(api, "POST", f"/graph/capabilities/{ids[k]}/decision", {
            "decision": c["status"], "decided_by": c.get("decided_by") or by, "note": c.get("decision_note") or "",
            **({"independent_check": c.get("independent_check")} if c["status"] == "approved" else {})})
    for c in SPLIT:
        if c["code"] in now and c["code"] not in caps:
            call(api, "POST", f"/graph/capabilities/{ids[c['code']]}/decision",
                 {"decision": "rejected", "decided_by": by, "note": "rollback of the food processing split"})
    print("rolled back", len(codes))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
