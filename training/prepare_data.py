import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd
from sklearn.model_selection import train_test_split


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SEED = 42
# Original BBC News dataset (Greene & Cunningham, 2006) from its publisher.
# We use this copy because it keeps capitals and punctuation, so training
# text looks like the articles a user will paste into the app.
DATASET_URL = "http://mlg.ucd.ie/files/datasets/bbc-fulltext.zip"
ZIP_PATH = DATA_DIR / "bbc-fulltext.zip"
# The publisher only offers plain HTTP, so the file is checked against its
# known SHA-256 fingerprint before use.
ZIP_SHA256 = "a351031a62325b3d7ff13146eeb035c22feca8290913b5183d1ff3be35109495"

# HuffPost News Category Dataset (Misra, 2022; CC BY 4.0): headlines and short
# descriptions from 2012-2022. Adds modern, American news to the 2004-05 BBC
# articles, so the model knows newer topics (smartphones, social media, Trump).
HUFFPOST_URL = "https://huggingface.co/datasets/heegyu/news-category-dataset/resolve/main/data.json"
HUFFPOST_PATH = DATA_DIR / "huffpost" / "data.json"
HUFFPOST_SHA256 = "2cfc51fa4a82a96ecbe251fa383737aa1dea2e0a517f61dece633fcc25a4a065"
HUFFPOST_LABELS = {
    "BUSINESS": "business",
    "MONEY": "business",
    "ENTERTAINMENT": "entertainment",
    "POLITICS": "politics",
    "SPORTS": "sport",
    "TECH": "tech",
}
HUFFPOST_PER_CATEGORY = 2000  # tech only has about 2,000, so every category gets the same
# Version 3: HuffPost has far more than 2,000 items for most categories
# (35,000 politics), so up to this many per category go into TRAINING ONLY.
# Validation and test stay exactly as in version 2, so scores stay comparable.
# Training then uses class weights so the smaller categories still count fully.
HUFFPOST_MAX_TRAIN_PER_CATEGORY = 5000

# BBC News 2017-25 (RealTimeData monthly collection, Li et al., AAAI 2024):
# recent FULL articles, so the model also learns modern long-form news. Pinned
# to one fixed version of the dataset so the download is always the same. No
# licence is stated; used here for academic research only, not redistributed.
RECENT_REPO = "RealTimeData/bbc_news_alltime"
RECENT_REVISION = "8dd1ecdc92ac43f9c04a3da3e945537dbb08179b"
RECENT_DIR = DATA_DIR / "bbc_recent"
RECENT_PER_CATEGORY = 1500
# The BBC's own section names that match our categories. Sport is taken from
# the link instead (bbc.co.uk/sport/...), because it has dozens of sections.
RECENT_SECTIONS = {
    "Business": "business",
    "UK Politics": "politics",
    "Politics": "politics",
    "Scotland politics": "politics",
    "Wales politics": "politics",
    "Election 2019": "politics",
    "Entertainment & Arts": "entertainment",
    "Technology": "tech",
}
RECENT_MIN_WORDS = 80  # skips picture galleries and video pages


