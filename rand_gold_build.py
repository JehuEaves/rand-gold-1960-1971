#!/usr/bin/env python3
"""Build the 1960-1971 South African gold-mining series, provenance and checks (the method notes are written by hand).

Every input number below was read from the source named beside it. Nothing is
interpolated. Derived values are computed here and labelled as derived.

Revision of 10 December 2026: no input value in sections 1-9 was changed. The main
CSV was restructured so that every column names the population it covers, the 1971
Chamber members' output is the derived figure, cost per ounce is split into reported
and derived columns, a splice flag was added, and Check 5 was added. Section 10 adds
what was read for the revision (population footnotes; BIS 39th-42nd Annual Reports).

Final presentation pass of 10 December 2026: the wholly blank column
labour_per_oz_index_primary_producers was dropped from the main CSV (it cannot be
computed; the blank_flag column and the method notes say why), and the file of BIS text
statements was renamed. No value changed, and the provenance and checks output is
byte-for-byte what it was.

Documentation pass of 11 December 2026: seven note rows were added to the provenance
file, one for each labour-per-ounce column of the main CSV. They say that the column
measures an average and not the margin (method notes, 'The margin and the average').
No value changed: the main CSV, the two BIS files and the checks file are byte-for-byte
what they were, and the 408 existing provenance rows are unchanged.
"""
import csv
import io
import os
from pathlib import Path

OUT = Path(os.environ.get("RAND_OUT", "/mnt/user-data/outputs"))   # set RAND_OUT to write elsewhere
YEARS = list(range(1960, 1972))

# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------
IA = "Internet Archive item pub_usgov-minerals-yearbook_"
SRC = {
    "MY60-I": ("U.S. Bureau of Mines, Minerals Yearbook 1960, Vol. I (Metals and Minerals except Fuels), Gold chapter", IA + "1960_1"),
    "MY61-I": ("U.S. Bureau of Mines, Minerals Yearbook 1961, Vol. I, Gold chapter", IA + "1961_1"),
    "MY62-I": ("U.S. Bureau of Mines, Minerals Yearbook 1962, Vol. I, Gold chapter", IA + "1962_1"),
    "MY63-I": ("U.S. Bureau of Mines, Minerals Yearbook 1963, Vol. I, Gold chapter", IA + "1963_1"),
    "MY63-IV": ("U.S. Bureau of Mines, Minerals Yearbook 1963, Vol. IV (Area Reports: International), 'The Mineral Industry of the Republic of South Africa'", IA + "1963_4"),
    "MY64-I": ("U.S. Bureau of Mines, Minerals Yearbook 1964, Vol. I, Gold chapter", IA + "1964_1"),
    "MY64-IV": ("U.S. Bureau of Mines, Minerals Yearbook 1964, Vol. IV, Republic of South Africa chapter", IA + "1964_4"),
    "MY65-I": ("U.S. Bureau of Mines, Minerals Yearbook 1965, Vol. I, Gold chapter", IA + "1965_1"),
    "MY65-IV": ("U.S. Bureau of Mines, Minerals Yearbook 1965, Vol. IV, Republic of South Africa chapter", IA + "1965_4"),
    "MY67-I": ("U.S. Bureau of Mines, Minerals Yearbook 1967, Vol. I-II (Metals, Minerals, and Fuels), Gold chapter", IA + "1967_12"),
    "MY67-IV": ("U.S. Bureau of Mines, Minerals Yearbook 1967, Vol. IV, Republic of South Africa chapter", IA + "1967_4"),
    "MY68-IV": ("U.S. Bureau of Mines, Minerals Yearbook 1968, Vol. IV, Republic of South Africa chapter", IA + "1968_4"),
    "MY69-I": ("U.S. Bureau of Mines, Minerals Yearbook 1969, Vol. I-II, Gold chapter", IA + "1969_12"),
    "MY69-IV": ("U.S. Bureau of Mines, Minerals Yearbook 1969, Vol. IV, Republic of South Africa chapter", IA + "1969_4"),
    "MY70-I": ("U.S. Bureau of Mines, Minerals Yearbook 1970, Vol. I, Gold chapter", IA + "1970_1"),
    "MY70-III": ("U.S. Bureau of Mines, Minerals Yearbook 1970, Vol. III (Area Reports: International), Republic of South Africa chapter", IA + "1970_3"),
    "MY71-III": ("U.S. Bureau of Mines, Minerals Yearbook 1971, Vol. III, Republic of South Africa chapter", IA + "1971_3"),
    "MY72-III": ("U.S. Bureau of Mines, Minerals Yearbook 1972, Vol. III, Republic of South Africa chapter", IA + "1972_3"),
    "MY73-I": ("U.S. Bureau of Mines, Minerals Yearbook 1973, Vol. I, Gold chapter", IA + "1973_1"),
    "LRS95": ("Labour Research Service, 'Appendix 2 to the First Submission of the NUM: Statistical Tables' (Commission of Inquiry to Investigate the Development of a Comprehensive Labour Market Policy), source files dated July 1995", "Rhodes University Digital Archives, file 343ff0fccfcd83e704535eaade465e837f26009c.pdf"),
    "BIS8": ("Bank for International Settlements, 8th Annual Report (1938)", "bis.org/publications/annual-report-1938.pdf"),
    "BIS38": ("Bank for International Settlements, 38th Annual Report (1968)", "bis.org/publications/annual-report-1968.pdf"),
    "BIS39": ("Bank for International Settlements, 39th Annual Report (1969)", "bis.org/publications/annual-report-1969.pdf"),
    "BIS40": ("Bank for International Settlements, 40th Annual Report (1970)", "bis.org/publications/annual-report-1970.pdf"),
    "BIS41": ("Bank for International Settlements, 41st Annual Report (1971)", "bis.org/publications/annual-report-1971.pdf"),
    "BIS42": ("Bank for International Settlements, 42nd Annual Report (1972)", "bis.org/publications/annual-report-1972.pdf"),
    "IMFAR67": ("International Monetary Fund, Annual Report 1967", "imf.org/external/pubs/ft/ar/archive/pdf/ar1967.pdf"),
    "IMFAR69": ("International Monetary Fund, Annual Report 1969", "imf.org/external/pubs/ft/ar/archive/pdf/ar1969.pdf"),
    "MWG": ("Officer & Williamson, 'The Price of Gold, 1257-Present', MeasuringWorth", "measuringworth.com/datasets/gold/"),
    "MWX": ("Officer, 'Dollar-Pound Exchange Rate From 1791', MeasuringWorth", "measuringworth.com/datasets/exchangepound/"),
    "REAL72": ("M. Murphy, review of F. Wilson, Labour in the South African Gold Mines 1911-1969, in Reality (1972)", "sahistory.org.za/sites/default/files/archive-files2/resep72.4.pdf"),
    "P2": ("Paper 2, 'The Value of Gold and the Monetary Expression of Labour Time, 1929-1937', Table 1 and Data Appendix (project draft of 17 Nov 2026 and its calculation script)", "project chat 'Burdekin and Weidenmier research'"),
}

IMG = "page image viewed"
OCR = "OCR text only (not checked against page image)"
TXT = "PDF text layer read through fetch tool"
WEB = "web page read in browser"
FETCH = "web page read through fetch tool"

prov = []  # provenance rows


def P(variable, year, value, unit, src, page, note="", conflict="", concept="", read=IMG, used="yes"):
    doc, loc = SRC[src]
    if read == TXT:
        page = page + " [page number taken from the PDF text layer; may be off by one]"
    prov.append({
        "variable": variable, "year": year, "value": value, "unit": unit,
        "source_document": f"{doc} [{loc}]", "page_or_table": page,
        "extraction_note": note, "conflict_flag": conflict, "concept": concept,
        "read_method": read, "used_in_main_series": used, "source_id": src,
    })


# ---------------------------------------------------------------------------
# 1. Republic of South Africa total gold output (fine troy ounces)
# ---------------------------------------------------------------------------
OUT_TOTAL = {1960: 21383019, 1961: 22941561, 1962: 25491993, 1963: 27431956, 1964: 29111524,
             1965: 30553874, 1966: 30879700, 1967: 30532880, 1968: 31168831, 1969: 31275882,
             1970: 32164107, 1971: 31388631}
for y in (1960, 1961, 1962):
    P("gold_output_republic_total", y, OUT_TOTAL[y], "fine troy oz", "MY62-I", "p. 615, Table 14 (World production of gold, by countries)",
      "Row 'South Africa, Republic of'. 1960 figure also printed in MY 1960 Vol. I p. 520 Table 14 (OCR text).")
for y in (1963, 1964, 1965, 1966, 1967):
    P("gold_output_republic_total", y, OUT_TOTAL[y], "fine troy oz", "MY67-I", "p. 543, Table 14 (World production of gold by countries)",
      "Row 'South Africa, Republic of'. Latest vintage read for these years.")
for y in (1968, 1969, 1970):
    P("gold_output_republic_total", y, OUT_TOTAL[y], "fine troy oz", "MY70-I", "p. 552, Table 14 (Gold: world production)",
      "Row 'South Africa, Republic of'.")
P("gold_output_republic_total", 1971, OUT_TOTAL[1971], "fine troy oz", "MY73-I", "p. 581, Gold: World production by country",
  "Row 'South Africa, Republic of' (1971 column).")
# alternates / conflicts
P("gold_output_republic_total", 1963, 27431573, "fine troy oz", "MY64-I", "p. 531, Table 13", "Earlier vintage; revised to 27,431,956 in MY 1965 and MY 1967.",
  "revised (difference 383 oz)", read=OCR, used="no (superseded)")
P("gold_output_republic_total", 1964, 29137000, "fine troy oz (printed as 29,137 thousand)", "MY65-I", "p. 453, Table 16, row 'Gold recovered' (includes non-Chamber properties)",
  "Mining Journal figure carried in the salient-statistics table; BIS 38th Annual Report (world gold production table, p. 110-111, text layer) also prints 29,137 thousand.",
  "CONFLICT with 29,111,524 in MY 1967 Table 14 (0.09%)", used="no (alternate)")
P("gold_output_republic_total", 1965, 30540000, "fine troy oz (printed as 30,540 thousand)", "BIS38", "p. 110-111, World gold production",
  "BIS figure; MY 1967 Table 14 prints 30,553,874.", "CONFLICT (0.05%)", read=TXT, used="no (alternate)")
P("gold_output_republic_total", 1966, 30869000, "fine troy oz (printed as 30,869 thousand)", "BIS38", "p. 110-111, World gold production",
  "BIS figure; MY 1967 Table 14 prints 30,879,700.", "CONFLICT (0.03%)", read=TXT, used="no (alternate)")
P("gold_output_republic_total", 1967, 30534695, "fine troy oz", "MY69-I", "p. 538, Table 13 (World production of gold by countries)",
  "Later vintage for 1967; BIS 40th-42nd Annual Reports print 30,535 thousand.", "revised (difference 1,815 oz)", read=OCR, used="no (alternate)")
P("gold_output_republic_total", 1970, 32146000, "fine troy oz (printed as 32,146 thousand)", "BIS42", "p. 109 (PDF p. 115), table 'World gold production'",
  "BIS figure (also in the 41st Annual Report's table, p. 123, text layer); MY 1970 Table 14 prints 32,164,107. Page image viewed for the 10 Dec 2026 revision.", "CONFLICT (0.06%)", used="no (alternate)")
P("gold_output_republic_total", 1971, 31398000, "fine troy oz (printed as 31,398 thousand)", "BIS42", "p. 109 (PDF p. 115), table 'World gold production'",
  "BIS figure for the whole of South Africa; the same number is printed as Chamber members' gold in MY 1971 Vol. III Table 7. Page image viewed for the 10 Dec 2026 revision.", "CONFLICT with 31,388,631 in MY 1973 (0.03%)", used="no (alternate)")

# ---------------------------------------------------------------------------
# 2. Chamber of Mines members: gold produced (thousand fine oz)
# ---------------------------------------------------------------------------
CH_GOLD = {1960: 20922, 1961: 22505, 1962: 24918, 1963: 26911, 1964: 28604, 1965: 30102,
           1966: 30427, 1967: 29971, 1968: 30759, 1969: 30892, 1970: 31795, 1971: 31398}
for y in (1960, 1961, 1962):
    P("gold_output_chamber_members", y, CH_GOLD[y], "thousand fine troy oz", "MY63-IV", "p. 1097, Table 6, row 'Gold recovered: Total'",
      "Footnote 7: includes small quantities recovered from old tailings and clean-up, excluded from ore-grade calculations. Table sources: Annual Reports of the Transvaal and Orange Free State Chamber of Mines (1959-62).", used="alternate basis")
P("gold_output_chamber_members", 1963, 27431, "thousand fine troy oz", "MY63-IV", "p. 1097, Table 6, row 'Gold recovered: Total'",
  "1963 column came from a U.S. Consulate airgram and equals the Republic total; superseded by 26,911 in MY 1964 and MY 1965.",
  "CONFLICT with 26,911 (preliminary, wrong coverage)", used="no (superseded)")
for y, s, pg in ((1963, "MY65-IV", "p. 910, Table 5"), (1964, "MY65-IV", "p. 910, Table 5"), (1965, "MY67-IV", "p. 682, Table 5"),
                 (1966, "MY67-IV", "p. 682, Table 5"), (1967, "MY68-IV", "p. 647, Table 8"), (1968, "MY69-IV", "p. 636, salient statistics table"),
                 (1969, "MY70-III", "p. 677, Table 7"), (1970, "MY71-III", "p. 727, Table 7")):
    P("gold_output_chamber_members", y, CH_GOLD[y], "thousand fine troy oz", s, pg + ", row 'Gold produced / Production of gold: Gross weight'",
      "Members of the Transvaal and Orange Free State Chamber of Mines; table source line cites Chamber statistics published in Union Corporation Ltd. report and accounts. Same figure printed in the adjoining edition.", used="alternate basis")
