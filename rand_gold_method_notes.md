# Rand gold series 1960–1971: method notes

Revised 10 December 2026 (first built 9 December 2026). A documentation pass on 11 December 2026 added the section "The margin and the average"; no number changed. Nothing in the series is interpolated. A cell is blank where no source I could open gives the number, and the `blank_flag` column says why. Cells that are computed and could be mistaken for printed figures are listed in `derived_flag`.

In these files "the brief" is the original specification for the series, and "the fix task" is the revision brief that followed the first build.

## What changed in this revision

No input value was re-collected or changed. The main file was restructured.

- Every column that depends on which mines are counted now has the population in its name. The old-to-new names are at the end of these notes.
- `output_chamber_members_moz` for 1971 is the derived 30.992, not the printed 31.398.
- Cost per ounce is split into a reported column (1960–67) and a derived column (1968–71), in all three currencies.
- New columns: `output_moz_primary_producers_derived`, `labour_per_oz_index_members_employment_over_primary_producers_output`, `derived_flag`, `blank_flag`, `splice_flag`.
- Check 1 now tests the main columns. Check 5 (labour index by basis) is new.
- Read for this revision: the BIS 39th–42nd Annual Reports, and the footnotes of four yearbook tables, to settle which mines each row covers. Page references for the BIS price and profit figures were corrected from the page images (the first read gave pages one or two too high).
- Final presentation pass, 10 December 2026: the wholly blank column `labour_per_oz_index_primary_producers` was dropped from the main file, the file of BIS text statements was renamed, and the sections "What each main column measures" and "Extra columns" were restored to these notes. No value changed. The provenance and checks files were not touched.
- Documentation pass, 11 December 2026: the section "The margin and the average" was added, with a pointer in "What each main column measures", a line under "Gaps" and an entry under "Still needs an archive or a library". Seven note rows were added to the provenance file, one for each labour-per-ounce column. No value changed. The main file, the two BIS files and the checks file are byte for byte what they were.

### Two things the fix task asked for that the sources do not allow

1. **A labour index on the primary-producers basis.** The sources give employment for all Chamber members only (evidence under "What each main column measures" and "Population by series"). Dividing that by primary producers' output, as the task specified, counts the employees of primarily uranium producers and leaves out their gold. That ratio is in the file under a name that says so, `labour_per_oz_index_members_employment_over_primary_producers_output`. There is no column named `labour_per_oz_index_primary_producers`.
2. **The old/new mines table for 1968–70.** None of the BIS 39th, 40th, 41st or 42nd Annual Reports carries the table. Details under "BIS reports searched".

## Headline labour series

- **Headline for movement within 1960–71: `labour_per_oz_index_chamber_basis`** (raw ratio: `workers_per_1000oz_chamber_basis`). All-members employment over all-members gold. It is the only labour series whose numerator and denominator cover the same mines, and it exists for all twelve years (1971 on the derived output).
- **Splice column: `labour_per_oz_index_republic_output_basis`.** The same employment over Republic output, which is how Paper 2 built 1937. It carries a composition term, because members' share of Republic output moved between 97.7% and 98.9%. The term is +1.2% to +2.3% of the index (Check 5).
- The fix task named the primary-producers index as headline for 1960–67. It cannot be computed. The mixed ratio that the task's formula produces runs 1.0% to 2.7% above the chamber-basis series in 1961–67 and has a definition break between 1960 and 1961, so it is not the headline.
- The fix task expected the Republic basis to be the only one available for 1968–71. The chamber basis is available for those years.

## What each main column measures

The table under "Population by series" gives the mines covered and the years for each column.

