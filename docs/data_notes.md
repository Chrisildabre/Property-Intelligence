# Data Alignment Notes

## Known limitation: BOCSAR suburb boundaries vs ABS SA2 boundaries

BOCSAR crime data uses NSW's gazetted suburb/locality names (e.g. "Bondi"),
while ABS population data and our OSM polygons use SA2 statistical areas
(e.g. "Bondi Beach - North Bondi"). These two boundary systems don't align
perfectly — SA2 areas sometimes split or merge what people colloquially
think of as a single suburb.

For this project, we approximate by matching each SA2 to the closest
corresponding BOCSAR suburb name:
- Surry Hills -> Surry Hills (exact match)
- Newtown (NSW) -> Newtown (exact match)
- Bondi Beach - North Bondi -> Bondi (approximate — BOCSAR's "Bondi" 
  may include a slightly different area than the SA2 boundary)

This is a documented simplification. A more precise approach would use
an address-level suburb-to-SA2 concordance file, which was out of scope
for this project's timeline.