P("gold_output_chamber_members", 1971, 31398, "thousand fine troy oz", "MY71-III", "p. 727, Table 7 (also MY 1972 Vol. III p. 714, Table 8)",
  "As printed. Inconsistent with the same table's yield x tonnage (0.421 x 73,615 = 30,992) and larger than the Republic total in MY 1973 (31,388,631); it equals the BIS figure for total South African output.",
  "CONFLICT: internal inconsistency, coverage unclear", used="no (flagged)")

# ---------------------------------------------------------------------------
# 3. Ore milled, all Chamber members (thousand tons as printed)
# ---------------------------------------------------------------------------
ORE_PRINTED = {1960: 71259, 1961: 73143, 1962: 75779, 1963: 78427, 1964: 79569, 1965: 80027,
               1966: 78250, 1967: 77475, 1968: 78795, 1969: 80690, 1970: 74467, 1971: 73615}
ORE_UNIT = {y: "short" for y in range(1960, 1970)} | {1970: "metric", 1971: "metric"}
ST_PER_MT = 1.1023113
ore_notes = {
    1960: ("MY63-IV", "p. 1097, Table 6, row 'Ore milled' (thousand short tons)", "Same figure in MY 1960 Vol. I p. 525 Table 16 and MY 1962 Vol. I p. 620 Table 15 (page images)."),
    1961: ("MY63-IV", "p. 1097-1098, Table 6, row 'Ore milled'", "Footnote 6: includes 5,778 thousand tons milled by primarily uranium producers."),
    1962: ("MY63-IV", "p. 1097-1098, Table 6, row 'Ore milled'", "Footnote 6: includes 4,973 thousand tons milled by primarily uranium producers."),
    1963: ("MY65-IV", "p. 910, Table 5, row 'Ore milled' (thousand short tons)", "MY 1963 Vol. IV Table 6 footnote 6: includes 4,778 thousand tons milled by primarily uranium producers."),
    1964: ("MY65-IV", "p. 910, Table 5, row 'Ore milled' (thousand short tons)", "Also MY 1964 Vol. IV p. 932 Table 6."),
    1965: ("MY67-IV", "p. 682, Table 5, row 'Ore milled' (thousand short tons)", "Also MY 1965 Vol. IV p. 910."),
    1966: ("MY67-IV", "p. 682, Table 5, row 'Ore milled' (thousand short tons)", "Also MY 1967 Vol. I-II p. 544 Table 15."),
    1967: ("MY68-IV", "p. 647, Table 8, row 'Ore milled' (thousand short tons)", "Also MY 1967 Vol. IV p. 682."),
    1968: ("MY69-IV", "p. 636, salient statistics table, row 'Ore milled' (thousand short tons)", "Also MY 1968 Vol. IV p. 647."),
    1969: ("MY69-IV", "p. 636, salient statistics table, row 'Ore milled' (thousand short tons)", "MY 1970 Vol. III p. 677 revises this to 73,202, which is the metric equivalent (80,690 x 0.907185 = 73,201) although that table still labels the row 'thousand short tons'."),
    1970: ("MY71-III", "p. 727, Table 7, row 'Ore milled' (thousand tons)", "Treated as METRIC tons (see 1969 note); converted to short tons at 1.1023113. Also MY 1970 Vol. III p. 677."),
    1971: ("MY71-III", "p. 727, Table 7, row 'Ore milled' (thousand tons)", "Treated as METRIC tons; converted to short tons at 1.1023113. Also MY 1972 Vol. III p. 714."),
}
for y in YEARS:
    s, pg, n = ore_notes[y]
    P("ore_milled_all_chamber_members", y, ORE_PRINTED[y], f"thousand {ORE_UNIT[y]} tons (as printed)", s, pg, n,
      "UNIT BREAK: source switches to metric tons" if y == 1970 else "")

# Ore milled, primary gold producers basis (excludes primarily uranium producers from 1961)
ORE_PG = {1960: 71259, 1961: 67365, 1962: 70805, 1963: 73649}
P("ore_milled_primary_gold_producers", 1960, 71259, "thousand short tons", "MY60-I", "p. 525, Table 16", "No exclusion of uranium producers in 1960; same as all-members figure.", used="alternate basis")
P("ore_milled_primary_gold_producers", 1961, 67365, "thousand short tons", "MY62-I", "p. 620, Table 15 (also MY 1961 Vol. I p. 616 Table 16)", "Table 15 footnote 1: excludes primary uranium producers. Equals 73,143 - 5,778.", "DEFINITION BREAK 1960/61", used="alternate basis")
P("ore_milled_primary_gold_producers", 1962, 70805, "thousand short tons", "MY62-I", "p. 620, Table 15", "Excludes primary uranium producers. 75,779 - 4,973 = 70,806.", used="alternate basis")
P("ore_milled_primary_gold_producers", 1963, 73649, "thousand short tons", "MY65-I", "p. 453, Table 16 (also MY 1963 Vol. I p. 571)", "Excludes primary uranium producers. 78,427 - 4,778 = 73,649.", used="alternate basis")

# BIS 38th Annual Report table (primary gold producers, old/new mines)
BIS = {  # year: (old_tons, old_yield, old_oz, old_profit, old_ppo, new_tons, new_yield, new_oz, new_profit, new_ppo)
    1962: (30.6, 4.02, 6.1, 41.9, 6.9, 40.2, 9.08, 18.3, 343.5, 18.8),
    1963: (28.6, 4.06, 5.8, 36.5, 6.3, 45.0, 9.13, 20.5, 382.5, 18.7),
    1964: (26.7, 4.13, 5.5, 33.1, 6.0, 48.2, 9.34, 22.5, 414.1, 18.4),
    1965: (24.8, 4.24, 5.3, 26.5, 5.0, 51.1, 9.48, 24.3, 427.1, 17.6),
    1966: (22.1, 4.37, 4.8, 21.9, 4.6, 52.8, 9.49, 25.1, 431.4, 17.2),
    1967: (21.2, 4.32, 4.6, 17.0, 3.7, 53.9, 9.31, 25.1, 413.3, 16.5),
}
bis_tot = {}
for y, r in BIS.items():
    tons = r[0] + r[5]
    yld = (r[0] * r[1] + r[5] * r[6]) / tons
    bis_tot[y] = (tons, yld)
    P("ore_milled_primary_gold_producers", y, round(tons, 1), "million tons (sum of old + new mines)", "BIS38", "p. 111 (PDF p. 117), 'Operating results of the South African gold-mining industry'",
      "Footnote 1: Chamber members, primary gold producers only (about 97 per cent of total South African production). 1967 marked 'estimates'.",
      "", read=IMG, used="alternate basis (1964-67)" if y >= 1964 else "cross-check")
    P("yield_primary_gold_producers", y, round(yld, 3), "dwt per ton (tonnage-weighted mean of old and new mines; derived)", "BIS38", "p. 111 (PDF p. 117), same table",
      "Derived from the two rows of the BIS table.", "", read=IMG, used="alternate basis (1964-67)" if y >= 1964 else "cross-check")

# ---------------------------------------------------------------------------
# 4. Yield per ton as reported (troy oz per ton)
# ---------------------------------------------------------------------------
YIELD_ALL = {1960: 0.2932, 1963: 0.3430, 1964: 0.3595, 1965: 0.3760, 1966: 0.3888, 1967: 0.3868,
             1968: 0.3905, 1969: 0.383, 1970: 0.427, 1971: 0.421}  # 1970-71 per metric ton
YIELD_PG = {1960: 0.2932, 1961: 0.3253, 1962: 0.3443, 1963: 0.358}
P("yield_all_chamber_members", 1960, 0.2932, "troy oz per short ton", "MY63-IV", "p. 1097, Table 6, row 'Gold recovered: Total per ton of ore milled'",
  "MY 1960 Vol. I p. 525 prints .293. In 1960 no producers were excluded, so the two bases coincide.")
P("yield_primary_gold_producers", 1961, 0.3253, "troy oz per short ton", "MY63-IV", "p. 1097, Table 6", "Footnote 8: excludes primarily uranium producers. MY 1962 Vol. I p. 620 prints .325; MY 1961 Vol. I p. 616 prints '.130' (evident misprint).", "DEFINITION BREAK 1960/61", used="alternate basis")
P("yield_primary_gold_producers", 1962, 0.3443, "troy oz per short ton", "MY63-IV", "p. 1097, Table 6", "Footnote 8: excludes primarily uranium producers. MY 1962 Vol. I p. 620 prints .344.", used="alternate basis")
P("yield_primary_gold_producers", 1963, 0.358, "troy oz per short ton", "MY65-I", "p. 453, Table 16 (also MY 1963 Vol. I p. 571)", "Excludes primary uranium producers.", used="alternate basis")
for y, s, pg in ((1963, "MY65-IV", "p. 910, Table 5"), (1964, "MY65-IV", "p. 910, Table 5"), (1965, "MY67-IV", "p. 682, Table 5"),
                 (1966, "MY67-IV", "p. 682, Table 5"), (1967, "MY68-IV", "p. 647, Table 8"), (1968, "MY68-IV", "p. 647, Table 8"),
                 (1969, "MY69-IV", "p. 636, salient statistics table")):
    P("yield_all_chamber_members", y, YIELD_ALL[y], "troy oz per short ton", s, pg + ", row 'Per ton of ore milled'", "All Chamber members.")
P("yield_all_chamber_members", 1968, 0.389, "troy oz per short ton", "MY69-IV", "p. 636, salient statistics table", "Marked 'r' (revised) in MY 1969; gold/tons in the same table = 0.3904.", "revised (-0.4%)", used="no (alternate)")
P("yield_all_chamber_members", 1970, 0.427, "troy oz per ton (metric)", "MY71-III", "p. 727, Table 7", "Per metric ton (see ore-milled note). MY 1970 Vol. III p. 677 revises 1969 to 0.422 per metric ton.", "UNIT BREAK")
P("yield_all_chamber_members", 1971, 0.421, "troy oz per ton (metric)", "MY71-III", "p. 727, Table 7 (also MY 1972 Vol. III p. 714: .421)", "Per metric ton.")
P("yield_all_chamber_members", 1965, 7.518, "dwt per ton", "IMFAR67", "p. 115", "IMF text: average grade rose from 7.518 dwt (1965) to 7.776 dwt (1966). Cross-check on MY (0.3760 oz = 7.520 dwt).", "", read=TXT, used="cross-check")
P("yield_all_chamber_members", 1966, 7.776, "dwt per ton", "IMFAR67", "p. 115", "Cross-check on MY (0.3888 oz = 7.776 dwt).", "", read=TXT, used="cross-check")

# ---------------------------------------------------------------------------
# 5. Employment: average number of employees in service, Chamber gold mines
# ---------------------------------------------------------------------------
EUR = {1960: 49688, 1961: 49150, 1962: 48640, 1963: 47352, 1964: 45774, 1965: 44098,
       1966: 43439, 1967: 42296, 1968: 40491, 1969: 39660, 1970: 38845, 1971: 37614}
AFR = {1960: 387577, 1961: 399000, 1962: 392730, 1963: 381440, 1964: 380949, 1965: 375329,
       1966: 370469, 1967: 361893, 1968: 368135, 1969: 364151, 1970: 378101, 1971: 379171}
P("europeans_employed_in_service", 1960, 49688, "persons", "LRS95", "printed p. 74 (PDF p. 13), table 'White wages in gold mining compared with manufacturing 1911-1994', column 'Gold: Chamber actual payments - No. of whites employed'",
  "Source label 'whites'. Benchmark-year table (1951, 1955, 1960, 1965, 1970-). Its 1960 wage bills equal those in MY 1963 Vol. IV Table 6.")
P("africans_employed_in_service", 1960, 387577, "persons", "LRS95", "printed p. 69 (PDF p. 8), table 'Black wages in gold mining 1911-1994', column 'No. of blacks employed'",
  "Source label 'blacks'.")
P("europeans_employed_in_service", 1961, 49150, "persons", "MY61-I", "p. 615, South Africa paragraph", "Source label 'Europeans'; rounded figure in running text.")
P("africans_employed_in_service", 1961, 399000, "persons", "MY61-I", "p. 615, South Africa paragraph", "Source label 'Africans'; rounded figure in running text.")
P("europeans_employed_in_service", 1962, 48640, "persons", "MY62-I", "p. 619, South Africa paragraph", "Source label 'Europeans'; rounded to 10.")
P("africans_employed_in_service", 1962, 392730, "persons", "MY62-I", "p. 619, South Africa paragraph", "Source label 'Africans'. The Internet Archive OCR text reads 399,730; the page image reads 392,730.")
emp_src = {1963: ("MY65-IV", "p. 910, Table 5"), 1964: ("MY65-IV", "p. 910, Table 5"), 1965: ("MY67-IV", "p. 682, Table 5"),
           1966: ("MY67-IV", "p. 682, Table 5"), 1967: ("MY68-IV", "p. 647, Table 8"), 1968: ("MY69-IV", "p. 636, salient statistics table"),
           1969: ("MY70-III", "p. 677, Table 7"), 1970: ("MY71-III", "p. 727, Table 7"), 1971: ("MY72-III", "p. 714, Table 8")}
for y, (s, pg) in emp_src.items():
    P("europeans_employed_in_service", y, EUR[y], "persons", s, pg + ", 'Average number of employees in service: Whites'",
      "Members of the Chamber of Mines; same figure in the adjoining edition's table.",
      "CONFLICT with 38,745 in LRS95" if y == 1970 else "")
    P("africans_employed_in_service", y, AFR[y], "persons", s, pg + ", 'Average number of employees in service: Nonwhites'",
      "Source label 'Nonwhites'; treated as the African series (LRS95 prints the same numbers for 1965, 1970, 1971 as 'blacks')." + (" Marked 'r' (revised)." if y == 1964 else ""))