- **`output_moz_republic_total`**: gold output of the whole Republic, from the Minerals Yearbook world production table (latest edition read for each year).
- **`tons_milled_mt_all_members`, `grade_dwt_all_members`**: ore milled and recovery grade for all Chamber members, including mines that were primarily uranium producers. This is the only tonnage and grade basis available for all twelve years without a break.
- **`africans_employed_all_members`, `europeans_employed_all_members`**: average number of employees *in service* on gold mines that were members of the Chamber of Mines. Source labels vary: "Europeans/Africans" (1961–62), "Whites/Nonwhites" (1963–71), "whites/blacks" (1960).
- **`workers_per_1000oz_republic_output_basis`, `labour_per_oz_index_republic_output_basis`**: that employment over Republic output, the construction Paper 2 used for 1937 (annual employment over Union output). The index base is Paper 2's 1929 value, 19.9806 workers per 1,000 oz. This is the splice column. It is an average, not the margin: see "The margin and the average".
- **`wage_weighted_labour_per_oz_index_republic_output_basis`**: the same ratio with Europeans weighted at 11.2, held constant; base 41.2718.
- **`working_cost_total_gbp_primary_producers`, `working_cost_per_ton_s_primary_producers`**: the Chamber's working costs, which from 1961 exclude primarily uranium producers, converted to sterling.
- **`working_cost_per_oz_s_reported_primary_producers`, `working_cost_per_oz_s_derived_mixed_basis`**: cost per ounce as printed (1960–67) and as derived (1968–71). See "Cost per ounce: reported and derived".
- **`gold_price_london_gbp_per_oz`, `gold_price_usd_per_oz`**: London market annual average, in sterling and in dollars. **`official_price_usd_per_oz`**: US official price.
- **`output_chamber_members_moz`**: gold produced by all Chamber members. The 1971 value is derived; see "The 1971 members' output".
- **`workers_per_1000oz_chamber_basis`, `labour_per_oz_index_chamber_basis`**: all-members employment over all-members gold, on the same 1929 base. This is the headline labour series. It measures the average over all Chamber members, not the margin: see "The margin and the average".

`labour_per_oz_index_primary_producers` is intentionally absent from the main CSV. The fix task specified it as Chamber employment ÷ primary gold producers' output, but the sources print employment for all Chamber members only. In the Minerals Yearbook's Chamber tables (1963 Vol. IV pp. 1097–98, Table 6; 1967 Vol. IV p. 682, Table 5) the employment rows carry no uranium-producer exclusion, unlike the yield and working-cost rows of the 1963 table, which are footnoted "Excludes primarily uranium producers". The tables that do exclude primary uranium producers (Minerals Yearbook 1962 Vol. I p. 620, Table 15; 1967 Vol. I–II p. 544, Table 15) have no employment row. The arithmetic agrees: persons at work +2.7% in 1961, all-members ore milled +2.6%, primary-producer ore milled −5.5%. No source read states the coverage of the employment rows in so many words; this is how the footnotes and the arithmetic were read. The headline labour index is therefore `labour_per_oz_index_chamber_basis` (all-members employment ÷ all-members gold, one population in numerator and denominator). `labour_per_oz_index_members_employment_over_primary_producers_output` is given for completeness but mixes populations and has a definition break between 1960 and 1961.

- **`tons_milled_mt_primary_producers`, `grade_dwt_primary_producers`, `output_moz_primary_producers_derived`**: tonnage and grade on the basis the working costs are on, 1960–67 only, and the output they imply (tons × grade ÷ 20). Use these, not the all-members tons and grade, when relating cost per ton to cost per ounce.
- **`labour_per_oz_index_members_employment_over_primary_producers_output`**: all-members employment over primary producers' output, 1960–67. It is the ratio the fix task's formula produces; see the paragraph above.
- **`derived_flag`, `blank_flag`, `splice_flag`**: which cells in the row are computed, why cells are blank, and the statement that the 1937 splice is not established.
- **`source_ids`, `notes`**: the provenance codes for the row's sources, and remarks on the year.

## The margin and the average

The labour-per-ounce series in this deposit measure the average over all Chamber members. The value of gold is set at the margin — the least favourable condition in use — and the margin's labour per ounce is the old mines' labour per ounce (East Rand, Central Rand, 4.0–4.4 dwt). The average is not the regulator; the margin is.

The old mines' employment is not in this deposit. The sources that might give it were not seen for this build: the Chamber's *Analysis of Working Results*, the Government Mining Engineer's reports and Wilson (1972) were not obtained (see "Sources"), and the Wits Historical Papers were not consulted. The margin's labour per ounce is therefore the missing measurement. The deposit's labour-per-ounce series are the average. Any statement about how the margin's labour per ounce moved in these years is an inference from the average and the old/new mines split, not a measurement. The companion paper ("The Dollar's Anchor: Gold, Fictitious Capital, and the Crisis of Bretton Woods, 1960–1971") states the same distinction: the labour-per-ounce series measure the average, the margin's labour per ounce is the old mines' labour per ounce, the old mines' employment is not in this deposit, and any statement about the margin's movement is an inference from the average and the old/new mines split, not a measurement.

