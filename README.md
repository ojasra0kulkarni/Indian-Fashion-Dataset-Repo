# Indian Fashion Dataset & Classification Project

An ecosystem for scraping, curating, and classifying Indian fashion items — sarees, kurtas, dhotis, lehengas, and other modern/ethnic wear.

## Repository structure

### 🧹 `Curation_Tool/`
A keyboard-optimized web app (React/Vite + FastAPI) for rapid review and annotation of scraped images — reclassify items and clean up the dataset quickly.

### 🕷️ `Scrapers/`
Parallelized scraping scripts that build the dataset:
- **`Multi_Class_Scrapers/`** — one scraper per clothing category (sarees, kurtas, dhotis, sherwanis, lehengas, footwear, accessories, etc.) pulling images from e-commerce platforms
- **`Fabric_Scrapers/`** — scrapers targeting specific fabric types

### 🧵 `Fabric_Classifier/`
A modeling pipeline for identifying fabric type from images — model definitions (`Model.py`, `Model_improved.py`), data-cleaning utilities, and a Flask web interface (`app.py`) for inference.

## Getting started

### Prerequisites
- Python 3.9+
- Node.js (for the Curation Tool)
- PyTorch

### Setup

```bash
git clone https://github.com/ojasra0kulkarni/Indian-Fashion-Dataset-Repo.git
cd Indian-Fashion-Dataset-Repo
```

**Curation Tool** — see `Curation_Tool/` for its own Vite/FastAPI setup (`run_app.py` starts the backend).

**Scrapers** — navigate to `Scrapers/Multi_Class_Scrapers/` or `Scrapers/Fabric_Scrapers/` and run the scraper for the category you need. Requires `selenium`/`beautifulsoup4`-style scraping dependencies.

**Fabric Classifier** — `cd Fabric_Classifier && python app.py` to run the inference web UI, once trained model weights are in place.

## Note on large files

Model weights (`*.pth`), datasets, and zip archives are git-ignored and not hosted in this repository — place them in the directories the scripts expect before running.
