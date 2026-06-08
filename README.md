# Multi-Model Deepfake Detection System

## Overview

This repository contains the Multi-Model Deepfake Detection System — a research and engineering project that combines audio, image, face, document, and video analysis models to detect deepfakes. The project includes a Python backend with model training and inference utilities, and a React frontend for uploading files and viewing analysis results.

## Purpose & Motivation

This project was created as the final year B.Tech project to explore practical multi-modal deepfake detection techniques and provide a reusable toolkit for research and demonstration. The system aims to: detect manipulated media across multiple modalities, provide explainable analysis components, and offer an end-to-end demo (frontend + backend) for evaluation.

## Project Report

I supplied a detailed project report at this local path (please make it available in the repository if you want me to read and incorporate it automatically):

C:\Users\dell\OneDrive\Desktop\cllg project\Project Report.pdf

If you'd like me to extract details from the report and enhance this README, please either place the PDF inside the repository root or tell me to read it from the path above (I may need access permissions).

## Repository Layout

- `backend2/` — Python backend and core model code
  - `custom_audio_model.py`, `custom_image_model.py`, `custom_face_model.py`, `custom_video_model.py`, `custom_document_model.py` — modality-specific model code
  - `training.py`, `train_all_models.py` — training scripts
  - `main.py`, `startup.py`, `integration.py`, `openai_integration.py` — app entrypoints and integrations
  - `models/` — (not checked in) placeholder for trained model artifacts
  - `requirements.txt` — backend Python dependencies
- `frontend/` — React (Vite) frontend for demo and user interface
- `datasets/` — example dataset layout (fake/real folders per modality)
- `uploads/` — sample uploaded files used for testing and demo
- `scripts/` — helper scripts such as `test_stats.py`

## Quickstart — Backend

1. Create and activate a Python virtual environment (Windows PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r backend2/requirements.txt
```

3. Run the backend server (example):

```powershell
python backend2/main.py
```

Notes:
- Check `backend2/config.py` for configuration such as ports, model paths, and API keys.
- If you need to train models, see `backend2/train_all_models.py` and adjust dataset paths.

## Quickstart — Frontend

1. Change to the frontend folder and install dependencies:

```bash
cd frontend
npm install
```

2. Run the dev server:

```bash
npm run dev
```

3. The frontend runs at the port shown by Vite (default `http://localhost:5173`). The frontend talks to the backend API for uploads and analysis.

## How to Use

- Start the backend and frontend.
- Use the web UI to upload a file (audio, image, video, document) for analysis.
- The backend runs modality-specific detectors and returns a combined result and metadata.

For programmatic use, inspect `backend2/user_routes.py` and `backend2/integration.py` for available endpoints and expected payloads.

## Training Models

- Prepare datasets with the same folder structure as `datasets/` (modality -> `fake` and `real`).
- Update paths in `backend2/config.py`.
- Run `python backend2/train_all_models.py` to train and save model artifacts.

## Files of Interest

- `backend2/models.py` — model loading utilities
- `backend2/dataset_utils.py` — dataset helpers
- `backend2/integration.py` — how the different modality detectors are orchestrated

## Notes on Large Files

Model weights and large datasets are not included in this repository. Add trained model files to the `models/` directory (or a cloud storage endpoint) and update `config.py` paths. The `.gitignore` excludes `models/`, `datasets/`, `venv/`, and other large or sensitive files.

## License & Attribution

Add a `LICENSE` file to specify terms. If this is academic work, consider adding an appropriate license (e.g., MIT) and including citations to papers or libraries used.

## Contact

Project author: Ajay (final-year B.Tech)

If you'd like me to expand sections (detailed API spec, example requests/responses, or include content from the project report), say so and I will update the README accordingly.
