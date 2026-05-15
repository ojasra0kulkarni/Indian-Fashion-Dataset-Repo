# Indian Fashion Dataset & Classification Project

Welcome to the **Indian Fashion Dataset & Classification Project**! This repository is a comprehensive ecosystem for scraping, cleaning, curating, and classifying Indian fashion items.

## 📁 Repository Structure

We have compartmentalized the project into the following key components:

### 1. 🧹 `Curation_Tool/`
A high-speed, keyboard-optimized web application (React/Vite + FastAPI) designed for rapid curation and annotation of fashion images. It allows you to swiftly review scraped images, reclassify them, and clean up the dataset.

### 2. 🕷️ `Scrapers/`
Contains parallelized scraping scripts to build our robust fashion dataset.
- **`Multi_Class_Scrapers/`**: Scripts and generated scrapers to pull images for various clothing categories (e.g., sarees, kurtas, dhotis, modern wear) from e-commerce platforms.
- **`Fabric_Scrapers/`**: Specialized scrapers targeting specific fabric types (e.g., Silk, Denim, Leather, Wool).

### 3. ⚙️ `Data_Processing/`
Utility scripts for handling the raw scraped data. Includes tools to:
- Balance the dataset across different classes.
- Consolidate data from multiple sources.
- Normalize and process images.
- Count and verify dataset distributions.

### 4. 🧠 `Multi_Head_Classifier/`
The core modeling directory for predicting hierarchical taxonomy of fashion items (Category -> Subcategory). Contains:
- Inference scripts (`infer_mapping.py`).
- Gradio applications for easy demonstration.
- Utility tools to test models.

### 5. 🧵 `Fabric_Classifier/`
A separate modeling pipeline focused specifically on identifying the fabric of clothing items. Contains model definitions, training scripts, and its own web interface for inference.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Node.js (for the Curation Tool)
- PyTorch

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ojasra0kulkarni/Indian-Fashion-Dataset-Repo.git
   cd Indian-Fashion-Dataset-Repo
   ```

2. **Curation Tool:**
   Navigate to `Curation_Tool/` to start the frontend and backend servers. See the README/package.json within for specific Vite and FastAPI commands.

3. **Running Scrapers:**
   Navigate to `Scrapers/` and run the specific category scraper. Ensure you have the required dependencies (like `selenium` or `beautifulsoup4`) installed.

---

## 📝 Note on Large Files
Due to GitHub's file size limits, large model weights (`*.pth`), datasets, and zip files are ignored via `.gitignore` and are not hosted directly in this repository. Ensure you place your datasets in the appropriate directories as expected by the scripts before running them.
