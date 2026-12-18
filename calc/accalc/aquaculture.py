# SPDX-License-Identifier: GPL-3.0-or-later
"""Recirculating aquaculture and aquaponics: unit processes sized from the daily feed.

Sources (Southern Regional Aquaculture Center fact sheets, public):
SRAC 452, Management of Recirculating Systems (Masser, Rakocy and Losordo, 1999 revision);
SRAC 453, A Review of Current Design Practice (Malone, October 2013 revision);
SRAC 454, Aquaponics: Integrating Fish and Plant Culture (Rakocy, Masser and Losordo, November 2006 revision);
SRAC 5007, Principles of Small-Scale Aquaponics (Mullins, Nerrie and Sink, September 2015).
SRAC 453 p. 10: size every component for the peak daily feed and apply one safety factor (for example 1.5).
"""
from .method import method, scope

STATUS = "implemented; checked against its worked example; not independently reviewed"
HISTORY = ("1 (2026-12-18): added for the aquaponics productive system",)

#: SRAC 452 p. 3, Table 1: dissolved-oxygen saturation in fresh water at sea level, deg C -> mg/L.
DO_SATURATION = ((10, 10.92), (12, 10.43), (14, 9.98), (16, 9.56), (18, 9.18), (20, 8.84), (22, 8.53),
                 (24, 8.25), (26, 7.99), (28, 7.75), (30, 7.53), (32, 7.32), (34, 7.13), (36, 6.95))
#: Media loading, kg of daily feed per m3 of media per day (SRAC 453 pp. 7-8).
BIOFILTER_LOADING = {"moving bed": (8.0, 16.0), "fluidised sand": (16.0, 32.0), "floating bead": (16.0, 32.0)}
#: Daily feed per m2 of plant growing area, g/m2/day (SRAC 454 p. 9): raft 60-100; gravel and NFT
#: about 25 percent of the raft ratio.
PLANT_RATIO = {"raft": (60.0, 100.0), "gravel or nft": (15.0, 25.0)}
#: Oxygen uptake implied by SRAC 452 p. 2 (derived here, not stated): DO falls from saturation at
#: 84 F (7.65 mg/L) to 3 mg/L in 16 min at 1/4 lb/gal (29.96 kg/m3) of 1/2 lb fish, and in under
#: 6 min at 1 lb/gal (119.8 kg/m3) of 1 lb fish. g O2 per kg of fish per hour.
UPTAKE_SRAC452 = {"0.23 kg fish, 29 C": 0.582, "0.45 kg fish, 29 C": 0.388}
H_FG = 2.45e6   # J/kg, latent heat of vaporisation of water at 20 to 25 C (steam tables: 2.454 and 2.442 MJ/kg)


@method(basis="SRAC 453 p. 2: 5 to 10 gal/min per lb of daily feed (42 to 84 L/min per kg/day)",
        inputs={"feed": "kg/day, peak daily feed"},
        output="(L/min low, L/min high)",
        assumptions=["the range typical of current recirculating designs"],
        limitations=["a rule for the fish loop; plant beds may set their own flow"],
        status=STATUS, history=HISTORY)
def circulation_flow(feed):
    """Recirculation flow for a daily feed ration."""
    return 42.0 * feed, 84.0 * feed


@method(basis="SRAC 453 p. 3: 3 ft3/min of air per lb of daily feed (187 L/min per kg/day) for blown-air "
              "growout; p. 4: airlift systems about 4 ft3/min per lb (249 L/min per kg/day)",
        inputs={"feed": "kg/day, peak daily feed", "airlift": "bool, the system circulates by airlifts"},
        output="L/min of air",
        assumptions=["commercial growout where blown air supplies all the oxygen"],
        limits=["air injected no deeper than 1.5 m (SRAC 453 p. 4: gas bubble disease)"],
        limitations=["small aquaponic units that also aerate through flood-and-drain beds or "
                     "falling water may need less; their own guidance is per m3 of water"],
        status=STATUS, history=HISTORY)
def blown_air(feed, airlift=False):
    """Air supply for blown-air aeration."""
    return (249.0 if airlift else 187.0) * feed


@method(basis="SRAC 453 pp. 7-8: moving bed reactors 8 to 16 kg of daily feed per m3 of media; "
              "fluidised sand and floating bead filters 16 to 32; p. 10: uniform safety factor, for example 1.5",
        inputs={"feed": "kg/day, peak daily feed", "kind": "moving bed, fluidised sand or floating bead",
                "safety": "-, safety factor"},
        output="(m3 of media at the high loading, m3 at the low loading)",
        assumptions=["warm-water growout loadings"],
        limitations=["gravel beds in aquaponics are sized by plant area and tank volume instead "
                     "(plant_area; SRAC 454 p. 9)"],
        status=STATUS, history=HISTORY)
def biofilter_media(feed, kind="moving bed", safety=1.0):
    """Biofilter media volume for a daily feed ration."""
    lo, hi = BIOFILTER_LOADING[kind]
    return safety * feed / hi, safety * feed / lo


@method(basis="SRAC 454 p. 9: raft aquaponics 60 to 100 g of feed per m2 of plant growing area a day; "
              "gravel and NFT about 25 percent of that ratio; flood-and-drain gravel 2 m3 of pea gravel per m3 "
              "of fish tank at a final density of 0.5 lb/gal",
        inputs={"feed": "kg/day, daily feed", "kind": "raft, or gravel or nft"},
        output="(m2 at the high ratio, m2 at the low ratio)",
        assumptions=["the UVI system's ratios (tilapia, lettuce, basil); solids removed for raft"],
        limitations=["the ratio also depends on water exchange, source-water nutrients, solids removal "
                     "and crop (SRAC 454 p. 10)",
                     "FAO TP589 uses other ratios for media beds; compare before choosing"],
        status=STATUS, history=HISTORY)