P("africans_employed_in_service", 1964, 380749, "persons", "MY64-IV", "p. 932, Table 6", "First print; revised to 380,949 in MY 1965 (MY 1964 Vol. I p. 533 text gives 380,950).", "revised (difference 200)", used="no (superseded)")
P("europeans_employed_in_service", 1970, 38745, "persons", "LRS95", "printed p. 74 (PDF p. 13)", "LRS figure; internally consistent with its wage bill and average (167,744 / 38,745 = 4,329).", "CONFLICT with 38,845 in MY 1970 and MY 1971 (difference 100)", used="no (alternate)")
for y, e, a in ((1965, 44098, 375329), (1971, 37614, 379171)):
    P("europeans_employed_in_service", y, e, "persons", "LRS95", "printed p. 74 (PDF p. 13)", "Agrees with Minerals Yearbook.", used="cross-check")
    P("africans_employed_in_service", y, a, "persons", "LRS95", "printed p. 69 (PDF p. 8)", "Agrees with Minerals Yearbook.", used="cross-check")
P("africans_employed_in_service", 1970, 378101, "persons", "LRS95", "printed p. 69 (PDF p. 8)", "Agrees with Minerals Yearbook.", used="cross-check")

# persons at work (different concept), 1960-62
AT_WORK = {1960: (42977, 379212), 1961: (42691, 390785), 1962: (41459, 384971)}
for y, (e, a) in AT_WORK.items():
    P("europeans_at_work", y, e, "persons", "MY63-IV", "p. 1097, Table 6, 'Labor (average number of persons at work): Europeans (whites)'",
      "Different concept from 'employees in service' (about 13-15% lower for whites, 2% lower for Africans).", "CONCEPT DIFFERS from in-service series", used="alternate concept")
    P("non_europeans_at_work", y, a, "persons", "MY63-IV", "p. 1097, Table 6, 'Non-Europeans (nonwhites)'",
      "Different concept from 'employees in service'.", "CONCEPT DIFFERS from in-service series", used="alternate concept")

# ---------------------------------------------------------------------------
# 6. Wage bills (thousand rand) and per-capita ratio
# ---------------------------------------------------------------------------
WB = {1960: (119087, 55494, "MY63-IV", "p. 1097, Table 6, 'Salaries, wages, and allowances'"),
      1961: (121738, 58237, "MY63-IV", "p. 1097, Table 6, 'Salaries, wages, and allowances'"),
      1962: (123613, 58418, "MY63-IV", "p. 1097, Table 6, 'Salaries, wages, and allowances'"),
      1965: (135805, 66099, "LRS95", "printed pp. 74 and 69, 'Total cash wages (nominal) R'000'"),
      1970: (167744, 78576, "LRS95", "printed pp. 74 and 69, 'Total cash wages (nominal) R'000'"),
      1971: (174270, 83871, "LRS95", "printed pp. 74 and 69, 'Total cash wages (nominal) R'000'")}
for y, (w, a, s, pg) in WB.items():
    extra = " Same 1960 figures in LRS95." if y == 1960 else ""
    P("wage_bill_europeans", y, w, "thousand rand", s, pg, "Chamber of Mines gold mines." + extra, used="sensitivity")
    P("wage_bill_africans", y, a, "thousand rand", s, pg, "Chamber of Mines gold mines; cash wages (payments in kind not included)." + extra, used="sensitivity")
P("white_to_african_per_capita_cash_earnings_ratio", 1969, 20.1, "ratio", "REAL72", "p. 7",
  "Ratio quoted from Wilson (1972) by the reviewer; rounded; Wilson's own table was not read.", "secondary quotation", read=TXT, used="sensitivity")

# ---------------------------------------------------------------------------
# 7. Working costs
# ---------------------------------------------------------------------------
C1 = "working_cost_1960s_definition"
COST_NOTE = ("Chamber 'working costs'. MY 1963 Vol. IV Table 6 footnote 10: exclusive of costs of treatment of uranium-bearing slimes and of production of sulfuric acid; "
             "footnote 8: excludes primarily uranium producers (from 1961).")
# rand figures, 1960-63
COST_R_TOT = {1960: 331705, 1961: 340148, 1962: 367392, 1963: 392975}
COST_R_TON = {1960: 4.65, 1961: 5.04, 1962: 5.18, 1963: 5.33}
COST_R_OZ = {1960: 15.80, 1961: 15.45, 1962: 15.03, 1963: 14.91}
for y in (1960, 1961, 1962, 1963):
    P("working_cost_total", y, COST_R_TOT[y], "thousand rand", "MY63-IV", "p. 1097, Table 6, 'Working costs: Total'", COST_NOTE + (" 1959-60 officially reported in SA pounds, converted in the source at 2 rand per pound." if y == 1960 else ""),
      "DEFINITION BREAK 1960/61 (uranium producers excluded from 1961)" if y == 1961 else "", C1)
    P("working_cost_per_ton_milled", y, COST_R_TON[y], "rand per short ton", "MY63-IV", "p. 1097, Table 6, 'Total per ton of ore milled'", COST_NOTE, "", C1)
    P("working_cost_per_oz", y, COST_R_OZ[y], "rand per fine oz", "MY63-IV", "p. 1097, Table 6, 'Total per ounce of gold produced'", COST_NOTE, "", C1)
# dollar figures (converted in source at R1 = US$1.40), 1960-67
COST_D_TOT = {1960: 464386, 1961: 476208, 1962: 514348, 1963: 550166, 1964: 575870, 1965: 610464, 1966: 630861, 1967: 647593}
COST_D_TON = {1960: 6.51, 1961: 7.06, 1962: 7.25, 1963: 7.47, 1964: 7.69, 1965: 8.04, 1966: 8.43, 1967: 8.61,
              1968: 8.81, 1969: 8.97, 1970: 10.28, 1971: 11.03}
COST_D_OZ = {1960: 22.13, 1961: 21.63, 1962: 21.05, 1963: 20.87, 1964: 20.57, 1965: 20.69, 1966: 21.11, 1967: 21.81}
dsrc = {1960: ("MY60-I", "p. 525, Table 16"), 1961: ("MY61-I", "p. 616, Table 16"), 1962: ("MY62-I", "p. 620, Table 15"),
        1963: ("MY65-I", "p. 453, Table 16"), 1964: ("MY65-I", "p. 453, Table 16"), 1965: ("MY67-I", "p. 544, Table 15"),
        1966: ("MY67-I", "p. 544, Table 15"), 1967: ("MY67-I", "p. 544, Table 15")}
for y, (s, pg) in dsrc.items():
    used = "cross-check (rand figures used)" if y <= 1963 else "yes"
    P("working_cost_total", y, COST_D_TOT[y], "thousand US dollars (converted in source from rand at R1 = US$1.40)", s, pg + ", 'Working cost(s)'",
      "Salient statistics of the gold mining industry; table source: Transvaal Chamber of Mines (1960-61 editions) / The Mining Journal, London (1962-67 editions). Excludes primary uranium producers from 1961.", "", C1, used=used)
    P("working_cost_per_ton_milled", y, COST_D_TON[y], "US dollars per short ton", s, pg + ", 'Working cost(s) per ton'", "", "", C1, used=used)
    P("working_cost_per_oz", y, COST_D_OZ[y], "US dollars per fine oz", s, pg + ", 'Working cost(s) per ounce of gold'", "MY 1962 and MY 1963 print 22.12 for 1960." if y == 1960 else "", "", C1, used=used)
P("working_cost_total", 1961, 460068, "thousand US dollars", "MY62-I", "p. 620, Table 15 (also MY 1963 Vol. I p. 571, Table 16)",
  "Marked 'revised figure'. Inconsistent with the unrevised cost per ton in the same column (7.06 x 67,365 = 475,597) and with the rand total (340,148 x 1.40 = 476,207).",
  "CONFLICT with 476,208 in MY 1961 (-3.4%)", C1, used="no (alternate)")
P("working_cost_per_ton_milled", 1968, 8.81, "US dollars per short ton", "MY69-IV", "p. 635, Gold section text", "Text: average working cost per ton of ore milled was $8.81 in 1968 and $8.97 in 1969. MY 1968 Vol. IV p. 645 gives the same 1968 figure and $8.61 for 1967.", "", C1)
P("working_cost_per_ton_milled", 1969, 8.97, "US dollars per short ton", "MY69-IV", "p. 635, Gold section text", "", "", C1)
P("working_cost_per_ton_milled", 1970, 10.28, "US dollars per ton (metric, inferred)", "MY71-III", "p. 727, Gold section text",
  "Text: working costs averaged $11.03 per ton milled in 1971, compared with $10.28 in 1970; the same passage gives tonnage milled as 73.6 and 74.5 million tons, i.e. the metric figures. Unit not stated. MY 1970 Vol. III p. 676 says costs 'rose nearly $0.20 per ton milled' in 1970, whereas $8.97 per short ton (1969) to $10.28 per metric ton (1970) is +$0.36 per short ton.",
  "UNIT BREAK; CONFLICT with MY 1970 statement on the size of the 1970 rise", C1)
P("working_cost_per_ton_milled", 1971, 11.03, "US dollars per ton (metric, inferred)", "MY71-III", "p. 727, Gold section text",
  "Internet Archive OCR text reads 11.08; the page image reads 11.03. BIS 42nd Annual Report p. 110 (page image): working costs per ton of ore milled up about 7.5 per cent in 1971 (11.03/10.28 = +7.3%).", "", C1)
P("working_cost_per_oz", 1968, "+3%", "change on 1967", "IMFAR69", "pp. 127-128", "IMF text: working costs per fine ounce rose 3 per cent in 1968 (no level given). 21.81 x 1.03 = $22.46.", "", C1, read=TXT, used="cross-check")
# Page references and read method corrected in the 10 Dec 2026 revision: the printed page numbers and the figures
# were re-read from the page images (first read through the fetch tool, which gave pages one or two too high).
for y, pr, pf, s, pg in ((1968, 35.4, 13.3, "BIS40", "p. 109 (PDF p. 115)"), (1969, 37.1, 14.0, "BIS40", "p. 109 (PDF p. 115)"),
                         (1969, 37.9, 14.9, "BIS41", "p. 123 (PDF p. 129)"), (1970, 36.5, 12.9, "BIS41", "p. 123 (PDF p. 129)"),
                         (1970, 36.20, 12.40, "BIS42", "p. 110 (PDF p. 116)"), (1971, 40.40, 14.17, "BIS42", "p. 110 (PDF p. 116)")):
    excl = " (text: excluding profits from uranium)" if s in ("BIS40", "BIS41") else " (text does not say whether uranium profits are excluded)"
    P("working_cost_per_oz_implied_price_minus_profit", y, round(pr - pf, 2), "US dollars per fine oz (derived)", s, pg,
      f"BIS text: average price received ${pr} per oz, average profit ${pf} per oz{excl}; difference shown. Not a reported cost figure."
      + (" The 1969 profit is printed as '$14'." if (s, y) == ("BIS40", 1969) else ""),
      "derived; two BIS vintages differ for 1969 and 1970" if y in (1969, 1970) else "derived", C1, used="cross-check")

# ---------------------------------------------------------------------------
# 8. Prices and exchange rates
# ---------------------------------------------------------------------------
LONDON_USD = {1960: 35.28, 1961: 35.15, 1962: 35.10, 1963: 35.09, 1964: 35.09, 1965: 35.13, 1966: 35.17, 1967: 35.19,
              1968: 38.69, 1969: 41.09, 1970: 35.94, 1971: 40.80}
OFFICIAL = {y: 35.00 for y in YEARS}
USD_PER_GBP_MW = {1960: 2.81, 1961: 2.80, 1962: 2.81, 1963: 2.80, 1964: 2.79, 1965: 2.80, 1966: 2.79, 1967: 2.75,
                  1968: 2.39, 1969: 2.39, 1970: 2.40, 1971: 2.44}
REALIZED = {1963: 35.03, 1964: 35.13, 1965: 35.13, 1966: 35.20, 1967: 35.22, 1968: 35.34, 1969: 37.17, 1970: 36.18, 1971: 40.40}
for y in YEARS:
    P("gold_price_london_market_usd", y, LONDON_USD[y], "US dollars per fine oz, annual average", "MWG", "table 'London Market Price' (U.S. $ from 1950)",
      "Site note: average of the daily London PM fix (from kitco.com). " + ("London market closed 15 March-1 April 1968 and gold pool ended; from 1968 this is the free-market price (two-tier system from 18 March 1968)." if y == 1968 else ""),
      "", read=WEB)
    P("gold_price_us_official_usd", y, 35.00, "US dollars per fine oz, end of year", "MWG", "table 'U.S. Official Price'", "", "", read=WEB)
    P("usd_per_gbp", y, USD_PER_GBP_MW[y], "US dollars per pound sterling", "MWX", "result table", "Displayed to two decimals; page does not state whether annual average.", "", read=WEB,
      used="yes" if y >= 1967 else "London sterling price only")
rsrc = {1963: ("MY65-IV", "p. 910, Table 5"), 1964: ("MY65-IV", "p. 910, Table 5"), 1965: ("MY67-IV", "p. 682, Table 5"), 1966: ("MY67-IV", "p. 682, Table 5"),
        1967: ("MY68-IV", "p. 647, Table 8"), 1968: ("MY69-IV", "p. 636"), 1969: ("MY70-III", "p. 677, Table 7"), 1970: ("MY71-III", "p. 727, Table 7"), 1971: ("MY72-III", "p. 714, Table 8")}
for y, (s, pg) in rsrc.items():
    n = "Chamber members' average realized price."
    if y in (1963, 1964, 1965, 1966, 1967):
        n += " Table footnote gives the rand figure: " + {1963: "25.02", 1964: "25.09", 1965: "25.09", 1966: "25.14", 1967: "25.16"}[y] + " rand."
    if y == 1968:
        n += " Marked revised; MY 1968 Vol. IV p. 647 first printed $35.04."
    if y >= 1969:
        n += " Includes premiums from private (free-market) sales."
    P("gold_price_realized_by_chamber_members_usd", y, REALIZED[y], "US dollars per fine oz", s, pg + ", 'Average realized gold price per ounce'", n, "revised" if y == 1968 else "")