The old/new mines table (`rand_gold_old_new_mines_bis_1962_1967.csv`) gives the old mines' tonnage and grade, and the new mines' tonnage and grade. It does not give the old mines' employment. The table is the evidence for the margin's movement; the employment is the missing measurement.

## Extra columns

- **Rand and dollar costs** (`working_cost_total_rand_000_primary_producers`, `working_cost_per_ton_rand_primary_producers`, `working_cost_per_oz_rand_*`, `working_cost_per_oz_usd_*`): the figures behind the sterling columns, with the same reported and derived split. `gbp_per_rand_used` and `usd_per_gbp_used` are the conversion factors.
- **`grade_dwt_all_members_basis`**: whether the all-members grade is reported, computed, or converted from metric.
- **`europeans_at_work_all_members`, `non_europeans_at_work_all_members`** (1960–62): a different head-count concept printed in the 1963 yearbook, about 14% lower for Europeans and 2% lower for Africans.
- **`wage_bill_europeans_rand_000_all_members`, `wage_bill_africans_rand_000_all_members`, `per_capita_wage_ratio_actual`, `wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis`**: the second wage-weighted series, using each year's actual ratio. Available for 1960, 1961, 1962, 1965, 1970, 1971, and 1969 from a secondary quotation.
- **`realized_price_chamber_members_usd_per_oz`**: average price realized by Chamber members, 1963–71.

## Population by series

Three populations appear in the sources.

- **Republic total**: all South African gold output.
- **All members**: all members of the Transvaal and Orange Free State Chamber of Mines, including mines that were primarily uranium producers (5 mines in 1961–63).
- **Primary producers**: Chamber members excluding primarily uranium producers. The Chamber's working costs are on this basis from 1961. The source makes no exclusion in 1960, so 1960 values in `*_primary_producers` columns are all members. In 1961–67 primary producers account for 97.4% to 99.0% of members' gold.

| Main series | Mines covered | Years |
|---|---|---|
| `output_moz_republic_total` | Republic total | 1960–71 |
| `tons_milled_mt_all_members`, `grade_dwt_all_members` | All members | 1960–71 (grade computed 1961–62; converted from metric 1970–71) |
| `africans_employed_all_members`, `europeans_employed_all_members` | All members | 1960–71 |
| `output_chamber_members_moz` | All members | 1960–71 (1971 derived) |
| `workers_per_1000oz_chamber_basis`, `labour_per_oz_index_chamber_basis` | All members over all members | 1960–71 |
| `workers_per_1000oz_republic_output_basis`, `labour_per_oz_index_republic_output_basis`, `wage_weighted_labour_per_oz_index_republic_output_basis` | All-members employment over Republic output (two populations) | 1960–71 |
| `tons_milled_mt_primary_producers`, `grade_dwt_primary_producers`, `output_moz_primary_producers_derived` | Primary producers | 1960–67; blank 1968–71 |
| `working_cost_total_gbp_primary_producers` | Primary producers | 1960–67; blank 1968–71 |
| `working_cost_per_ton_s_primary_producers` | Primary producers | 1960–71 (the source does not restate the basis after 1967) |
| `working_cost_per_oz_s_reported_primary_producers` | Primary producers | 1960–67 |
| `working_cost_per_oz_s_derived_mixed_basis` | Primary-producer cost per ton over all-members yield (two populations) | 1968–71 |
| `labour_per_oz_index_members_employment_over_primary_producers_output` | All-members employment over primary producers' output (two populations) | 1960–67 |
| `gold_price_london_gbp_per_oz`, `gold_price_usd_per_oz`, `official_price_usd_per_oz` | Not mine-specific | 1960–71 |

The `labour_per_oz_index_primary_producers` column specified in the fix task is not in the main CSV: see the paragraph on it under "What each main column measures". `blank_flag` still names it (in the 1968–71 rows as one of "both primary-producer labour columns"), and Check 5 lists it as not computable.

The extra columns (wage bills, at-work head-counts, realized price) are all members.

**Why employment is read as all members.** No source read says so in so many words.

