# Productive systems

Each `<code>/system.json` is one productive system: a composition of capabilities, technologies and designs, written as a process chain. It names live graph records by code and AC packs by id and revision; it holds no copies of either.

A system has:

- `materials`: what flows, main and co-products;
- `balance`: a sourced volume or mass balance, where one exists;
- `processes`: each transformation, its capabilities, technologies and packs, and ten headings (equipment, material, labour, energy, capacity, yield, quality, economics, alternatives, safety);
- `products`: what the chain makes, with figures taken from the packs;
- `connections`: co-products and outputs used by other capabilities, each with the conditions it holds under;
- `dependencies`: what the system depends on and how each can be met (local, recovered, repaired, substituted, regional, purchased, reduced);
- `stages`, optional: the establishment sequence, in the order a builder sets the system up. Each stage has its equipment, the technologies and AC packs it uses, designs still to come, its cost (a quantity) and what it newly enables;
- `monitoring`, where the system needs it: what to measure, the range to keep, the alarm, how often to check and what to do, each with its source;
- `aliases`, optional: the everyday words the site's search finds the system by ("woodshop");
- `open` and `sources`.

Every quantity carries a value state from the graph's scale (evidenced, calculated, estimated, assumed, unknown, n/a) and the source or basis that state needs. No residue value, closed loop or saving is claimed until it is measured.

Check:

    python3 systems/check_systems.py --api http://127.0.0.1:8100
    python3 systems/tests/test_check_systems.py