P("usd_per_rand_conversion_used_by_source", 1970, 1.40, "US dollars per rand", "MY70-III", "p. 661, footnote 3",
  "Source converts rand to dollars at R1 = US$1.40. Same note in MY 1967 Vol. IV p. 671, MY 1969 Vol. IV p. 624, MY 1971 Vol. III p. 713. Confirmed arithmetically: 464,386 / 331,705 = 1.4000 (1960); 550,166 / 392,975 = 1.4000 (1963). Applied to all years 1960-71.",
  "", read=OCR)
P("rand_per_sa_pound", 1960, 2, "rand per South African pound", "MY63-IV", "p. 1083, table footnote",
  "Footnote: 1958-60 values were reported officially in South African pounds, converted in the source at 1 South African pound = 2 rands.")

# ---------------------------------------------------------------------------
# 9. Paper 2 base values and 1930s cross-checks
# ---------------------------------------------------------------------------
P2_AFR29, P2_EUR29, P2_OUT29 = 184.3, 21.5, 10.3          # thousands, thousands, million oz
P2_BASE = (P2_AFR29 + P2_EUR29) / P2_OUT29                 # workers per 1,000 oz, 1929
K = 11.2
P2_BASE_W = (P2_AFR29 + K * P2_EUR29) / P2_OUT29
P2_1937 = dict(afr=303.087, eur=38.327, out=11.735, tons=53.1, grade=4.3)
P2_1936 = dict(afr=313.0, eur=37.0, out=11.339)
P("paper2_base_workers_per_1000oz", 1929, round(P2_BASE, 4), "workers per 1,000 fine oz", "P2", "Table 1 and calculation script", "(184.3 + 21.5) / 10.3; European figure is Paper 2's assumed midpoint.", "", read="project chat")
P("paper2_workers_per_1000oz", 1937, round((P2_1937['afr'] + P2_1937['eur']) / P2_1937['out'], 4), "workers per 1,000 fine oz", "P2", "Table 1 and calculation script", "(303.087 + 38.327) / 11.735; index 145.6 (printed 146).", "", read="project chat")
P("gold_output_union_total", 1937, 11733, "thousand fine oz", "BIS8", "p. 38, World gold production", "For the splice check.", "", read=TXT, used="splice check")
BIS1930S = {  # year: (million tons crushed, grade dwt, grade per mille, working cost shillings, pence)
    1932: (35.2, 6.47, 0.00990, 19, 3), 1933: (37.2, 5.84, 0.00894, 19, 5), 1934: (40.1, 5.15, 0.00788, 19, 6),
    1935: (44.6, 4.73, 0.00724, 18, 11), 1936: (48.6, 4.57, 0.00699, 18, 10), 1937: (51.1, 4.46, 0.00683, 18, 11)}
for y, (t, g, pm, sh, d) in BIS1930S.items():
    pg = "p. 40 (PDF p. 38), table 'Transvaal Gold Mines'"
    P("ore_crushed_transvaal", y, t, "million tons", "BIS8", pg, "For the splice check." + (" Paper 2 has 53.1 for 1937." if y == 1937 else ""),
      "CONFLICT with Paper 2 (53.1)" if y == 1937 else "", used="splice check")
    P("grade_transvaal", y, g, "dwt per ton", "BIS8", pg,
      f"Same table prints 'grade per mille' {pm:.5f}, which corresponds to a ton of 2,240 lb (a 2,000 lb ton would give {g*1.55517/907184.74*1000:.5f})." + (" Paper 2 has 4.3 for 1937." if y == 1937 else ""),
      "CONFLICT with Paper 2 (4.3); ton definition ambiguous" if y == 1937 else "ton definition ambiguous", used="splice check")
    P("working_cost_per_ton_crushed", y, round(sh + d / 12, 4), f"shillings per ton (printed {sh}s {d}d)", "BIS8", pg, "Transvaal gold mines; working costs per ton of ore crushed.", "", "1930s_definition", used="splice check")
P("africans_employed", 1936, 310073, "persons", "LRS95", "printed p. 69 (PDF p. 8)", "Chamber series benchmark year; for the splice check.", "", used="splice check")
P("europeans_employed", 1936, 32480, "persons", "LRS95", "printed p. 74 (PDF p. 13)", "Chamber series benchmark year; Paper 2 has 37,000 for 1936.", "CONFLICT with Paper 2 (37,000)", used="splice check")
P("wage_bill_europeans", 1936, 28659, "thousand rand", "LRS95", "printed p. 74 (PDF p. 13)", "For comparison with Paper 2's 1934 ratio.", "", used="splice check")
P("wage_bill_africans", 1936, 21174, "thousand rand", "LRS95", "printed p. 69 (PDF p. 8)", "For comparison with Paper 2's 1934 ratio.", "", used="splice check")

# ---------------------------------------------------------------------------
# 10. Added in the revision of 10 December 2026 (nothing above this line was re-collected)
# ---------------------------------------------------------------------------
PDFJS = "PDF text layer searched in full in the browser; gold-section page image viewed"

# 10a. Which mines each printed series covers (re-read from the page images)
P("population_of_series", 1961, "all Chamber members, including 5 primarily uranium producers",
  "coverage of the employment, wage-bill, ore-milled and gold-recovered rows", "MY63-IV", "pp. 1097-1098, Table 6, footnotes 1 and 8",
  "Table title: salient statistics of gold and uranium production by members of the Chamber. Footnote 1, on the 1961-63 'Number of mines producing gold': includes 5 mines that were primarily uranium producers. "
  "Footnote 6: the ore-milled row includes ore milled by primarily uranium producers. Footnote 8 ('Excludes primarily uranium producers') marks the yield and working-cost rows. "
  "The labour rows (average number of persons at work) and the salaries-and-wages rows carry no such mark, like the gold-recovered total, which is all members (22,505 / 73,143 is not the footnote-8 yield). "
  "The chapter text on p. 1097 describes the table as exclusive of mines primarily producing uranium; that is true only of the rows marked with footnote 8. "
  "Arithmetic: persons at work +2.7% in 1961, all-members ore milled +2.6%, primary-producer ore milled -5.5%. Read as: employment and wages cover all members, costs cover primary gold producers.",
  "coverage of the labour rows is not stated in so many words; read from the footnote marks and the arithmetic", used="population basis")
P("population_of_series", 1967, "all Chamber members",
  "coverage of the 1963-71 employment, ore-milled, gold-produced, yield and realized-price rows", "MY67-IV", "p. 682, Table 5 (title and row labels)",
  "Table title: salient statistics of gold and uranium production by members of the Transvaal and Orange Free State Chamber of Mines. Employees in service (Whites, Nonwhites) are rows of this table; "
  "no row excludes uranium producers. The 1963-71 figures were read from this table and its counterparts in the adjoining editions.", "", used="population basis")
P("population_of_series", 1962, "primary gold producers (primary uranium producers excluded)",
  "coverage of the ore-milled, yield and working-cost rows", "MY62-I", "p. 620, Table 15, footnote 1 (on the 1961 and 1962 column heads)",
  "Rows: ore milled, gold recovered, gold recovered per ton, working revenue, working cost, cost per ton, cost per ounce, working profit, uranium profits, dividends. There is NO employment row. "
  "Source line: The Mining Journal (London).", "", used="population basis")
P("population_of_series", 1966, "primary gold producers for the working-cost rows only",
  "coverage of the working-cost rows", "MY67-I", "p. 544, Table 15, footnote 2",
  "Footnote 2 reads 'Excludes primary uranium producers'. In this edition the ore-milled row prints the all-members tonnage (80,027; 78,250; 77,475) and the yield row the all-members yield, "
  "and 'gold recovered' includes non-Chamber producers (footnote 1). There is NO employment row.", "", used="population basis")

# 10b. A printed gold figure that looks like primary producers' output but is not
for _y, _v in ((1961, 22395), (1962, 24991)):
    P("gold_recovered_excl_primary_uranium_producers_incl_non_chamber", _y, _v, "thousand fine troy oz", "MY62-I", "p. 620, Table 15, row 'Gold recovered'",
      "The column excludes primary uranium producers (footnote 1) but this row includes non-Chamber of Mines properties (footnote 3)"
      + ("; marked 'revised figure' (footnote 4)" if _y == 1961 else "")
      + ". It is not the Chamber primary gold producers' output, and the table's own cost per ounce is not working cost divided by this figure. "
        "Not used; recorded because no gold figure for Chamber primary gold producers is printed.",
      "COVERAGE DIFFERS from every series in the main file", used="no (different coverage)")

# 10c. BIS Annual Reports after the 38th: is the old/new mines table there, and what does the text say?
BIS_SEARCH = [  # source, data year the report would have added, PDF pages, where the South African passage is, what it is
    ("BIS38", 1967, 197, "p. 111 (PDF p. 117); listed in the contents (PDF p. 5)", "yes", "Control: the search finds the table here."),
    ("BIS39", 1968, 195, "pp. 104-105 (PDF pp. 110-111)", "no", "The South African passage is running text; the only table on these pages is 'World gold production'."),
    ("BIS40", 1969, 204, "p. 109 (PDF p. 115)", "no", "The South African passage is one paragraph of running text under the 'World gold production' table."),
    ("BIS41", 1970, 206, "p. 123 (PDF p. 129)", "no", "The South African passage is one paragraph of running text under the 'World gold production' table."),
    ("BIS42", 1971, 204, "pp. 109-110 (PDF pp. 115-116)", "no", "The South African passage is running text; it says nothing about older or newer mines."),
]
for _s, _y, _n, _pg, _ans, _note in BIS_SEARCH:
    P("bis_operating_results_table_present", _y, _ans, "yes/no (year = the data year the report would have added)", _s, _pg,
      f"All {_n} PDF pages' text layer searched, spaces ignored, for: operating results; old/older mines; new/newer mines; ore milled; dwt; gold-mining; "
      "newer goldfields; older areas/goldfields; marginal mines; profit(s) per ounce. " + _note, "", read=PDFJS, used="search result")

BIS_TEXT = [  # data year, group as worded in the source, measure, value, unit, comparison given in the text, source, page, note, relation to the 1962-67 table
    (1968, "newer goldfields", "share of total South African production", "85", "per cent", "82 in 1967", "BIS39", "p. 104 (PDF p. 110)",
     "", "different: a share of all South African output, not of Chamber primary gold producers"),
    (1968, "newer goldfields", "profit per ounce, excluding profits from uranium", "14.95", "US dollars per fine oz", "15.45 in 1967", "BIS39", "p. 104 (PDF p. 110)",
     "The 38th Annual Report's table has 16.5 for 1967 'new mines', marked as an estimate.", "group not defined in the text; profits exclude uranium here and include it in the table"),
    (1968, "newer goldfields", "total profits", "395", "million US dollars", "388 in 1967", "BIS39", "p. 104 (PDF p. 110)",
     "Given in the sentence after the per-ounce figures. The 38th Annual Report's table has 413.3 for 1967 (estimate).", "group not defined in the text; profits exclude uranium here and include it in the table"),
    (1968, "newer goldfields: three mines opened in 1968", "output added", "860,000", "fine oz", "", "BIS39", "p. 104 (PDF p. 110)", "", "group not defined in the text"),
    (1968, "newer goldfields: other mines", "change in output", "+440,000", "fine oz", "", "BIS39", "p. 104 (PDF p. 110)", "", "group not defined in the text"),
    (1968, "older areas", "change in production", "-670,000", "fine oz", "", "BIS39", "p. 104 (PDF p. 110)", "", "group not defined in the text"),
    (1968, "older mines", "average profit per ounce", "2.60", "US dollars per fine oz", "3.55 in 1967", "BIS39", "p. 104 (PDF p. 110)",
     "The 38th Annual Report's table has 3.7 for 1967 'old mines', marked as an estimate.", "group not defined in the text; uranium treatment not stated for this group"),
    (1968, "older mines", "total profits", "less than 11", "million US dollars", "over 16 in 1967", "BIS39", "pp. 104-105 (PDF pp. 110-111)",
     "Printed as a bound, not a figure. The 38th Annual Report's table has 17.0 for 1967 (estimate).", "group not defined in the text; uranium treatment not stated for this group"),
    (1968, "older mines", "mines operating at a loss", "7 of 17", "mines", "", "BIS39", "p. 105 (PDF p. 111)", "The text gives the group as seventeen mines.", "group not defined in the text"),
    (1969, "newer mining areas", "production", "26.9", "million fine oz", "rose by 530,000 oz", "BIS40", "p. 109 (PDF p. 115)", "", "group not defined in the text"),
    (1969, "rest of South African output", "production", "4.4", "million fine oz", "fell by a further 420,000 oz", "BIS40", "p. 109 (PDF p. 115)",
     "", "different: a residual (all South African output outside the newer mining areas), not East Rand and Central Rand primary gold producers"),
    (1970, "older goldfields", "share of South Africa's output", "less than 10", "per cent", "", "BIS41", "p. 123 (PDF p. 129)",
     "Printed as a bound. Same sentence: the majority of the mines in the older goldfields were operating at a loss.", "group not defined in the text; a share of all South African output"),
    (1971, "(none)", "no statement on older or newer mines", "", "", "", "BIS42", "pp. 109-110 (PDF pp. 115-116)",
     "The 42nd Annual Report's passage on South Africa gives industry-wide changes only.", "n/a"),
]
for _y, _grp, _meas, _val, _unit, _comp, _s, _pg, _note, _defn in BIS_TEXT:
    _slug = "bis_text_" + "_".join("".join(ch if ch.isalnum() else " " for ch in (_grp + " " + _meas).lower()).split())[:70]
    P(_slug, _y, _val if _val else "none", _unit if _unit else "n/a", _s, _pg,
      "Running text, not a table. " + (f"Comparison given in the text: {_comp}. " if _comp else "") + (_note + " " if _note else "") + f"Relation to the 1962-67 table: {_defn}.", "",
      used="supplementary (text statement; not the operating-results table)")