- The 1963 yearbook's Chamber table (Vol. IV, Table 6) marks the rows that exclude primarily uranium producers with a footnote: yield and working costs. The labour and wage rows are unmarked, and the count of mines is footnoted as including the 5 primarily uranium producers.
- The 1967 yearbook's Chamber table (Vol. IV, Table 5) is headed as production by members of the Chamber. Ore, gold and employees in service are rows of that one table, with no exclusion.
- The tables that exclude primary uranium producers (Vol. I, Table 15 in the 1962 and 1967 editions) have no employment row.
- Between 1960 and 1961, employment rose 2.5% to 2.7% and all-members ore milled rose 2.6%, while primary-producer ore milled fell 5.5%.
- The 1963 yearbook's text calls its Table 6 exclusive of mines primarily producing uranium. That holds only for the rows the table marks.

**1968–71 cost per ton.** The passages read give the figure without restating the exclusion. The series is taken as continuing the primary-producers basis because the 1967 figure printed beside the 1968 one ($8.61) is the Table 15 figure that excludes them.

## Cost per ounce: reported and derived

- `working_cost_per_oz_*_reported_primary_producers`: printed in the source, 1960–67. Blank for 1968–71.
- `working_cost_per_oz_*_derived_mixed_basis`: 1968–71 only, where no source read prints a cost per ounce. It is printed cost per ton divided by printed all-members yield. Blank for 1960–67.
- The derived method overstates, because the cost per ton is for primary producers and the yield is for all members. Measured against the printed figure, the bias is +4.0%, +3.3%, +2.7% and +2.1% in 1964–67. Over 1961–63 it is +6.1%, +4.7% and +4.4%. It falls every year.
- The 1968–71 derived values are not adjusted for the bias. Check 4b lists the cross-checks found for them.

## The 1971 members' output

- The yearbook prints Chamber members' gold for 1971 as 31,398 thousand oz. That exceeds the Republic total (31,389) and contradicts the same table's yield and tonnage (0.421 × 73,615 = 30,992). It is also the BIS figure for the whole country (42nd Annual Report, p. 109).
- The main file uses the derived 30.992. Rounding of the three-figure yield gives a range of 30.955 to 31.029.
- The derived figure agrees with the other printed numbers: tons −1.1% and yield −1.4% give −2.5%, and the BIS text attributes a 2.3% fall in output to ore treated −1.1% and gold content −1.3%. The printed figure would be a fall of 1.2%.
- The printed 31,398 stays in the provenance file with `used_in_main_series = no (flagged)`.

## BIS reports searched for the old/new mines table

| Report | Data year it would add | Table present | What the report has instead |
|---|---|---|---|
| 38th (1968) | 1967 | Yes, p. 111 | The table used for 1962–67 |
| 39th (1969) | 1968 | No | Running text, pp. 104–105 |
| 40th (1970) | 1969 | No | One paragraph, p. 109 |
| 41st (1971) | 1970 | No | One paragraph, p. 123 |
| 42nd (1972) | 1971 | No | Running text, pp. 109–110; nothing on older or newer mines |

- **What was searched.** The whole text layer of each PDF, with spaces ignored, for: operating results; old or older mines; new or newer mines; ore milled; dwt; gold-mining; newer goldfields; older areas or goldfields; marginal mines; profit per ounce. The same search finds the table in the 38th report (contents page and p. 111). The page images of each report's gold section were then viewed.
- **What the text gives.** Statements on older and newer mines for 1968, 1969 and 1970 are in `rand_gold_bis_text_statements_older_newer_mines_1968_1971.csv`, each with its page. Examples: older mines' profit per ounce $2.60 in 1968 against $3.55 in 1967; newer mining areas' production 26.9 million oz in 1969; older goldfields under 10% of output in 1970. No report after the 38th gives tons milled or yield by group.
- **Definitions.** The later reports do not define their groups. The 1968 profit figures for newer goldfields exclude uranium profits, which the 1962–67 table includes. The 1969 "rest of South African output" is everything outside the newer mining areas, not the table's old mines. The statements are therefore kept in a separate file and not joined to the table.
- Nothing was inferred or interpolated for 1968–70. `rand_gold_old_new_mines_bis_1962_1967.csv` is unchanged.

## Files

