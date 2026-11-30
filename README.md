# Egypt electricity generation: Ember versus the national utility reports

This project compares Egypt's electricity generation in Ember's monthly data with the annual reports of the Egyptian Electricity Holding Company (EEHC), for the fiscal years 2018/19 to 2023/24.

## Summary

- Total generation agrees within 0.5% in every fiscal year.
- Hydro agrees to 0.0% in three of the six years. It differs by 1.0% in 2018/19, -2.2% in 2019/20 and -5.6% in 2021/22.
- Wind and solar is 6.7% to 10.9% higher in Ember in five of the six years. In 2019/20 it is 5.4% lower.
- The one year where wind and solar is lower in Ember is the year that spans a documented change of source in Ember's Egypt series (January 2020). Ember's monthly solar value rises from 0.137 TWh in December 2019 to 0.403 TWh in January 2020.
- EEHC's 2023/24 report counts private BOOT plants inside "Thermal" and also lists them on a separate line. The components of that table add up to the total only when the BOOT line is left out. In the earlier reports, the components add up to the total with BOOT as a separate line.

![Ember versus EEHC](outputs/ember_vs_eehc.png)

## Data

| Source | What was used | Period | Access |
|---|---|---|---|
| Ember, Monthly Electricity Data | Egypt, monthly generation by source (TWh) | July 2018 to June 2024 | [release_generation_monthly_global.csv](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv), CC-BY-4.0 |
| EEHC Annual Report 2018/2019 | Summary table, fiscal year 2018/19 | PDF page 13 | [2018-2019en.pdf](http://www.moee.gov.eg/english_new/EEHC_Rep/2018-2019en.pdf) |
| EEHC Annual Report 2020/2021 | Summary table, fiscal years 2019/20 and 2020/21 | PDF page 13 | [REP2021-2022en.pdf](http://www.moee.gov.eg/english_new/EEHC_Rep/REP2021-2022en.pdf) |
| EEHC Annual Report 2021/2022 | Summary table, fiscal years 2020/21 and 2021/22 | PDF page 183 (scanned) | [REP2021-2022-AR-En.pdf](http://www.moee.gov.eg/english_new/EEHC_Rep/REP2021-2022-AR-En.pdf) |
| EEHC Annual Report 2023/2024 | Summary table, fiscal years 2022/23 and 2023/24 | PDF pages 6 and 11 | [AnnualReport2024En.pdf](http://www.moee.gov.eg/english_new/EEHC_Rep/AnnualReport2024En.pdf) |

The EEHC reports are listed on the [Ministry of Electricity and Renewable Energy reports page](http://www.moee.gov.eg/english_new/report.aspx). According to [Ember's methodology (v1.6)](https://files.ember-energy.org/public-downloads/ember_electricity_data_methodology.pdf), Ember's monthly Egypt data takes renewables from Egyptera until the end of 2019 and from NREA from 2020 onwards. Fossil generation is taken from Egyptera until May 2023, and after that it is calculated as total generation (CAPMAS) minus renewable generation (NREA). Ember's annual Egypt data comes from the Energy Institute and was not used here.

## Method

1. The Ember monthly data for Egypt is summed over July to June, so that each total matches an EEHC fiscal year. Every fiscal year was checked to have all 12 months.
2. The EEHC summary tables were transcribed into `data/eehc_generation.csv`. Each value is stored with its report, its PDF page and the value as printed.
3. Each transcribed value from a text page is checked by the script against the words on that page. The 14 values from the scanned 2021/22 report cannot be checked this way and were read from the page image. They were checked by hand: the 2020/21 values are identical to the same year in the 2020/21 report, and the 2021/22 values reproduce the "Variation %" printed beside them.
4. For every report and year, the components are checked to add up to the printed total. The `in_sum` column marks the BOOT lines of the 2023/24 report, which are already part of "Thermal" (page 11 of that report lists them under "Steam" in "Total Thermal").
5. When a fiscal year was transcribed from two reports, the later report is used. Only 2020/21 was transcribed twice, and both reports give 204,794 GWh.
6. Four categories are compared: total generation, hydro, wind and solar (EEHC "New and Renewable Energy"), and other (total minus hydro minus wind and solar), which is mostly fossil.

## Results

Ember minus EEHC, in % of the EEHC value:

| Fiscal year | Total | Hydro | Wind and solar | Other |
|---|---|---|---|---|
| 2018/19 | 0.1 | 1.0 | 10.5 | -0.2 |
| 2019/20 | -0.2 | -2.2 | -5.4 | 0.2 |
| 2020/21 | -0.1 | 0.0 | 6.7 | -0.5 |
| 2021/22 | -0.1 | -5.6 | 9.6 | -0.3 |
| 2022/23 | 0.5 | 0.0 | 10.9 | -0.1 |
| 2023/24 | 0.3 | 0.0 | 8.0 | -0.1 |

The values in TWh are in `outputs/comparison.csv`.

## Open questions

- The cause of the wind and solar gap was not found. EEHC's footnote (5) limits its "New and Renewable Energy" line to plants connected to the national unified grid. Whether Ember's NREA-based series includes generation outside that scope was not checked.
- The step in Ember's solar series in January 2020 falls on the date of its change of source. Whether the earlier Egyptera series left out some plants was not checked.
- The hydro differences in 2019/20 and 2021/22 were not explained. In the other years, the two hydro series agree almost exactly, which suggests a shared upstream source.

## Notes on the source files

- The file `REP2021-2022en.pdf` holds the 2020/2021 report, not the 2021/2022 one.
- The 2019/2020 report (`finalaEN19-20.pdf`) and the 2021/2022 report are scans without a text layer. The file `REP2022-2023en.pdf` is the Arabic edition.
- The 2023/2024 report changes the structure of the summary table, as described in the summary.

## Reproduce

```
pip install -r requirements.txt
python src/fetch.py
python src/compare.py
```

`fetch.py` downloads the Ember CSV and the four EEHC reports into `data/raw/`. `compare.py` checks the transcription, builds the comparison and writes `outputs/comparison.csv`, `outputs/eehc_revisions.csv` and `outputs/ember_vs_eehc.png`.

## Licence and citation

Ember data is released under CC-BY-4.0: Ember, Monthly Electricity Data (accessed 30 November 2026). EEHC data is taken from the EEHC annual reports listed above.

Author: Rahma Hesham El-Hamouly
