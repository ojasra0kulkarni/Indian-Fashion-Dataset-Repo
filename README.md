# FashionCuration Tool

A lightning-fast, keyboard-optimized web application for reviewing, curating, and cleaning large fashion image datasets for machine learning.

Built with **FastAPI** (Backend) and **React + Tailwind** (Frontend).

## Features

- **Blazing Fast Navigation**: Use keyboard shortcuts to rapidly review tens of thousands of images.
- **Interactive Cropping**: Instant, interactive drag-and-resize crop tool that overwrites the original image.
- **Quick Reclassification**: Move images to other classes with a single click.
- **Ambiguity Warnings**: Define common class confusions (e.g., `kurta` vs `sherwani`) in the config to show real-time reminders.
- **Safe Deletion**: Images are moved to a `rejected_images` folder instead of permanent deletion.
- **Live Analytics**: Real-time progress tracking across the entire dataset.

## Setup Instructions

### 1. Backend Setup (Python)

Create and activate a virtual environment:

```powershell
cd curation_tool
python -m venv venv
.\venv\Scripts\activate
```

Install backend dependencies:

```powershell
pip install -r backend/requirements.txt
```

### 2. Frontend Setup (Node.js)

Install frontend dependencies:

```powershell
cd curation_tool
npm install
```

## Running the Application

You can use the provided runner script to start both servers simultaneously:

```powershell
# Ensure your virtual environment is active!
.\venv\Scripts\activate
python run_app.py
```

Alternatively, run them separately:

**Terminal 1 (Backend):**
```powershell
cd curation_tool/backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 (Frontend):**
```powershell
cd curation_tool
npm run dev
```

Open your browser to `http://localhost:5173/`.

## Configuration

Edit `backend/config.py` to change the `DATASET_PATH` or update the `CLASS_DESCRIPTIONS` dictionary with new fashion classes and ambiguity warnings.

## Keyboard Shortcuts

- `D` or `Right Arrow` : Next Image
- `A` or `Left Arrow` : Previous Image
- `X` or `Delete` : Reject/Delete Image
- `C` : Open interactive Crop Tool
- `M` : Scroll to "Move to Another Class" panel