| File | Contents |
|---|---|
| `rand_gold_1960_1971.csv` | One row per year. Main block (columns 1–28): the brief's columns renamed, the promoted like-for-like columns, the three flag columns, `source_ids`, `notes`. Extra columns follow. |
| `rand_gold_provenance.csv` | One row per data point: source, page, how it was read, conflicts, and a `concept` column for cost rows. The codes in the main file's `source_ids` are this file's `source_id` values. Seven further rows, with no year, are notes on the labour-per-ounce columns; their `concept` says what the column measures. |
| `rand_gold_checks.txt` | The five checks, with discrepancies and pass/fail. |
| `rand_gold_old_new_mines_bis_1962_1967.csv` | BIS table: old fields and new fields, 1962–67. |
| `rand_gold_bis_text_statements_older_newer_mines_1968_1971.csv` | BIS running-text statements on older and newer mines, 1968–70, and the 1971 nil return. Not a continuation of the 1962–67 table. |
| `rand_gold_build.py` | Holds every input value and computes every derived one, including the checks. |

## Units

- **Ton.** Short tons (2,000 lb) for 1960–69. For 1970–71 the source figures are metric tons and were converted at 1.1023113. The 1970 yearbook still labels the row "short tons", but its revised 1969 figure (73,202) is exactly the metric equivalent of the 80,690 thousand short tons printed a year earlier.
- **Dwt.** 20 dwt = 1 fine ounce; grade is 20 × troy ounces per short ton. It is recovery grade (gold recovered per ton milled), not head grade. Yield × tonnage leaves out gold from old tailings and clean-up, a difference of 0.04% or less in 1963–70 and 0.14% in 1960.
- **The 1930s convention is not confirmed.** I found no 1930s source stating the weight of its ton. The BIS 8th Annual Report (p. 40) prints the Transvaal grade both in dwt per ton and per mille (6.47 dwt = 0.00990), and that equivalence holds only for a ton of 2,240 lb.

## Currency

- The sources report in South African currency, not sterling. South Africa decimalised on 14 February 1961 at 2 rand to the South African pound; the 1963 yearbook gives 1959–60 already converted at that rate.
- The 1964–71 cost figures reach us in US dollars, converted by the Bureau of Mines at R1 = US$1.40. They were converted back at 1.40. The 1960–63 rand and dollar prints agree at exactly 1.40.
- Sterling: rand × 1.40 ÷ (dollars per pound). Dollars per pound is 2.80 for 1960–66 and the MeasuringWorth figure for 1967–71 (2.75, 2.39, 2.39, 2.40, 2.44). `gbp_per_rand_used` shows the factor. 1 shilling = £0.05.
- The rand kept its dollar parity when sterling was devalued in November 1967, so the sterling cost columns jump about 15% between 1967 and 1968 while the rand columns do not. The rand columns are the underlying series.
- The rand was devalued late in 1971 (Minerals Yearbook 1971); 1.40 is used for all of 1971.
- `gold_price_london_gbp_per_oz` is the dollar price divided by a two-decimal exchange rate, so it is good to about 0.2%.

## Cost concept

- All cost rows are tagged `working_cost_1960s_definition`. The 1963 yearbook's footnotes define it: exclusive of the cost of treating uranium-bearing slimes and of producing sulfuric acid, and exclusive of primarily uranium producers.
- No source I read says whether development is charged to working costs, and none gives capital expenditure. There is therefore no `total_cost` (broad) row. The only rows tagged `1930s_definition` are the 1932–37 costs per ton from the BIS 8th Annual Report, used in the splice check. The 1930s–1960s cost comparison is approximate.
- Total working cost is blank for 1968–71.

## Sources

**Backbone.** US Bureau of Mines, *Minerals Yearbook*, 1960–1973 editions (Internet Archive). Its South Africa tables reproduce Chamber of Mines statistics, citing the Chamber's annual reports, Union Corporation's report and accounts, or The Mining Journal. Every table used was read from the page image, because the OCR text had errors that mattered (392,730 Africans in 1962 read as 399,730; $11.03 read as $11.08).

**Also used.** Labour Research Service tables for the NUM (1995), built from Chamber data: 1960 employment, and wage bills for 1965, 1970, 1971. BIS Annual Reports: old/new mines table (38th) and the 1932–37 Transvaal table (8th); price, profit per ounce and the old/new statements for 1968–71 (39th–42nd). All BIS figures were read from the page image except the world-production figures still marked as text-layer reads in the provenance file. IMF Annual Reports 1967 and 1969: grade and cost changes. MeasuringWorth: London gold price and dollar–pound rate.