def plant_area(feed, kind="raft"):
    """Plant growing area for a daily feed ration (feeding-rate ratio)."""
    lo, hi = PLANT_RATIO[kind]
    return 1000.0 * feed / hi, 1000.0 * feed / lo


@method(basis="SRAC 453 p. 6: settling basins at 15 to 30 minutes hydraulic retention, water at least "
              "1.2 m deep, rectangular tanks 4:1 to 8:1",
        inputs={"flow": "L/min through the basin"},
        output="(L at 15 min, L at 30 min)",
        limitations=["settling misses fine solids; SRAC 453 suits it to lightly loaded systems",
                     "flood-and-drain gravel beds at SRAC 454's 2:1 ratio need no separate solids removal"],
        status=STATUS, history=HISTORY)
def settling_volume(flow):
    """Settling-basin volume for a flow."""
    return 15.0 * flow, 30.0 * flow


@method(basis="SRAC 452 p. 3, Table 1: oxygen saturation in fresh water at sea level, linear between rows",
        inputs={"t": "deg C, water temperature", "allow_extrapolation": "bool"},
        output="mg/L",
        limits=["10 to 36 C (the table's range)"],
        limitations=["fresh water at sea-level pressure; less at altitude"],
        status=STATUS, history=HISTORY)
def do_saturation(t, allow_extrapolation=False):
    """Dissolved-oxygen saturation at a water temperature."""
    scope(10.0 <= t <= 36.0, "SRAC 452 Table 1 covers 10 to 36 C, not %s" % t, allow_extrapolation)
    rows = DO_SATURATION
    t = min(max(t, rows[0][0]), rows[-1][0])
    for (t0, c0), (t1, c1) in zip(rows, rows[1:]):
        if t <= t1:
            return c0 + (c1 - c0) * (t - t0) / (t1 - t0)
    return rows[-1][1]


@method(basis="Oxygen mass balance of the tank with aeration stopped; 3 mg/L is SRAC 452 p. 2's stressful "
              "level. Uptake implied by its power-failure scenario (derived here): 0.58 g O2 per kg of fish an hour "
              "for 0.23 kg fish, 0.39 for 0.45 kg fish, at 29 C",
        inputs={"volume": "L of water", "biomass": "kg of fish", "uptake": "g O2 per kg of fish per hour",
                "do_start": "mg/L when aeration stops", "do_limit": "mg/L"},
        output="minutes",
        assumptions=["no oxygen enters through the surface; uptake constant until the limit"],
        limitations=["the implied uptakes are for 0.23 to 0.45 kg fish at 29 C; uptake per kg is higher in "
                     "smaller fish and warmer water and rises after feeding (SRAC 452 p. 3)",
                     "bacteria in the biofilter and beds also use oxygen when they share the water"],
        status=STATUS, history=HISTORY)
def oxygen_reserve(volume, biomass, uptake, do_start, do_limit=3.0):
    """Time from aeration failure until dissolved oxygen reaches a limit."""
    return volume * (do_start - do_limit) / (biomass * uptake * 1000.0) * 60.0


@method(basis="Energy balance: E = P t / (depth of discharge x conversion efficiency)",
        inputs={"load": "W, the loads that must run", "hours": "h of autonomy", "dod": "-, usable depth of discharge",
                "efficiency": "-, battery-to-load efficiency", "volts": "V, battery voltage"},
        output="{'Wh': nominal battery energy, 'Ah': at the given voltage}",
        assumptions=["constant load; capacity at the rated discharge"],
        limitations=["cold reduces usable capacity; derate for the battery's own figures"],
        status=STATUS, history=HISTORY)
def backup_battery(load, hours, dod, efficiency, volts=12.0):
    """Battery capacity to keep a load running through a power cut."""
    wh = load * hours / (dod * efficiency)
    return {"Wh": wh, "Ah": wh / volts}


@method(basis="Steady conduction through the tank envelope, Q = U A (T_w - T_a), with U from EN ISO 6946; "
              "latent heat of the water evaporated at 2.45 MJ/kg (steam tables, 20 to 25 C)",
        inputs={"ua": "W/K, envelope conductance (sum of U A)", "t_water": "deg C", "t_air": "deg C",
                "evaporation": "kg/day of water evaporated"},
        output="W",
        assumptions=["steady state: no solar gain, no thermal mass"],
        limitations=["SRAC 5007 p. 7: its 1 to 5 percent daily water loss includes transpiration and splashing: "
                     "as evaporation it is an upper bound", "a cover cuts evaporation; this does not model it"],
        status=STATUS, history=HISTORY)
def heat_loss(ua, t_water, t_air, evaporation=0.0):
    """Heat a tank loses to colder air, through its walls and by evaporation."""
    return ua * (t_water - t_air) + evaporation * H_FG / 86400.0


@method(basis="SRAC 452 p. 4: sodium bicarbonate at 17 to 20 percent of the daily feed keeps pH and alkalinity",
        inputs={"feed": "kg/day"},
        output="(kg/day low, kg/day high)",
        limitations=["aquaponic units often add potassium or calcium hydroxide instead, dosed by pH, to supply "
                     "the plants (SRAC 454 pp. 8-9; SRAC 5007 p. 8)"],
        status=STATUS, history=HISTORY)
def bicarbonate_dose(feed):
    """Sodium bicarbonate to replace the alkalinity nitrification uses."""
    return 0.17 * feed, 0.20 * feed
