"""Reproducible fetcher for public/synthetic datasets into git-ignored data/raw/ folders."""

import argparse
from pathlib import Path
import shutil
import urllib.request
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[2]

UCI_DIABETES_URL = (
    "https://archive.ics.uci.edu/static/public/296/"
    "diabetes+130-us+hospitals+for+years+1999-2008.zip"
)

KAGGLE_DATASETS = {
    "clinical-risk-shap": "uom190346a/synthetic-clinical-tabular-dataset",
    "hospital-readmission-30k": "siddharth0935/hospital-readmission-predictionsynthetic-dataset",
    "hospital-ops-analytics": "abbas829/healthcare-patient-analytics-dataset",
}


def fetch_uci_diabetes() -> Path:
    dest_dir = REPO_ROOT / "use-cases" / "inpatient-plos" / "data" / "raw"
    dest_dir.mkdir(parents=True, exist_ok=True)
    target_csv = dest_dir / "diabetic_data.csv"
    if target_csv.exists():
        print(f"[fetch] UCI Diabetes already present: {target_csv}")
        return dest_dir

    zip_path = dest_dir / "uci_diabetes_130.zip"
    print(f"[fetch] Downloading UCI Diabetes 130-US Hospitals from {UCI_DIABETES_URL} ...")
    urllib.request.urlretrieve(UCI_DIABETES_URL, zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_dir)
    zip_path.unlink(missing_ok=True)
    extracted = sorted(p.name for p in dest_dir.glob("*.csv"))
    print(f"[fetch] Extracted UCI Diabetes CSVs -> {dest_dir}: {extracted}")
    return dest_dir


def fetch_kaggle_dataset(use_case_slug: str, dataset_ref: str) -> bool:
    import kagglehub

    dest_dir = REPO_ROOT / "use-cases" / use_case_slug / "data" / "raw"
    dest_dir.mkdir(parents=True, exist_ok=True)
    existing = list(dest_dir.glob("*.csv"))
    if existing:
        print(f"[fetch] {use_case_slug} already present: {[p.name for p in existing]}")
        return True

    print(f"[fetch] Downloading Kaggle '{dataset_ref}' for {use_case_slug} ...")
    try:
        cached_path = Path(kagglehub.dataset_download(dataset_ref))
        copied = []
        for src in cached_path.rglob("*.csv"):
            dst = dest_dir / src.name
            shutil.copy2(src, dst)
            copied.append(dst.name)
        print(f"[fetch] Copied {use_case_slug} CSVs -> {dest_dir}: {copied}")
        return bool(copied)
    except Exception as exc:
        print(
            f"[fetch] Could not auto-download '{dataset_ref}': {exc}\n"
            f"        Manual fallback: download from https://www.kaggle.com/datasets/{dataset_ref} "
            f"and place CSV(s) in {dest_dir}"
        )
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch public/synthetic datasets for active use cases.")
    parser.add_argument(
        "--only",
        choices=["all", "uci", *KAGGLE_DATASETS.keys()],
        default="all",
        help="Fetch all datasets or a specific use case.",
    )
    args = parser.parse_args()

    if args.only in ("all", "uci"):
        fetch_uci_diabetes()

    for slug, ref in KAGGLE_DATASETS.items():
        if args.only in ("all", slug):
            fetch_kaggle_dataset(slug, ref)


if __name__ == "__main__":
    main()