**Not obtained.** Chamber of Mines Annual Reports and *Analysis of Working Results*; Government Mining Engineer reports; *Union Statistics for Fifty Years* and *South African Statistics*; The Mining Magazine; Wilson (1972); Katzen (1964). IMF Staff Papers (1968) was read, but its Tables 2, 7, 8 and 9 are images in the open edition and could not be read. The Reserve Bank *Quarterly Bulletin* employment index was found, but its scan was too garbled to use.

## Breaks and conflicts

| Year | What happens |
|---|---|
| 1960→61 | Chamber costs, cost per ton, cost per ounce and primary-producer tonnage and grade exclude primarily uranium producers from 1961. All-members series are unaffected. The mixed labour ratio breaks here. |
| 1961 | Working cost total: $476,208k (1961 edition, = R340,148k) against a "revised" $460,068k (1962 and 1963 editions) that does not match its own cost per ton. First figure used. |
| 1961–62 | The 1962 yearbook's Table 15 prints "gold recovered" of 22,395 and 24,991 thousand oz. It excludes primary uranium producers but includes non-Chamber properties, so it is not primary producers' output. Not used. |
| 1964 | Republic output 29,111,524 oz (yearbook) against 29,137 thousand (Mining Journal, BIS). African employment first printed 380,749, revised to 380,949. |
| 1967–68 | Sterling devaluation; London market closed 15 March–1 April 1968; two-tier market from 18 March 1968. From 1968 the London price is the free-market price. |
| 1969→70 | Source changes to metric tons. Cost per ton for 1970–71 is taken as per metric ton (unit not stated in the text). The 1970 yearbook says costs rose "nearly $0.20 per ton"; the figures imply $0.36 per short ton. The BIS says average costs rose nearly 3% in 1970; the derived cost per ounce rises 2.8%. |
| 1970 | European employment 38,845 (yearbook) against 38,745 (Labour Research Service). |
| 1971 | Chamber members' gold printed as 31,398 thousand oz; derived 30,992 used (see above). |

The BIS 39th–42nd Annual Reports do not carry the old/new mines operating-results table that the 38th Report prints for 1962–67. The South African passages of the 39th–41st give running-text statements about "newer goldfields", "older areas" and similarly named groups (shares of output, profit per ounce, output changes), recorded in `rand_gold_bis_text_statements_older_newer_mines_1968_1971.csv`; the 42nd gives none. The groupings are not defined in the text, so they cannot be taken to be the same populations as the 1962–67 table's "old mines" (East Rand, Central Rand) and "new mines" (Evander, Far West Rand, Klerksdorp, Orange Free State). Some plainly differ: the shares are of all South African output, the 1968 profit figures for newer goldfields exclude uranium profits, and the 1969 "rest of South African output" is a residual. The file should not be spliced to the 1962–67 table.

Smaller revisions and BIS output figures are in the provenance file.

## Gaps

- **The 1937 labour-index splice is NOT established. The 1929–37 and 1960–71 series should be presented as two series with a marked break until a 1937 employment figure on the Chamber basis is obtained (Wilson 1972 appendix; Chamber annual report 1937; IMF Staff Papers 1968 Table 9).** Every row of the main file says so in `splice_flag`. The labour indexes use Paper 2's 1929 base (19.9806 workers per 1,000 oz), carried over unverified; the `workers_per_1000oz_*` columns are free of it.
- Labour index on the primary-producers basis: not computable; employment is given for all members only.
- Primary-producer tonnage, grade and output, 1968–71: blank. All-members figures were not substituted.
- Old/new mines table, 1968–71: not in the BIS reports.
- Working cost total, 1968–71: blank.
- Cost per ounce, 1968–71: derived, not printed.
- Actual wage ratio, 1963, 1964, 1966, 1967, 1968: blank. 1969 is Wilson's 20.1 as quoted in a book review.
- Price received by producers, 1960–62: blank.
- Employment split between producing and developing mines: not in any source read.
- Individual-mine table: not obtained.
- Old mines' employment, and with it the margin's labour per ounce: not in any source read. See "The margin and the average".

## Points where the brief did not match the sources

