from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

EMBER = "https://files.ember-energy.org/public-downloads/generation/outputs/"
EEHC = "http://www.moee.gov.eg/english_new/EEHC_Rep/"

FILES = {
    RAW / "ember" / "release_generation_monthly_global.csv": EMBER + "release_generation_monthly_global.csv",
    RAW / "eehc" / "2018-2019en.pdf": EEHC + "2018-2019en.pdf",
    RAW / "eehc" / "REP2021-2022en.pdf": EEHC + "REP2021-2022en.pdf",
    RAW / "eehc" / "REP2021-2022-AR-En.pdf": EEHC + "REP2021-2022-AR-En.pdf",
    RAW / "eehc" / "AnnualReport2024En.pdf": EEHC + "AnnualReport2024En.pdf",
}


def main():
    for path, url in FILES.items():
        if path.exists():
            print(f"exists  {path.relative_to(ROOT)}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        urlretrieve(url, tmp)
        tmp.replace(path)
        print(f"fetched {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
