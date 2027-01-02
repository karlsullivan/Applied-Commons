# Attribution

AC-BP-RA revision A attribution.

- Design basis, parameter register and documents: Applied Commons. Revision A
  was drafted by an AI research run for independent maintainer review. It is not
  certified by any person or body and carries no warranty.
- Reference design: the Virginia Tech recirculating aquaculture production unit,
  described by Louis A. Helfrich and George Libey (Virginia Tech, Department of
  Fisheries and Wildlife Sciences). Published dimensions and operating figures
  are used as facts; no drawings or text are copied beyond attribution. The
  bulletin is a US public-domain extension publication.
- Canonical process reference: SRAC Publication No. 451, "Recirculating
  Aquaculture Tank Production Systems: An Overview of Critical Considerations"
  (Losordo, Masser and Rakocy, September 1998). Values used are cited, not
  reproduced; see `sources/sources.md` for page-level attribution.
- Assumptions not traceable to a source (electrical protection details,
  confined-space procedure, stand design, metric roundings) are labelled "AC
  adaptation" in `design/parameters.json` and in the design basis, and are open
  to challenge at review. Revision A makes pure-oxygen diffusion mandatory at
  the design stocking density; an air blower is only a reduced-density variant
  whose loads must be re-derived before use (see design basis section 5).
- Licences: this pack is released CERN-OHL-S-2.0 (hardware design content) and
  CC-BY-SA-4.0 (text). Units are metric; imperial figures appear only where the
  published source states them.