# 10d. BIS statements used as cross-checks in the revision
for _var, _val in (("change_in_south_african_gold_output", -2.3), ("change_in_ore_treated", -1.1), ("change_in_average_gold_content_of_ore", -1.3)):
    P(_var, 1971, _val, "per cent on 1970", "BIS42", "p. 109 (PDF p. 115)",
      "BIS text attributes the 2.3 per cent fall in South African output to a 1.1 per cent contraction in ore treated and a 1.3 per cent decrease in average gold content. "
      "Used to test which 1971 Chamber members' gold figure is consistent (checks file, Check 1).", "", used="cross-check (1971 members' output)")
P("working_cost_per_oz", 1970, "nearly +3%", "change on 1969", "BIS41", "p. 123 (PDF p. 129)",
  "BIS text: average costs went up by nearly 3 per cent (given as the reason profits per ounce fell). Derived cost per ounce 1969 to 1970: +2.8%.", "", C1, used="cross-check")
P("working_cost_per_ton_milled", 1969, "small increase", "change on 1968", "BIS40", "p. 109 (PDF p. 115)",
  "BIS text: a small increase in costs per ton of ore milled in 1969. Minerals Yearbook: $8.81 to $8.97 (+1.8%).", "", C1, used="cross-check")

# rows that moved from the extra columns into the main block
for _p in prov:
    if _p["used_in_main_series"] == "alternate basis":
        _p["used_in_main_series"] = "yes (main block since the 10 Dec 2026 revision)"
    elif _p["used_in_main_series"] == "alternate basis (1964-67)":
        _p["used_in_main_series"] = "yes (main block, 1964-67, since the 10 Dec 2026 revision)"

# ---------------------------------------------------------------------------
# Derived series
# ---------------------------------------------------------------------------
def gbp_per_rand(y):
    usd_per_gbp = 2.80 if y <= 1966 else USD_PER_GBP_MW[y]
    return 1.40 / usd_per_gbp, usd_per_gbp


# 1971 Chamber members' gold: printed 31,398 is not used (Fix 3); derived from the same table's yield and tonnage
GOLD_MEM_1971 = YIELD_ALL[1971] * ORE_PRINTED[1971]                              # thousand oz
GOLD_MEM_1971_LO, GOLD_MEM_1971_HI = 0.4205 * ORE_PRINTED[1971], 0.4215 * ORE_PRINTED[1971]   # range from the 3-figure yield

SPLICE_FLAG = ("1937 splice NOT established: the 1937 labour index is not recomputed; Paper 2's 1937 figure and the 1960-71 series are not on a verified common basis. "
               "Output splices (11.733 vs 11.735m oz, -0.02%); tons and grade differ by about 4% in offsetting directions (BIS 8th AR p. 40 vs Paper 2); "
               "no 1937 employment series on the Chamber basis was reachable. Treat 1929-37 and 1960-71 as two series with a marked break; "
               "the index base (1929 = 100) is Paper 2's and is carried over unverified.")


def yield_all_source_units(y):
    """All-members yield in troy oz per ton, in the source's own ton (metric for 1970-71)."""
    return CH_GOLD[y] / ORE_PRINTED[y] if y in (1961, 1962) else YIELD_ALL[y]


rows = []
for y in YEARS:
    metric = ORE_UNIT[y] == "metric"
    ore_st = ORE_PRINTED[y] / 1000 * (ST_PER_MT if metric else 1.0)              # million short tons, all members
    if y in (1961, 1962):
        grade, grade_basis = CH_GOLD[y] / ORE_PRINTED[y] * 20, "computed (members' gold / ore milled)"
    elif metric:
        grade, grade_basis = YIELD_ALL[y] / ST_PER_MT * 20, "reported per metric ton, converted"
    else:
        grade, grade_basis = YIELD_ALL[y] * 20, "reported"
    gold_mem = GOLD_MEM_1971 if y == 1971 else CH_GOLD[y]                        # thousand oz, all members
    workers = EUR[y] + AFR[y]                                                    # all members
    # A. all-members employment over Republic output (Paper 2's 1937 construction)
    wp_rep = workers / (OUT_TOTAL[y] / 1000)
    idx_rep = 100 * wp_rep / P2_BASE
    idx_w = 100 * ((AFR[y] + K * EUR[y]) / (OUT_TOTAL[y] / 1000)) / P2_BASE_W
    # B. all-members employment over all-members gold (one population)
    wp_ch = workers / gold_mem
    idx_ch = 100 * wp_ch / P2_BASE
    # primary gold producers: tons, grade, output
    if y in ORE_PG:
        ore_pg, grade_pg = ORE_PG[y] / 1000, YIELD_PG[y] * 20
    elif y in bis_tot and y >= 1964:
        ore_pg, grade_pg = bis_tot[y]
    else:
        ore_pg, grade_pg = None, None
    out_pg = ore_pg * grade_pg / 20 if ore_pg else None                          # million oz
    # C. all-members employment over primary producers' output (two populations; the ratio the fix task specified)
    idx_mixed = 100 * (workers / (out_pg * 1000)) / P2_BASE if out_pg else None
    # costs (primary gold producers basis)
    g, upg = gbp_per_rand(y)
    c_oz_r_rep = c_oz_usd_rep = c_oz_r_der = c_oz_usd_der = None
    if y <= 1963:
        c_tot_r, c_ton_r = COST_R_TOT[y], COST_R_TON[y]
        c_oz_r_rep, c_oz_usd_rep = COST_R_OZ[y], COST_D_OZ[y]
    elif y <= 1967:
        c_tot_r, c_ton_r = COST_D_TOT[y] / 1.40, COST_D_TON[y] / 1.40
        c_oz_usd_rep = COST_D_OZ[y]
        c_oz_r_rep = c_oz_usd_rep / 1.40
    else:
        c_tot_r = None
        c_ton_r = COST_D_TON[y] / (ST_PER_MT if metric else 1.0) / 1.40
        c_oz_usd_der = COST_D_TON[y] / YIELD_ALL[y]                              # cost per ton (primary producers) / all-members yield
        c_oz_r_der = c_oz_usd_der / 1.40
    # wage ratio
    ratio = None
    if y in WB:
        w, a = WB[y][0], WB[y][1]
        e_n = 38745 if y == 1970 else EUR[y]   # LRS95's own head-count for its 1970 wage bill
        ratio = (w / e_n) / (a / AFR[y])
    elif y == 1969:
        ratio = 20.1
    idx_w_actual = 100 * ((AFR[y] + ratio * EUR[y]) / (OUT_TOTAL[y] / 1000)) / P2_BASE_W if ratio else None

    derived = []
    if y in (1961, 1962):
        derived.append("grade_dwt_all_members computed as members' gold / ore milled (no all-members yield is printed for this year)")
    if 1964 <= y <= 1967:
        derived.append("tons_milled_mt_primary_producers and grade_dwt_primary_producers are the sum and the tonnage-weighted mean of the old-mines and new-mines rows of the BIS table"
                       + (" (its 1967 column is marked 'estimates')" if y == 1967 else ""))
    if metric:
        derived.append("tons, grade and cost per ton converted from metric tons at 1.1023113 (the metric unit of the cost per ton is inferred)")
    if y >= 1968:
        derived.append("working_cost_per_oz_*_derived_mixed_basis = printed cost per ton / printed all-members yield; not a printed figure")
    if y == 1971:
        derived.append("output_chamber_members_moz derived from printed yield x tonnage (0.421 x 73,615 = 30,992 thousand oz); printed members' gold (31,398) is inconsistent "
                       "with the Republic total and with the same table's yield x tonnage - see provenance")

    blank = []
    if y <= 1967:
        blank.append("labour_per_oz_index_primary_producers: not computable, employment is printed for all Chamber members only")
        blank.append("working_cost_per_oz_*_derived_mixed_basis: blank by design, a printed figure exists (overlap comparison is in the checks file)")
    else:
        blank.append("tons_milled_mt_primary_producers, grade_dwt_primary_producers, output_moz_primary_producers_derived and both primary-producer labour columns: "
                     "primary-producer tonnage and grade are not printed in any source read; all-members figures NOT substituted")
        blank.append("working_cost_total_* and working_cost_per_oz_*_reported_primary_producers: not printed in any source read")
    if y not in AT_WORK:
        blank.append("at-work head-counts: read for 1960-62 only")
    if y not in WB:
        blank.append("wage bills: not in any source read for this year" + (" (the 1969 ratio is a secondary quotation)" if y == 1969 else ""))
    if y not in REALIZED:
        blank.append("realized price: not found for this year")

    rows.append(dict(
        year=y,
        output_moz_republic_total=OUT_TOTAL[y] / 1e6,
        tons_milled_mt_all_members=ore_st,
        grade_dwt_all_members=grade,
        africans_employed_all_members=AFR[y],
        europeans_employed_all_members=EUR[y],
        workers_per_1000oz_republic_output_basis=wp_rep,
        labour_per_oz_index_republic_output_basis=idx_rep,
        wage_weighted_labour_per_oz_index_republic_output_basis=idx_w,
        working_cost_total_gbp_primary_producers=(c_tot_r * 1000 * g) if c_tot_r else None,
        working_cost_per_ton_s_primary_producers=c_ton_r * g * 20,
        working_cost_per_oz_s_reported_primary_producers=(c_oz_r_rep * g * 20) if c_oz_r_rep else None,
        working_cost_per_oz_s_derived_mixed_basis=(c_oz_r_der * g * 20) if c_oz_r_der else None,
        gold_price_london_gbp_per_oz=LONDON_USD[y] / USD_PER_GBP_MW[y],
        gold_price_usd_per_oz=LONDON_USD[y],
        official_price_usd_per_oz=OFFICIAL[y],
        # promoted block
        output_chamber_members_moz=gold_mem / 1000,
        workers_per_1000oz_chamber_basis=wp_ch,
        labour_per_oz_index_chamber_basis=idx_ch,
        tons_milled_mt_primary_producers=ore_pg,
        grade_dwt_primary_producers=grade_pg,
        output_moz_primary_producers_derived=out_pg,
        # labour_per_oz_index_primary_producers is not a column: it cannot be computed (see blank_flag and the method notes)
        labour_per_oz_index_members_employment_over_primary_producers_output=idx_mixed,
        # flags
        derived_flag="; ".join(derived),
        blank_flag="; ".join(blank),
        splice_flag=SPLICE_FLAG,
        # extras
        working_cost_total_rand_000_primary_producers=c_tot_r,
        working_cost_per_ton_rand_primary_producers=c_ton_r,
        working_cost_per_oz_rand_reported_primary_producers=c_oz_r_rep,
        working_cost_per_oz_rand_derived_mixed_basis=c_oz_r_der,
        working_cost_per_oz_usd_reported_primary_producers=c_oz_usd_rep,
        working_cost_per_oz_usd_derived_mixed_basis=c_oz_usd_der,
        gbp_per_rand_used=g, usd_per_gbp_used=upg,
        grade_dwt_all_members_basis=grade_basis,
        europeans_at_work_all_members=AT_WORK.get(y, (None, None))[0],
        non_europeans_at_work_all_members=AT_WORK.get(y, (None, None))[1],
        wage_bill_europeans_rand_000_all_members=WB[y][0] if y in WB else None,
        wage_bill_africans_rand_000_all_members=WB[y][1] if y in WB else None,
        per_capita_wage_ratio_actual=ratio,
        wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis=idx_w_actual,
        realized_price_chamber_members_usd_per_oz=REALIZED.get(y),
    ))

# per-year source ids and notes
SIDS = {
    1960: "MY62-I;MY63-IV;MY60-I;LRS95;MWG;MWX",
    1961: "MY62-I;MY63-IV;MY61-I;MWG;MWX",
    1962: "MY62-I;MY63-IV;MWG;MWX",
    1963: "MY67-I;MY65-IV;MY63-IV;MY65-I;MWG;MWX",
    1964: "MY67-I;MY65-IV;MY65-I;BIS38;MWG;MWX",
    1965: "MY67-I;MY67-IV;BIS38;LRS95;MWG;MWX",
    1966: "MY67-I;MY67-IV;BIS38;MWG;MWX",
    1967: "MY67-I;MY68-IV;BIS38;MWG;MWX",
    1968: "MY70-I;MY69-IV;MY68-IV;MWG;MWX",
    1969: "MY70-I;MY70-III;MY69-IV;REAL72;MWG;MWX",
    1970: "MY70-I;MY71-III;MY70-III;LRS95;MWG;MWX",
    1971: "MY73-I;MY72-III;MY71-III;LRS95;MWG;MWX",
}
CT_BASIS = ("Cost per ton 1968-71: the passages read do not restate the uranium-producer exclusion; the series is taken as continuing the primary-producers basis "
            "because the 1967 figure given beside the 1968 one ($8.61) is the Table 15 figure that excludes them.")
NOTES = {
    1960: "Employment from LRS95 (Chamber benchmark table); MY gives only 'persons at work' for 1960. The Chamber's statistics make no uranium-producer exclusion in 1960, so the *_primary_producers columns equal the all-members figures this year. Costs originally in SA pounds (2 rand = 1 pound).",
    1961: "Employment figures are rounded (running text). Costs and the *_primary_producers columns exclude primarily uranium producers from this year (break vs 1960). Working cost total has a conflicting 'revised' print, $460,068k against the $476,208k used (see provenance).",
    1962: "African employment read from page image (392,730); OCR text misreads it.",
    1963: "Republic output is the revised MY figure. Costs exclude primarily uranium producers.",
    1964: "African employment is the revised figure (380,949; first print 380,749). Conflicting Republic output 29,137 thousand in Mining Journal/BIS. Costs converted back from US$ at 1.40.",
    1965: "Costs converted back from US$ at 1.40.",
    1966: "Costs converted back from US$ at 1.40.",
    1967: "Sterling devalued November 1967; rand kept its dollar parity, so the sterling-denominated cost series breaks here (rand series does not). Costs converted back from US$ at 1.40.",
    1968: "No cost per oz is printed; see the derived column. Cost total not available. London price is free-market from 18 March 1968 (two-tier); official price $35. " + CT_BASIS,
    1969: "No cost per oz is printed; see the derived column. Cost total not available. Wage ratio 20.1 is a secondary quotation of Wilson (1972). " + CT_BASIS,
    1970: "Source switches to metric tons. Cost-per-ton unit (metric) is inferred, and the 1970 yearbook's statement of the size of the 1970 rise conflicts with it (see provenance). No cost per oz is printed; cost total not available. European employment conflicts with LRS95 (38,745). " + CT_BASIS,
    1971: "Metric source units converted. No cost per oz is printed; cost total not available. Chamber members' output is the derived figure (see derived_flag). Rand devalued late in 1971 (Minerals Yearbook 1971); dollar parity of 1.40 used for the whole year. " + CT_BASIS,
}

