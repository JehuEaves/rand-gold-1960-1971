# Rand gold series, 1960–1971

[![DOI](https://zenodo.org/badge/github/1491509194.svg)](https://doi.org/10.5281/zenodo.25061602)

Annual series for South African gold mining, 1960–1971: labour per ounce, working costs per ton and per ounce, tons milled, grade, output and the gold price, with a page-level source for every figure. It extends the 1929–1937 series in the working paper "The Value of Gold and the Monetary Expression of Labour Time, 1929–1937" (called Paper 2 in these files).

Archived on Zenodo:

- This version: v1.1.0. Its DOI is on its Zenodo record.
- Latest version: https://doi.org/10.5281/zenodo.25061602

## Before you use the series

- The 1929–37 and 1960–71 labour series are not spliced. No 1937 employment figure on the 1960s basis was found, so treat them as two series with a marked break. Every row says so in `splice_flag`.
- Nothing is interpolated. `blank_flag` says why a cell is empty, and `derived_flag` lists the cells that are computed, not printed in a source.
- Each column names the mines it covers: the Republic total, all Chamber of Mines members, or primary gold producers. `rand_gold_method_notes.md` explains the three and says which labour series to use.
- The labour-per-ounce columns measure an average, with all Chamber members' employment in the numerator. The value of gold is set at the margin; the margin's labour per ounce is the old mines' labour per ounce, and the old mines' employment is not in this deposit. See "The margin and the average" in `rand_gold_method_notes.md`.

## Files

| File | Contents |
|---|---|
| `rand_gold_method_notes.md` | Definitions, units, currency, breaks and gaps. Start here. |
| `rand_gold_1960_1971.csv` | The series, one row per year. |
| `rand_gold_provenance.csv` | One row per data point: source, page, how it was read, conflicts. Seven further rows are notes on the labour-per-ounce columns. |
| `rand_gold_checks.txt` | Five arithmetic checks and their results. |
| `rand_gold_old_new_mines_bis_1962_1967.csv` | BIS table of old and new mines, 1962–67. |
| `rand_gold_bis_text_statements_older_newer_mines_1968_1971.csv` | BIS running-text statements on older and newer mines, 1968–71. Not a continuation of the 1962–67 table. |
| `rand_gold_build.py` | Holds every input value and writes the four CSV files and the checks file. |

## Rebuilding

Python 3, standard library only. Set `RAND_OUT` to the folder the files should be written to:

    RAND_OUT=. python3 rand_gold_build.py

The method notes are written by hand.

## Licence

- Data and documentation (the CSV files, the checks file, the method notes, this README): CC BY 4.0.
- Code (`rand_gold_build.py`): MIT.
- Not covered by either licence: the London market gold price, the US official gold price and the dollar–pound exchange rate for 1960–71. They come from MeasuringWorth and remain © MeasuringWorth.

Details are in `LICENSE.md`.

## Citation

Eaves, Jehu (2026). South African gold mining labour and cost series, 1960–1971 (v1.1.0). Zenodo. https://doi.org/10.5281/zenodo.25061602

## Sources

US Bureau of Mines, *Minerals Yearbook* (1960–1973 editions); Bank for International Settlements, Annual Reports; International Monetary Fund, Annual Reports; Labour Research Service statistical tables (1995); MeasuringWorth (Officer and Williamson, "The Price of Gold, 1257-Present"; Officer, "Dollar-Pound Exchange Rate From 1791"). Page references for every figure are in `rand_gold_provenance.csv`.
