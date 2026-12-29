# Technology articles

An article is the published text of one technology record:
research findings, assessments and established literature combined into
one cited explanation. The record, its findings and its assessments stay
the evidence; the article is what the site shows. A technology without an
article keeps its generated page.

One file per technology: `articles/<technology code>.md`. Figures are SVG
files in `articles/figures/`, drawn by hand or by script, with every label
checked against the text it illustrates. Revision letters and git history
are the revision record; a change is reviewed with the technology in the
existing graph review.

Mistral checks each article once a text in the daily review window
(`orchestrator/ops/packs/mistral_review.py`); its findings become a
correction job, and the draft run publishes the next revision while the file
is still the text that was reviewed.

## Format

A YAML header between `---` lines, then the text.

```yaml
technology: centrifugal-pump      # the record the article belongs to
revision: A
date: 2026-12-18
facts:                            # short cited values; capability pages compare them
  use: {text: "…", cite: "doe, p. 4"}
  capacity: {text: "…", cite: "neh, Centrifugal pumps"}
references:
  doe: {source: doe-hi-pumping-sourcebook-2006}    # an AC source record
  neh:                                              # or a publication in full
    title: "…"
    author: "…"
    year: 1970
    url: "https://…"
    type: manual                  # book, manual, standard, paper, patent, web
    access: "Free download. US government work, public domain."
```

Fact keys: `use`, `capacity`, `energy`, `dependencies`, `maintenance`,
`limits`.

Text:

- `## Heading` starts a section and `### Heading` a subsection. The text
  before the first section is the introduction.
- Citations: `[@doe, p. 37]`, or several at once: `[@doe, p. 14; @neh, Priming]`.
  Every statement of fact is cited. A value Applied Commons calculated,
  estimated or assumed says so in words.
- Links to records: `[[centrifugal-pump-magnetic]]` or `[[centrifugal-pump-magnetic|sealless pumps]]`;
  `[[cap:water-lifting]]`, `[[method:aquaculture.circulation_flow]]`,
  `[[pack:AC-BP-WB]]`, `[[system:aquaponics]]`.
- Figures: `![alt text](figures/name.svg "Caption.")` on a line of its own;
  add `{wide}` after it for full width.
- `> ` starts a note; `> **Safety.** …` a safety note.
- Lists (`- `, `1. `), pipe tables, `**bold**`, `*italic*`, and the HTML
  elements `sub`, `sup`, `var` and `div class="eq"` for equations.

The text says what the technology is and how to use it. It does not say
what a record contains, what a review found or how the research was done.

`python3 articles/check_articles.py [--api URL]` checks every article:
header, references, citations, figures and links, and refuses wording
about records.
