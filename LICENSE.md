# Licences

Copyright (c) 2026 Jehu Eaves

## Data and documentation: CC BY 4.0

The CSV files, `rand_gold_checks.txt`, `rand_gold_method_notes.md` and `README.md` are licensed under the Creative Commons Attribution 4.0 International licence (CC BY 4.0).

Licence text: https://creativecommons.org/licenses/by/4.0/legalcode

Suggested attribution: Jehu Eaves, "South African gold mining labour and cost series, 1960–1971", with the Zenodo DOI.

## Third-party data not covered by these licences

The following figures come from MeasuringWorth (https://www.measuringworth.com) and remain © MeasuringWorth. Their reuse is subject to MeasuringWorth's own terms.

- The London market gold price and the US official gold price, 1960–71. Source: Lawrence H. Officer and Samuel H. Williamson, "The Price of Gold, 1257-Present", MeasuringWorth. In these files: the columns `gold_price_usd_per_oz` and `official_price_usd_per_oz`, and the provenance rows with `source_id` MWG.
- The dollar–pound exchange rate, 1960–71. Source: Lawrence H. Officer, "Dollar-Pound Exchange Rate From 1791", MeasuringWorth. In these files: the provenance rows with `source_id` MWX, and the 1967–71 values of `usd_per_gbp_used`.

The column `gold_price_london_gbp_per_oz` is computed from those two series. The same figures appear as input values in `rand_gold_build.py`.

Figures transcribed from other publications are cited to their sources in `rand_gold_provenance.csv`.

## Code: MIT

`rand_gold_build.py` is licensed under the MIT License, apart from the third-party figures noted above.

MIT License

Copyright (c) 2026 Jehu Eaves

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