- Costs are in rand, and the relevant decimalisation is South Africa's in 1961.
- By the 1960s the Chamber's figures cover the Orange Free State, Klerksdorp, Far West Rand and Evander fields as well as the old Rand. The 1960–71 series is "Chamber of Mines members", not "Witwatersrand/Transvaal".
- The Chamber's headline grade and cost exclude primarily uranium producers from 1961, so grade exists on two bases.
- Paper 2's 1937 tons milled (53.1m) and grade (4.3 dwt) differ from the BIS 8th Annual Report's Transvaal table (51.1m, 4.46 dwt) by about 4% in offsetting directions. The same BIS table matches Paper 2 for 1932, 1935 and 1936.

## Still needs an archive or a library

- Chamber of Mines Annual Reports 1960–71: employment and tonnage of primary producers, wage bills by race for the missing years, cost per ounce and cost totals for 1968–71, the producing/developing split, and the cost definition.
- Chamber *Analysis of Working Results*: the individual-mine table, from which the old/new split for 1968–71 could be rebuilt.
- Wilson (1972) appendices: annual earnings by race, and a 1937 figure on the same basis as the 1960s.
- The old mines' employment (East Rand, Central Rand), 1960–67. With the old mines' gold, which the BIS table prints for 1962–67, it gives the margin's labour per ounce: the measurement that would turn an inference about the margin into a demonstration. Places to look: the Chamber's *Analysis of Working Results* (UNISA library, Minerals Council library); Wilson (1972), whose contents list an appendix on the size of gold mines in 1936 and 1969; the Government Mining Engineer's reports (South African National Archives, British Library); the Wits Historical Papers (individual mine records). None of these was seen for this build. Whether each gives employment mine by mine, and the library holdings named, are not confirmed.
- A mine-level panel for 1964, 1966 and 1969–79, transcribed from Department of Mines statistics, is described at lwilsesamson.com/sa-apartheid-economy-data. I could not open its data files, and its own notes say part of it was machine-extracted and not page-checked.

## Use of MeasuringWorth data

MeasuringWorth asks to be contacted before a table of more than five consecutive years of its data is published.

## Column names: old to new

| Old name | New name |
|---|---|
| `output_moz` | `output_moz_republic_total` |
| `tons_milled_mt` | `tons_milled_mt_all_members` |
| `grade_dwt` | `grade_dwt_all_members` |
| `africans_employed`, `europeans_employed` | `africans_employed_all_members`, `europeans_employed_all_members` |
| `workers_per_1000oz` | `workers_per_1000oz_republic_output_basis` |
| `labour_per_oz_index` | `labour_per_oz_index_republic_output_basis` |
| `wage_weighted_labour_per_oz_index` | `wage_weighted_labour_per_oz_index_republic_output_basis` |
| `working_cost_total_gbp` | `working_cost_total_gbp_primary_producers` |
| `working_cost_per_ton_s` | `working_cost_per_ton_s_primary_producers` |
| `working_cost_per_oz_s` | `working_cost_per_oz_s_reported_primary_producers` (1960–67) and `working_cost_per_oz_s_derived_mixed_basis` (1968–71) |
| `working_cost_total_rand_000`, `working_cost_per_ton_rand` | same names with `_primary_producers` added |
| `working_cost_per_oz_rand`, `working_cost_per_oz_usd` | split the same way as the shilling column |
| `cost_per_oz_basis` | dropped; the split is in the column names |
| `grade_basis` | `grade_dwt_all_members_basis` |
| `tons_milled_primary_gold_mt` | `tons_milled_mt_primary_producers` |
| `grade_primary_gold_dwt` | `grade_dwt_primary_producers` |
| `europeans_at_work`, `non_europeans_at_work` | same names with `_all_members` added |
| `wage_bill_europeans_rand_000`, `wage_bill_africans_rand_000` | same names with `_all_members` added |
| `wage_weighted_index_actual_ratio` | `wage_weighted_labour_per_oz_index_actual_ratio_republic_output_basis` |
| `realized_price_chamber_usd_per_oz` | `realized_price_chamber_members_usd_per_oz` |

Unchanged names: `year`, the three price columns, `output_chamber_members_moz`, `workers_per_1000oz_chamber_basis`, `labour_per_oz_index_chamber_basis`, `per_capita_wage_ratio_actual`, `gbp_per_rand_used`, `usd_per_gbp_used`, `source_ids`, `notes`.

The fix task named three renames (labour index, grade, cost per ounce). The others were renamed on the same rule, so that no header leaves the population open.