def download(url: str, path: Path, sha256: str) -> None:
    """Download once, and refuse a file whose fingerprint does not match."""
    if not path.exists():
        with urlopen(url, timeout=120) as response:
            path.write_bytes(response.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        path.unlink()
        raise SystemExit(f"{path.name} does not match its expected SHA-256 and was deleted. Try again.")


def load_articles() -> pd.DataFrame:
    """Read every bbc/<label>/<id>.txt file in the zip into one table."""
    download(DATASET_URL, ZIP_PATH, ZIP_SHA256)
    rows = []
    with ZipFile(ZIP_PATH) as archive:
        # Sorted so the row order (and therefore the split) is always the same.
        for name in sorted(archive.namelist()):
            parts = name.split("/")
            if len(parts) != 3 or not name.endswith(".txt"):
                continue
            # A few files contain bytes that are not valid UTF-8 (e.g. a pound sign).
            text = archive.read(name).decode("utf-8", errors="replace")
            rows.append({"text": text, "label": parts[1]})
    return pd.DataFrame(rows)


def load_huffpost() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (balanced sample, extra training items)."""
    HUFFPOST_PATH.parent.mkdir(parents=True, exist_ok=True)
    download(HUFFPOST_URL, HUFFPOST_PATH, HUFFPOST_SHA256)
    rows = pd.read_json(HUFFPOST_PATH, lines=True)
    rows = rows[rows["category"].isin(HUFFPOST_LABELS)]
    rows = rows.drop_duplicates(subset="headline")
    rows["text"] = rows["headline"].str.strip() + ". " + rows["short_description"].str.strip()
    rows["label"] = rows["category"].map(HUFFPOST_LABELS)
    # The same number of articles per category, picked at random (but repeatably).
    balanced = rows.groupby("label").sample(n=HUFFPOST_PER_CATEGORY, random_state=SEED)
    rest = rows.drop(balanced.index)
    extra_per_label = HUFFPOST_MAX_TRAIN_PER_CATEGORY - HUFFPOST_PER_CATEGORY
    extra = pd.concat(part.sample(n=min(len(part), extra_per_label), random_state=SEED)
                      for _, part in rest.groupby("label"))
    return balanced[["text", "label"]], extra[["text", "label"]]


def load_recent_bbc() -> pd.DataFrame:
    """BBC articles from 2017-25, labelled by the section the BBC filed them under."""
    RECENT_DIR.mkdir(parents=True, exist_ok=True)
    api = f"https://huggingface.co/api/datasets/{RECENT_REPO}/revision/{RECENT_REVISION}"
    with urlopen(api, timeout=60) as response:
        files = [f["rfilename"] for f in json.load(response)["siblings"] if f["rfilename"].endswith(".parquet")]
    frames = []
    for name in sorted(files):
        path = RECENT_DIR / (name.split("/")[0] + ".parquet")  # one file per month, e.g. 2024-06.parquet
        if not path.exists():
            with urlopen(f"https://huggingface.co/datasets/{RECENT_REPO}/resolve/{RECENT_REVISION}/{name}", timeout=120) as response:
                path.write_bytes(response.read())
        frames.append(pd.read_parquet(path, columns=["title", "section", "content", "link"]))
    rows = pd.concat(frames, ignore_index=True)
    rows["label"] = rows["section"].map(RECENT_SECTIONS)
    rows.loc[rows["link"].str.contains("/sport/", na=False), "label"] = "sport"
    rows = rows[rows["label"].notna() & ~rows["link"].str.contains("/videos/|/live/|/av/", na=False)]
    rows["text"] = (rows["title"].fillna("") + ". " + rows["content"].fillna("")).str.replace(r"\s+", " ", regex=True).str.strip()
    rows = rows[rows["content"].fillna("").str.split().str.len() >= RECENT_MIN_WORDS]
    rows = rows.drop_duplicates(subset="title")
    rows = rows[~rows["text"].map(dedup_key).duplicated()]
    rows = pd.concat(part.sample(n=min(len(part), RECENT_PER_CATEGORY), random_state=SEED)
                     for _, part in rows.groupby("label"))
    return rows[["text", "label"]]


def split(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Stratified 80/10/10 train/validation/test split."""
    train, holdout = train_test_split(frame, test_size=0.2, stratify=frame["label"], random_state=SEED)
    val, test = train_test_split(holdout, test_size=0.5, stratify=holdout["label"], random_state=SEED)
    return train, val, test


def dedup_key(text: str) -> str:
    """First 200 letters and digits. The BBC republished some stories with a
    few words changed or extra paragraphs added; those share the same opening,
    so this treats them as one article and they cannot leak across splits."""
    return re.sub(r"[^a-z0-9]", "", text.lower())[:200]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    bbc = load_articles()
    raw_count = len(bbc)
    bbc["text"] = bbc["text"].str.replace(r"\s+", " ", regex=True).str.strip()
    bbc = bbc[bbc["text"] != ""]
    bbc = bbc[~bbc["text"].map(dedup_key).duplicated()]
    print(f"BBC News 2004-05: {raw_count} articles, {len(bbc)} after removing duplicates")

    huffpost, huffpost_extra = load_huffpost()
    for frame in (huffpost, huffpost_extra):
        frame["text"] = frame["text"].str.replace(r"\s+", " ", regex=True).str.strip()
    print(f"HuffPost 2012-22: {len(huffpost)} articles ({HUFFPOST_PER_CATEGORY} per category) "
          f"+ {len(huffpost_extra)} extra for training")

    recent = load_recent_bbc()
    print(f"BBC News 2017-25: {len(recent)} articles (up to {RECENT_PER_CATEGORY} per category)")
    print(recent["label"].value_counts().to_string())

    # Each source is split on its own, so all appear in train, validation and
    # test in the same proportions. The BBC 2004-05 and HuffPost splits are the
    # same as in version 2; the extra HuffPost items only go into training.
    splits = {"train": [], "val": [], "test": []}
    for source, frame in (("bbc", bbc), ("huffpost", huffpost), ("bbc_recent", recent)):
        for name, part in zip(splits, split(frame)):
            splits[name].append(part.assign(source=source))
    splits["train"].append(huffpost_extra.assign(source="huffpost"))

    labels = sorted(bbc["label"].unique())
    for name, parts in splits.items():
        frame = pd.concat(parts, ignore_index=True)
        frame.to_csv(DATA_DIR / f"{name}.csv", columns=["text", "label", "source"], index=False)
        print(f"\n{name}: {len(frame)} rows")
        print(pd.crosstab(frame["label"], frame["source"], margins=True, margins_name="total").to_string())

    (DATA_DIR / "labels.json").write_text(json.dumps(labels, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