# Old column name -> new column name (documented in the method notes).
# Not in this list and not in the main CSV: labour_per_oz_index_primary_producers, which the fix task called for.
# It cannot be computed, because the sources give employment for all Chamber members only. It was a wholly blank
# column until the final presentation pass, when it was dropped.
RENAMES = [
    ("output_moz", "output_moz_republic_total"),
    ("tons_milled_mt", "tons_milled_mt_all_members"),
    ("grade_dwt", "grade_dwt_all_members"),
    ("africans_employed", "africans_employed_all_members"),
    ("europeans_employed", "europeans_employed_all_members"),
    ("workers_per_1000oz", "workers_per_1000oz_republic_output_basis"),
    ("labour_per_oz_index", "labour_per_oz_index_republic_output_basis"),
    ("wage_weighted_labour_per_oz_index", "wage_weighted_labour_per_oz_index_republic_output_basis"),
    ("working_cost_total_gbp", "working_cost_total_gbp_primary_producers"),
    ("working_cost_per_ton_s", "working_cost_per_ton_s_primary_producers"),
    ("working_cost_per_oz_s", "working_cost_per_oz_s_reported_primary_producers (1960-67) + working_cost_per_oz_s_derived_mixed_basis (1968-71)"),
    ("working_cost_total_rand_000", "working_cost_total_rand_000_primary_producers"),
    ("working_cost_per_ton_rand", "working_cost_per_ton_rand_primary_producers"),
    ("working_cost_per_oz_rand", "working_cost_per_oz_rand_reported_primary_producers + working_cost_per_oz_rand_derived_mixed_basis"),
    ("working_cost_per_oz_usd", "working_cost_per_oz_usd_reported_primary_producers + working_cost_per_oz_usd_derived_mixed_basis"),
    ("cost_per_oz_basis", "(dropped: the reported/derived split is now in the column names)"),
    ("grade_basis", "grade_dwt_all_members_basis"),
    ("tons_milled_primary_gold_mt", "tons_milled_mt_primary_producers"),
    ("grade_primary_gold_dwt", "grade_dwt_primary_producers"),
    ("europeans_at_work", "europeans_at_work_all_members"),
    ("non_europeans_at_work", "non_europeans_at_work_all_members"),
    ("wage_bill_europeans_rand_000", "wage_bill_europeans_rand_000_all_members"),
    ("wage_bill_africans_rand_000", "wage_bill_africans_rand_000_all_members"),
    ("wage_weighted_index_actual_ratio", "wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis"),
    ("realized_price_chamber_usd_per_oz", "realized_price_chamber_members_usd_per_oz"),
]

MAIN_COLS = ["year", "output_moz_republic_total", "tons_milled_mt_all_members", "grade_dwt_all_members",
             "africans_employed_all_members", "europeans_employed_all_members", "workers_per_1000oz_republic_output_basis",
             "labour_per_oz_index_republic_output_basis", "wage_weighted_labour_per_oz_index_republic_output_basis",
             "working_cost_total_gbp_primary_producers", "working_cost_per_ton_s_primary_producers",
             "working_cost_per_oz_s_reported_primary_producers", "working_cost_per_oz_s_derived_mixed_basis",
             "gold_price_london_gbp_per_oz", "gold_price_usd_per_oz", "official_price_usd_per_oz",
             # promoted like-for-like block
             "output_chamber_members_moz", "workers_per_1000oz_chamber_basis", "labour_per_oz_index_chamber_basis",
             "tons_milled_mt_primary_producers", "grade_dwt_primary_producers", "output_moz_primary_producers_derived",
             "labour_per_oz_index_members_employment_over_primary_producers_output",
             # flags
             "derived_flag", "blank_flag", "splice_flag", "source_ids", "notes"]
EXTRA_COLS = ["working_cost_total_rand_000_primary_producers", "working_cost_per_ton_rand_primary_producers",
              "working_cost_per_oz_rand_reported_primary_producers", "working_cost_per_oz_rand_derived_mixed_basis",
              "working_cost_per_oz_usd_reported_primary_producers", "working_cost_per_oz_usd_derived_mixed_basis",
              "gbp_per_rand_used", "usd_per_gbp_used", "grade_dwt_all_members_basis",
              "europeans_at_work_all_members", "non_europeans_at_work_all_members",
              "wage_bill_europeans_rand_000_all_members", "wage_bill_africans_rand_000_all_members", "per_capita_wage_ratio_actual",
              "wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis", "realized_price_chamber_members_usd_per_oz"]
FMT = {"output_moz_republic_total": 6, "tons_milled_mt_all_members": 3, "grade_dwt_all_members": 3,
       "workers_per_1000oz_republic_output_basis": 3, "labour_per_oz_index_republic_output_basis": 1,
       "wage_weighted_labour_per_oz_index_republic_output_basis": 1, "working_cost_total_gbp_primary_producers": 0,
       "working_cost_per_ton_s_primary_producers": 2, "working_cost_per_oz_s_reported_primary_producers": 2,
       "working_cost_per_oz_s_derived_mixed_basis": 2, "gold_price_london_gbp_per_oz": 3, "gold_price_usd_per_oz": 2,
       "official_price_usd_per_oz": 2, "output_chamber_members_moz": 3, "workers_per_1000oz_chamber_basis": 3,
       "labour_per_oz_index_chamber_basis": 1, "tons_milled_mt_primary_producers": 3, "grade_dwt_primary_producers": 3,
       "output_moz_primary_producers_derived": 3, "labour_per_oz_index_members_employment_over_primary_producers_output": 1,
       "working_cost_total_rand_000_primary_producers": 0, "working_cost_per_ton_rand_primary_producers": 3,
       "working_cost_per_oz_rand_reported_primary_producers": 3, "working_cost_per_oz_rand_derived_mixed_basis": 3,
       "working_cost_per_oz_usd_reported_primary_producers": 2, "working_cost_per_oz_usd_derived_mixed_basis": 2,
       "gbp_per_rand_used": 6, "usd_per_gbp_used": 2, "per_capita_wage_ratio_actual": 2,
       "wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis": 1, "realized_price_chamber_members_usd_per_oz": 2}


def fmt(k, v):
    if v is None:
        return ""
    if k in FMT and isinstance(v, (int, float)):
        return f"{v:.{FMT[k]}f}"
    return v


OUT.mkdir(parents=True, exist_ok=True)
with open(OUT / "rand_gold_1960_1971.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(MAIN_COLS + EXTRA_COLS)
    for r in rows:
        r["source_ids"], r["notes"] = SIDS[r["year"]], NOTES[r["year"]]
        w.writerow([fmt(k, r[k]) for k in MAIN_COLS + EXTRA_COLS])

# derived-value provenance rows (variable = main CSV column name)
for r in rows:
    y = r["year"]

    def D(var, val, unit, formula, concept="", conflict="", used="yes"):
        prov.append({"variable": var, "year": y, "value": val, "unit": unit, "source_document": "DERIVED in rand_gold build script",
                     "page_or_table": "", "extraction_note": formula, "conflict_flag": conflict, "concept": concept,
                     "read_method": "computed", "used_in_main_series": used, "source_id": "derived"})

    D("workers_per_1000oz_republic_output_basis", f"{r['workers_per_1000oz_republic_output_basis']:.3f}", "workers per 1,000 fine oz",
      "(Africans + Europeans employed, all Chamber members) / Republic total output; the construction Paper 2 used for 1937", "", "two populations (named in the column)")
    D("labour_per_oz_index_republic_output_basis", f"{r['labour_per_oz_index_republic_output_basis']:.1f}", "index, 1929 = 100",
      f"100 x workers_per_1000oz_republic_output_basis / {P2_BASE:.4f} (Paper 2 base). Splice column; 1937 splice not established.", "", "two populations (named in the column)")
    D("wage_weighted_labour_per_oz_index_republic_output_basis", f"{r['wage_weighted_labour_per_oz_index_republic_output_basis']:.1f}", "index, 1929 = 100",
      f"100 x [(Africans + 11.2 x Europeans) / Republic output] / {P2_BASE_W:.4f}; 11.2 held constant", "", "two populations (named in the column)")
    D("workers_per_1000oz_chamber_basis", f"{r['workers_per_1000oz_chamber_basis']:.3f}", "workers per 1,000 fine oz",
      "(Africans + Europeans employed, all Chamber members) / Chamber members' gold" + ("; 1971 denominator is the derived 30,992" if y == 1971 else ""))
    D("labour_per_oz_index_chamber_basis", f"{r['labour_per_oz_index_chamber_basis']:.1f}", "index, 1929 = 100",
      f"100 x workers_per_1000oz_chamber_basis / {P2_BASE:.4f}. Numerator and denominator are both all Chamber members; headline series for movement within 1960-71.")
    if y == 1971:
        D("gold_output_chamber_members", f"{GOLD_MEM_1971:.0f}", "thousand fine troy oz (DERIVED)",
          f"printed yield 0.421 oz per metric ton x printed 73,615 thousand metric tons (MY 1971 Vol. III p. 727, Table 7). The three-figure yield gives a range of {GOLD_MEM_1971_LO:,.0f} to {GOLD_MEM_1971_HI:,.0f}. "
          "Yield x tonnage leaves out gold from old tailings and clean-up; in 1963-70 that made a difference of 0.04% or less. "
          "Replaces the printed 31,398 in the main CSV column output_chamber_members_moz.", "", "replaces a printed figure that is internally inconsistent")
    if y in (1961, 1962):
        D("grade_dwt_all_members", f"{r['grade_dwt_all_members']:.3f}", "dwt per short ton", "20 x printed members' gold / printed all-members ore milled; no all-members yield is printed for this year")
    if y >= 1970:
        D("grade_dwt_all_members", f"{r['grade_dwt_all_members']:.3f}", "dwt per short ton", "20 x printed yield per metric ton / 1.1023113")
        D("tons_milled_mt_all_members", f"{r['tons_milled_mt_all_members']:.3f}", "million short tons", "printed thousand metric tons x 1.1023113 / 1000")
    if r["output_moz_primary_producers_derived"]:
        D("output_moz_primary_producers_derived", f"{r['output_moz_primary_producers_derived']:.3f}", "million fine oz",
          "tons_milled_mt_primary_producers x grade_dwt_primary_producers / 20 (unrounded inputs)" + ("; in 1960 the source makes no uranium-producer exclusion, so this is all members" if y == 1960 else ""))
        D("labour_per_oz_index_members_employment_over_primary_producers_output",
          f"{r['labour_per_oz_index_members_employment_over_primary_producers_output']:.1f}", "index, 1929 = 100",
          f"100 x [(Africans + Europeans employed, ALL Chamber members) / output_moz_primary_producers_derived] / {P2_BASE:.4f}. The ratio the fix task specified. "
          "The numerator includes the employees of primarily uranium producers and the denominator excludes their gold.", "",
          "two populations (named in the column); definition break 1960/61", used="yes (main block; not the headline)")
    D("working_cost_per_ton_s_primary_producers", f"{r['working_cost_per_ton_s_primary_producers']:.2f}", "shillings sterling per short ton",
      f"rand per short ton x {r['gbp_per_rand_used']:.6f} x 20" + ("; metric-ton figure divided by 1.1023113 first" if y >= 1970 else ""), C1)
    if r["working_cost_per_oz_s_reported_primary_producers"]:
        D("working_cost_per_oz_s_reported_primary_producers", f"{r['working_cost_per_oz_s_reported_primary_producers']:.2f}", "shillings sterling per fine oz",
          f"printed cost per oz in rand{'' if y <= 1963 else ' (US$ / 1.40)'} x {r['gbp_per_rand_used']:.6f} GBP per rand x 20", C1)
    else:
        D("working_cost_per_oz_s_derived_mixed_basis", f"{r['working_cost_per_oz_s_derived_mixed_basis']:.2f}", "shillings sterling per fine oz",
          f"[printed cost per ton (primary producers) / printed all-members yield] / 1.40 x {r['gbp_per_rand_used']:.6f} x 20. Not a printed figure.", C1,
          "DERIVED on two populations; the same method reads 2.1% to 4.0% above the printed figure in 1964-67 (6.1% in 1961)", used="yes (derived column)")
    if r["working_cost_total_gbp_primary_producers"]:
        D("working_cost_total_gbp_primary_producers", f"{r['working_cost_total_gbp_primary_producers']:.0f}", "pounds sterling", f"thousand rand x 1000 x {r['gbp_per_rand_used']:.6f}", C1)
    D("gold_price_london_gbp_per_oz", f"{r['gold_price_london_gbp_per_oz']:.3f}", "pounds sterling per fine oz", "London US$ price / MeasuringWorth US$ per pound (two-decimal rate: precision about 0.2%)")
    if r["per_capita_wage_ratio_actual"] and y != 1969:
        D("per_capita_wage_ratio_actual", f"{r['per_capita_wage_ratio_actual']:.2f}", "ratio",
          "(European wage bill / Europeans in service) / (African wage bill / Africans in service)" + ("; LRS95 head-count 38,745 used with its own wage bill" if y == 1970 else ""))

# Notes on the labour-per-ounce columns (documentation pass of 11 December 2026).
# One row per column, with no year: these are statements about a series, not data points.
MARGIN_NOTE = ("The series measures the average. The value of gold is set at the margin; the margin's labour per ounce is the old mines' "
               "labour per ounce, and the old mines' employment is not in this deposit. See the method notes, 'The margin and the average.'")
MARGIN_TAIL = "; the margin's labour per ounce is the old mines' labour per ounce, and the old mines' employment is not in this deposit"
for _var, _what in (
        ("workers_per_1000oz_chamber_basis", "average over all Chamber members"),
        ("labour_per_oz_index_chamber_basis", "average over all Chamber members"),
        ("workers_per_1000oz_republic_output_basis", "average: all Chamber members' employment over Republic output"),
        ("labour_per_oz_index_republic_output_basis", "average: all Chamber members' employment over Republic output"),
        ("wage_weighted_labour_per_oz_index_republic_output_basis", "average, wage-weighted: all Chamber members' employment over Republic output"),
        ("wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis", "average, wage-weighted: all Chamber members' employment over Republic output"),
        ("labour_per_oz_index_members_employment_over_primary_producers_output", "average: all Chamber members' employment over primary producers' output")):
    prov.append({"variable": _var, "year": "", "value": "", "unit": "note on the whole series (no year)", "source_document": "NOTE in rand_gold build script",
                 "page_or_table": "", "extraction_note": MARGIN_NOTE, "conflict_flag": "", "concept": _what + MARGIN_TAIL,
                 "read_method": "note", "used_in_main_series": "note on the series, not a data point", "source_id": "note"})

with open(OUT / "rand_gold_provenance.csv", "w", newline="", encoding="utf-8") as f:
    cols = ["variable", "year", "value", "unit", "source_document", "page_or_table", "extraction_note", "conflict_flag", "concept", "read_method", "used_in_main_series", "source_id"]
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for p in sorted(prov, key=lambda p: (str(p["variable"]), int(p["year"]) if str(p["year"]).strip() else 0, not str(p["used_in_main_series"]).startswith("yes"))):
        w.writerow(p)

# BIS old/new mines table (38th Annual Report only; unchanged in the revision)
with open(OUT / "rand_gold_old_new_mines_bis_1962_1967.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["year", "group", "fields", "ore_milled_million_tons", "average_gold_yield_dwt_per_ton", "total_production_million_oz",
                "total_profits_million_usd_incl_uranium", "average_profit_per_oz_usd_incl_uranium", "estimate_flag", "source"])
    for y, r in BIS.items():
        est = "estimate" if y == 1967 else ""
        src = "BIS 38th Annual Report (1968), p. 111 (PDF p. 117), 'Operating results of the South African gold-mining industry'; Chamber members, primary gold producers only; read from the page image"
        w.writerow([y, "old mines", "East Rand; Central Rand", r[0], r[1], r[2], r[3], r[4], est, src])
        w.writerow([y, "new mines", "Evander; Far West Rand; Klerksdorp; Orange Free State", r[5], r[6], r[7], r[8], r[9], est, src])

# BIS text statements on older/newer mines, 1968-71. NOT a continuation of the 1962-67 table above: the groupings
# are not defined in the text, so the file must not be spliced to that table.
with open(OUT / "rand_gold_bis_text_statements_older_newer_mines_1968_1971.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["data_year", "group_as_worded_in_source", "measure", "value_as_printed", "unit", "comparison_given_in_text", "source", "page",
                "read_method", "note", "relation_to_1962_67_table"])
    for _y, _grp, _meas, _val, _unit, _comp, _s, _pg, _note, _defn in BIS_TEXT:
        w.writerow([_y, _grp, _meas, _val, _unit, _comp, SRC[_s][0], _pg, IMG, _note, _defn])

# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
buf = io.StringIO()


def line(s=""):
    buf.write(s + "\n")


def pct(a, b):
    return 100 * (a - b) / b


R = {r["year"]: r for r in rows}

line("RAND GOLD SERIES 1960-1971: ARITHMETIC CHECKS")
line("Revised 10 December 2026. All figures computed by the build script from the values in rand_gold_provenance.csv.")
line("Threshold for pass: absolute discrepancy below 1.0%.")
line("Populations: 'Republic' = all South African output; 'all members' = all Chamber of Mines members, including primarily uranium")
line("producers; 'primary producers' = Chamber members excluding primarily uranium producers (the basis of the Chamber's working costs from 1961).")
line()
line("CHECK 1. IDENTITY: output = tons milled x grade / 20")
line("1a. Printed figures: printed yield x printed tonnage vs printed gold.")
line("    year  tons(000)  yield(oz/t)  yield x tons  printed gold  discrepancy  result")
for y in YEARS:
    if y in (1961, 1962):
        tons, yld, basis = ORE_PG[y], YIELD_PG[y], "primary producers"
        ref = COST_R_TOT[y] / COST_R_OZ[y]
        ref_lab = "cost/cost-per-oz"
    else:
        tons, yld, basis = ORE_PRINTED[y], YIELD_ALL[y], "all members"
        ref, ref_lab = CH_GOLD[y], "printed"
    calc = tons * yld
    d = pct(calc, ref)
    res = "PASS" if abs(d) < 1 else "FAIL"
    line(f"    {y}  {tons:>8,}  {yld:<10}  {calc:>11,.0f}  {ref:>11,.0f}  {d:+7.2f}%    {res}  [{basis}; gold = {ref_lab}]")
line("    Note 1961-62: the printed yields exclude primarily uranium producers, and no gold figure on that basis is printed,")
line("    so the reference is total working cost / cost per ounce (rand). 1970-71 are in metric tons on both sides.")
line("    Note 1971 FAIL: the printed members' gold (31,398) is NOT used in the main CSV since the revision; see 1b.")
line()
line("1b. Main CSV columns, all members: output_chamber_members_moz vs tons_milled_mt_all_members x grade_dwt_all_members / 20.")
line("    year   output  tons x grade/20  discrepancy  result  status")
c1b_indep = 0
for y in YEARS:
    r = R[y]
    calc = r["tons_milled_mt_all_members"] * r["grade_dwt_all_members"] / 20
    d = pct(calc, r["output_chamber_members_moz"])
    if y in (1961, 1962):
        st = "holds by construction (grade is computed from this gold figure)"
    elif y == 1971:
        st = "holds by construction (output is derived from yield x tonnage)"
    else:
        st = "independent (printed gold vs printed yield x tonnage)"
        c1b_indep += 1
    line(f"    {y}  {r['output_chamber_members_moz']:>7.3f}  {calc:>10.3f}      {d:+6.2f}%     {'PASS' if abs(d) < 1 else 'FAIL'}   {st}")
line("    1971: which members' gold figure do the other printed numbers support?")
t70, t71, y70, y71 = ORE_PRINTED[1970], ORE_PRINTED[1971], YIELD_ALL[1970], YIELD_ALL[1971]
line(f"      Chamber tons milled {t70:,} -> {t71:,} thousand metric tons: {pct(t71, t70):+.2f}%;  yield {y70} -> {y71} oz: {pct(y71, y70):+.2f}%;  product: {pct(t71*y71, t70*y70):+.2f}%")
line(f"      printed members' gold {CH_GOLD[1970]:,} -> {CH_GOLD[1971]:,}: {pct(CH_GOLD[1971], CH_GOLD[1970]):+.2f}%;   derived {CH_GOLD[1970]:,} -> {GOLD_MEM_1971:,.0f}: {pct(GOLD_MEM_1971, CH_GOLD[1970]):+.2f}%")
line("      BIS 42nd Annual Report p. 109: South African output -2.3%, from ore treated -1.1% and average gold content -1.3%")
line(f"      (BIS output for the whole country 32,146 -> 31,398 thousand oz: {pct(31398, 32146):+.2f}%; Minerals Yearbook Republic total: {pct(OUT_TOTAL[1971], OUT_TOTAL[1970]):+.2f}%)")
line(f"      members' share of Republic output: 1969 {100*CH_GOLD[1969]*1000/OUT_TOTAL[1969]:.2f}%, 1970 {100*CH_GOLD[1970]*1000/OUT_TOTAL[1970]:.2f}%, "
     f"1971 derived {100*GOLD_MEM_1971*1000/OUT_TOTAL[1971]:.2f}%, 1971 printed {100*CH_GOLD[1971]*1000/OUT_TOTAL[1971]:.2f}%")
line(f"      range of the derived figure from rounding of the printed yield (0.4205 to 0.4215): {GOLD_MEM_1971_LO:,.0f} to {GOLD_MEM_1971_HI:,.0f} thousand oz")
line()
line("1c. Main CSV columns, primary producers: output_moz_primary_producers_derived (= tons x grade / 20, its definition)")
line("    vs ounces implied by printed working cost total / printed cost per ounce (both on the primary-producers basis).")
line("    year  tons x grade/20  cost total / cost per oz  discrepancy  result   currency; tons and grade source")
for y in range(1960, 1968):
    r = R[y]
    if y <= 1963:
        imp, cur, src = COST_R_TOT[y] / COST_R_OZ[y] / 1000, "rand", "Minerals Yearbook"
    else:
        imp, cur, src = COST_D_TOT[y] / COST_D_OZ[y] / 1000, "US$", "BIS 38th AR p. 111 (rounded to 0.1m tons, 0.01 dwt)"
    d = pct(r["output_moz_primary_producers_derived"], imp)
    line(f"    {y}  {r['output_moz_primary_producers_derived']:>10.3f}  {imp:>16.3f}          {d:+6.2f}%     {'PASS' if abs(d) < 1 else 'FAIL'}   {cur}; {src}")
line("    1968-1971: primary-producer tonnage and grade are not printed in any source read, so the column is blank and 1c is NOT RUN.")
line()
line("1d. Republic output vs all-members tons x grade / 20: the gap is non-member and unattributed output (coverage, not scored).")
line("    year  output_moz_republic_total  tons x grade/20  gap")
for y in YEARS:
    r = R[y]
    calc = r["tons_milled_mt_all_members"] * r["grade_dwt_all_members"] / 20
    line(f"    {y}  {r['output_moz_republic_total']:>12.3f}  {calc:>17.3f}      {pct(calc, r['output_moz_republic_total']):+6.2f}%")
line(f"   RESULT CHECK 1: PASS for all 12 years on the main CSV columns (1b). {c1b_indep} of the 12 are independent tests; 1961, 1962 and 1971 hold by construction.")
line("   The printed 1971 members' gold still FAILS (1a, -1.29%); it is flagged in the provenance file and not used.")
line("   1c PASS 1960-1967; NOT RUN 1968-1971.")
line()

line("CHECK 2. SPLICE AT 1937")
line("No source that covers 1960-71 and was readable also gives 1937 employment, so the 1937 labour index cannot be recomputed.")
line("Wilson (1972), the Chamber annual reports and IMF Staff Papers (1968) Table 9 would do it; none was readable.")
line("What could be compared:")
d_out = 100 * (11.733 - P2_1937['out']) / P2_1937['out']
line(f"  1937 output:      Paper 2 11.735m oz;  BIS 8th Annual Report (p. 38 per text layer): 11.733m oz;  discrepancy {d_out:+.2f}%  PASS")
line(f"  1937 tons milled: Paper 2 53.1m;       BIS 8th Annual Report p. 40 (page image): 51.1m (Transvaal, tons crushed);  discrepancy {100*(51.1-53.1)/53.1:+.2f}%  FLAG (>1%)")
line(f"  1937 grade:       Paper 2 4.3 dwt;     BIS 8th Annual Report p. 40 (page image): 4.46 dwt;  discrepancy {100*(4.46-4.3)/4.3:+.2f}%  FLAG (>1%)")
line(f"     (the two BIS figures imply {51.1*4.46/20:.2f}m oz; Paper 2's imply {53.1*4.3/20:.2f}m oz, so the differences offset)")
line("     The same BIS table agrees with Paper 2 for 1932 (35.2m tons), 1935 (44.6m vs 44.5m; 4.73 vs 4.7 dwt) and 1936 (48.6m).")
lrs36 = (310.073 + 32.480) / P2_1936['out']
p236 = (P2_1936['afr'] + P2_1936['eur']) / P2_1936['out']
line(f"  1936 employment:  Paper 2 313,000 + 37,000 = 350,000;  LRS95 Chamber series 310,073 + 32,480 = 342,553;  discrepancy {100*(342.553-350)/350:+.2f}%")
line(f"  1936 labour index on LRS95 employment and Paper 2 output: {100*lrs36/P2_BASE:.1f}  vs Paper 2's {100*p236/P2_BASE:.1f} (printed 154);  discrepancy {100*(lrs36-p236)/p236:+.2f}%")
r36 = (28659 / 32480) / (21174 / 310073)
line(f"  1936 per-capita wage ratio in LRS95: {r36:.2f}  vs Paper 2's 11.2 for 1934 (LRS95 counts 32,480 Europeans in 1936; Paper 2 has 37,000)")
line("  Cost per ounce on a like-for-like construction (working cost per ton / (grade/20)), shillings:")
for _y, (_t, _g, _pm, _sh, _d) in BIS1930S.items():
    line(f"     {_y}: {_sh}s {_d}d per ton / ({_g} dwt / 20) = {(_sh + _d/12)/(_g/20):.1f}s per oz   [BIS 8th Annual Report p. 40, Transvaal]")
line("     Paper 2 has about 58.6s for 1932 (total cost / total output) and 80s for 1935; the 1935 figures agree.")
line("     The 1960-71 series starts at 158.0s per oz in 1960 (printed) on the Chamber's working-cost concept.")
line("  Unit warning: the BIS table's 'grade per mille' column (0.00990 for 6.47 dwt) corresponds to a ton of 2,240 lb.")
line("  1937 labour index (Paper 2: 146): NOT RECOMPUTED")
line("   RESULT CHECK 2: PARTIAL. Output agrees; tons and grade for 1937 disagree with BIS by about 4% in offsetting directions;")
line("   employment comparable only for 1936 (-2.1%). Splice discrepancy for the 1937 labour index is NOT ESTABLISHED.")
line("   The main CSV states this in the splice_flag column on every row; the 1929-37 and 1960-71 series are two series with a break.")
line()

line("CHECK 3. WAGE BILL = EMPLOYMENT x PER-CAPITA WAGE   [all members]")
line("Requested years 1960 and 1968. No 1968 wage bill was found in any source read, so 1968 is NOT RUN.")
line("Run for the years where a source prints head-count, per-capita wage and wage bill (LRS95), using its printed whole-rand averages:")
LRS = {1960: (49688, 2397, 119087, 387577, 143, 55494), 1965: (44098, 3080, 135805, 375329, 176, 66099),
       1970: (38745, 4329, 167744, 378101, 208, 78576), 1971: (37614, 4633, 174270, 379171, 221, 83871)}
for y, (we, wa, wb, be, ba, bb) in LRS.items():
    d1 = 100 * (we * wa / 1000 - wb) / wb
    d2 = 100 * (be * ba / 1000 - bb) / bb
    ok = "PASS" if abs(d1) < 1 and abs(d2) < 1 else "FAIL"
    line(f"  {y}: whites {we:,} x R{wa:,} = R{we*wa/1000:,.0f}k vs R{wb:,}k ({d1:+.2f}%);  blacks {be:,} x R{ba} = R{be*ba/1000:,.0f}k vs R{bb:,}k ({d2:+.2f}%)  {ok}")
line("  Cross-source: 1960 wage bills in LRS95 (R119,087k; R55,494k) equal those in Minerals Yearbook 1963 Vol. IV Table 6 exactly.  PASS")
line(f"  1970: Minerals Yearbook prints 38,845 whites, LRS95 prints 38,745; LRS95's own figure reproduces its wage bill; the MY head-count gives {100*(38845*4329/1000-167744)/167744:+.2f}%.")
line("   RESULT CHECK 3: PASS for 1960, 1965, 1970, 1971; NOT RUN for 1968 (no wage-bill data).")
line()

line("CHECK 4. COST PER OUNCE (reported) = COST PER TON / (GRADE / 20)   [all three on the primary-producers basis]")
line("Columns: working_cost_per_oz_*_reported_primary_producers, working_cost_per_ton_*_primary_producers, grade_dwt_primary_producers.")
line("    year  cost/ton  yield(oz/t)  implied cost/oz  printed cost/oz  discrepancy  result   currency; yield source")
for y in range(1960, 1968):
    if y <= 1963:
        ct, yl, co, cur, ysrc = COST_R_TON[y], YIELD_PG[y], COST_R_OZ[y], "rand", "Minerals Yearbook"
    else:
        ct, yl, co, cur, ysrc = COST_D_TON[y], bis_tot[y][1] / 20, COST_D_OZ[y], "US$", "BIS 38th AR p. 111 (independent)"
    imp = ct / yl
    d = 100 * (imp - co) / co
    line(f"    {y}  {ct:>7.2f}  {yl:>9.4f}   {imp:>12.2f}   {co:>12.2f}     {d:+6.2f}%    {'PASS' if abs(d) < 1 else 'FAIL'}   {cur}; {ysrc}")
line("    1968-1971: no cost per ounce is printed in any source read, so the reported column is blank and the check is NOT RUN.")
line()
line("  4b. The derived column (working_cost_per_oz_*_derived_mixed_basis = printed cost per ton / printed ALL-MEMBERS yield).")
line("    It mixes two populations: the cost per ton is for primary producers, the yield is for all members (lower, because")
line("    it includes the low-gold ore of primarily uranium producers). Bias measured in every year where a printed figure exists:")
line("    year  derived US$/oz  printed US$/oz   bias    grade primary / grade all members - 1")
bias = {}
for y in range(1960, 1968):
    dv = COST_D_TON[y] / yield_all_source_units(y)
    bias[y] = pct(dv, COST_D_OZ[y])
    gr = pct(R[y]["grade_dwt_primary_producers"], R[y]["grade_dwt_all_members"])
    line(f"    {y}  {dv:>10.2f}  {COST_D_OZ[y]:>13.2f}   {bias[y]:+5.1f}%   {gr:+5.1f}%" + ("   [no exclusion in 1960: same population]" if y == 1960 else ""))
line(f"    Bias on the 1964-67 overlap: {min(bias[y] for y in range(1964, 1968)):+.1f}% to {max(bias[y] for y in range(1964, 1968)):+.1f}%; "
     f"over 1961-67: {min(bias[y] for y in range(1961, 1968)):+.1f}% to {max(bias[y] for y in range(1961, 1968)):+.1f}%, smaller every year.")
line("    The 1968-71 derived values are NOT adjusted for this bias.")
line("    Derived 1968-71 figures (US$ per oz) and the cross-checks found:")
for y in range(1968, 1972):
    line(f"      {y}: derived {R[y]['working_cost_per_oz_usd_derived_mixed_basis']:.2f}")
line("      IMF Annual Report 1969: cost per ounce +3% in 1968 -> 21.81 x 1.03 = 22.46")
line("      BIS price received minus profit per ounce: 1968 22.1 (40th AR p. 109); 1969 23.1 (40th AR p. 109) or 23.0 (41st AR p. 123);")
line("        1970 23.6 (41st AR p. 123) or 23.8 (42nd AR p. 110); 1971 26.23 (42nd AR p. 110)")
d69 = pct(R[1969]["working_cost_per_oz_usd_derived_mixed_basis"], R[1968]["working_cost_per_oz_usd_derived_mixed_basis"])
d70 = pct(R[1970]["working_cost_per_oz_usd_derived_mixed_basis"], R[1969]["working_cost_per_oz_usd_derived_mixed_basis"])
line(f"      BIS 41st AR p. 123: average costs up nearly 3 per cent in 1970; derived cost per oz 1969 -> 1970: {d70:+.1f}%")
line(f"      BIS 40th AR p. 109: small increase in costs per ton in 1969; Minerals Yearbook cost per ton {COST_D_TON[1968]} -> {COST_D_TON[1969]}: {pct(COST_D_TON[1969], COST_D_TON[1968]):+.1f}%")
line(f"      BIS 42nd AR p. 110: cost per ton up about 7.5 per cent in 1971; Minerals Yearbook {COST_D_TON[1970]} -> {COST_D_TON[1971]}: {pct(COST_D_TON[1971], COST_D_TON[1970]):+.1f}%")
line("   RESULT CHECK 4: PASS for 1960-1967 (reported column); NOT RUN for 1968-1971 (derived column, not printed).")
line()

line("CHECK 5. LABOUR PER OUNCE INDEX BY BASIS   [new in the revision; reported, not scored]")
line("  A = labour_per_oz_index_republic_output_basis: all-members employment / Republic output (Paper 2's 1937 construction; splice column)")
line("  B = labour_per_oz_index_chamber_basis: all-members employment / all-members gold (one population; headline for movement)")
line("  C = labour_per_oz_index_members_employment_over_primary_producers_output: all-members employment / primary producers' output")
line("      (the ratio the fix task specified; two populations)")
line("  labour_per_oz_index_primary_producers (primary producers' employment / primary producers' output): NOT COMPUTABLE.")
line("      Employment is given for all Chamber members only. Evidence:")
line("      - Minerals Yearbook 1963 Vol. IV Table 6 marks the rows that exclude primarily uranium producers (footnote 8: yield, working costs);")
line("        the labour and wage rows are not marked, and its count of mines is footnoted as including the 5 primarily uranium producers.")
line("      - Minerals Yearbook 1967 Vol. IV Table 5 (1965-67) is headed 'by members of the ... Chamber of Mines'; its ore, gold and employment rows carry no exclusion.")
line("      - The tables that exclude primary uranium producers (1962 and 1967 Vol. I Table 15) have no employment row.")
_aw60, _aw61 = sum(AT_WORK[1960]), sum(AT_WORK[1961])
line(f"      - 1960 -> 1961: persons at work {_aw60:,} -> {_aw61:,} ({pct(_aw61, _aw60):+.1f}%); employees in service {EUR[1960]+AFR[1960]:,} -> {EUR[1961]+AFR[1961]:,} "
     f"({pct(EUR[1961]+AFR[1961], EUR[1960]+AFR[1960]):+.1f}%);")
line(f"        all-members ore milled {ORE_PRINTED[1960]:,} -> {ORE_PRINTED[1961]:,} ({pct(ORE_PRINTED[1961], ORE_PRINTED[1960]):+.1f}%); "
     f"primary-producer ore milled {ORE_PG[1960]:,} -> {ORE_PG[1961]:,} ({pct(ORE_PG[1961], ORE_PG[1960]):+.1f}%).")
line("      No source read states the coverage of the employment rows in so many words; the above is how it was read.")
line("  Index base for all three: Paper 2's 1929 = 100 (19.9806 workers per 1,000 oz). See splice_flag.")
line()
line("    year      A       B     B-A   B/A-1  |      C     C-A   C/A-1    C-B   C/B-1  | members' share of   primary producers' share")
line("                                         |                                        | Republic output     of members' gold")
for y in YEARS:
    r = R[y]
    a, b, c = r["labour_per_oz_index_republic_output_basis"], r["labour_per_oz_index_chamber_basis"], r["labour_per_oz_index_members_employment_over_primary_producers_output"]
    sh1 = 100 * r["output_chamber_members_moz"] / r["output_moz_republic_total"]
    if c:
        sh2 = 100 * r["output_moz_primary_producers_derived"] / r["output_chamber_members_moz"]
        line(f"    {y}  {a:>6.1f}  {b:>6.1f}  {b-a:>+5.1f}  {pct(b, a):>+5.1f}%  | {c:>6.1f}  {c-a:>+5.1f}  {pct(c, a):>+5.1f}%  {c-b:>+5.1f}  {pct(c, b):>+5.1f}%  |     {sh1:>6.2f}%            {sh2:>6.2f}%")
    else:
        line(f"    {y}  {a:>6.1f}  {b:>6.1f}  {b-a:>+5.1f}  {pct(b, a):>+5.1f}%  |  blank (primary-producer tonnage and grade not printed)  |     {sh1:>6.2f}%" + ("  [1971 members' gold derived]" if y == 1971 else ""))
line("    1960: primary producers and all members are the same mines; the 0.14% gap is gold from old tailings and clean-up, which the")
line("    printed yield leaves out (Minerals Yearbook 1963 Vol. IV Table 6, footnote 7). The same applies to the derived 1971 members' gold;")
line("    in 1963-70 printed gold and yield x tonnage differ by 0.04% or less.")
line()
line("  Same indexes rebased to 1960 = 100 (movement only, no link to Paper 2):")
line("    year      A       B       C")
a0, b0, c0 = R[1960]["labour_per_oz_index_republic_output_basis"], R[1960]["labour_per_oz_index_chamber_basis"], R[1960]["labour_per_oz_index_members_employment_over_primary_producers_output"]
for y in YEARS:
    r = R[y]
    c = r["labour_per_oz_index_members_employment_over_primary_producers_output"]
    line(f"    {y}  {100*r['labour_per_oz_index_republic_output_basis']/a0:>6.1f}  {100*r['labour_per_oz_index_chamber_basis']/b0:>6.1f}  " + (f"{100*c/c0:>6.1f}" if c else " blank"))
ba = [pct(R[y]["labour_per_oz_index_chamber_basis"], R[y]["labour_per_oz_index_republic_output_basis"]) for y in YEARS]
cb = {y: pct(R[y]["labour_per_oz_index_members_employment_over_primary_producers_output"], R[y]["labour_per_oz_index_chamber_basis"]) for y in range(1960, 1968)}
line()
line(f"  Size of the composition term in A (B/A - 1 = Republic output / members' gold - 1): {min(ba):+.1f}% to {max(ba):+.1f}%; "
     f"{ba[0]:+.1f}% in 1960, {ba[-1]:+.1f}% in 1971.")
line(f"  Change 1960 -> 1971: A {pct(R[1971]['labour_per_oz_index_republic_output_basis'], a0):+.1f}%;  B {pct(R[1971]['labour_per_oz_index_chamber_basis'], b0):+.1f}%.")
line(f"  Change 1960 -> 1967: A {pct(R[1967]['labour_per_oz_index_republic_output_basis'], a0):+.1f}%;  B {pct(R[1967]['labour_per_oz_index_chamber_basis'], b0):+.1f}%;  "
     f"C {pct(R[1967]['labour_per_oz_index_members_employment_over_primary_producers_output'], c0):+.1f}%.")
line(f"  C/B - 1 (employees of primarily uranium producers counted, their gold not): {cb[1960]:+.1f}% in 1960 (no exclusion that year), "
     f"{cb[1961]:+.1f}% in 1961, {cb[1964]:+.1f}% in 1964, {cb[1967]:+.1f}% in 1967. C therefore has a definition break between 1960 and 1961.")
line("   RESULT CHECK 5: REPORTED. Differences shown above; B is the headline series, A the splice column, C is given for completeness.")
line()
line("SUMMARY")
line("  Check 1 identity:        PASS all 12 years on the main CSV columns (9 independent; 1961, 1962, 1971 by construction);")
line("                           the printed 1971 members' gold fails and is flagged, not used")
line("  Check 2 1937 splice:     PARTIAL; labour-index splice discrepancy NOT established; two series with a break")
line("  Check 3 wage bill:       PASS 1960, 1965, 1970, 1971; NOT RUN 1968")
line("  Check 4 cost identity:   PASS 1960-1967 (reported column); NOT RUN 1968-1971; derived-method bias +2.1% to +4.0% on 1964-67")
line("  Check 5 labour by basis: REPORTED; primary-producers labour index not computable (employment printed for all members only)")
(OUT / "rand_gold_checks.txt").write_text(buf.getvalue(), encoding="utf-8")

# console summary for my own review
for r in rows:
    print(r["year"], " ".join(str(fmt(k, r[k])) for k in MAIN_COLS[1:23]))
print("base", P2_BASE, P2_BASE_W, "prov rows", len(prov))
print(buf.getvalue())
