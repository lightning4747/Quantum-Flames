# Quantum FLAMES — Developer Setup Guide

This guide walks you through setting up both the FastAPI backend and React frontend for local development.

---

## Prerequisites
- **Python 3.10+** (Python 3.11+ recommended)
- **Node.js** (v18+ recommended)
- **npm** (or your preferred package manager)
- **IBM Quantum Account API Token** (Optional, only needed if running on real QPU)

---

## 1. Backend Setup

1. **Navigate to the root directory**:
   ```bash
   cd /path/to/sha
   ```

2. **Create a virtual environment and activate it**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Configure your environment**:
   Copy the environment example file to `.env`:
   ```bash
   cp backend/.env.example backend/.env
   ```
   Edit `backend/.env` to configure your settings:
   - To develop offline or without waiting for QPU queues, set `USE_SIMULATOR=true`.
   - To use a real IBM QPU, set `USE_SIMULATOR=false` and paste your `IBM_QUANTUM_TOKEN`. You can also configure the target system via `IBM_QUANTUM_BACKEND`.

5. **Run the FastAPI server**:
   ```bash
   PYTHONPATH=. uvicorn backend.main:app --reload --port 8000
   ```
   The API should now be running at `http://localhost:8000`. You can visit `http://localhost:8000/docs` to view the interactive API documentation.

---

## 2. Frontend Setup

1. **Navigate to the frontend folder**:
   ```bash
   cd frontend
   ```

2. **Install Node dependencies**:
   ```bash
   npm install
   ```

3. **Configure your environment**:
   Copy the frontend environment example file to `.env`:
   ```bash
   cp .env.example .env
   ```
   The default `VITE_API_BASE_URL` is set to `http://localhost:8000` which points to your local FastAPI instance.

4. **Run the Vite development server**:
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173` in your browser to view the application.

---

## Troubleshooting

- **Import Errors**:
  Always run Python commands from the root directory with `PYTHONPATH=.` or ensure your virtual environment is active.
- **Aer Simulator Fails to Import**:
  Ensure you are using a compatible platform. On some newer ARM64 chips (e.g. Apple Silicon), ensure you have installed the correct wheels.
- **CORS Issues**:
  If the frontend cannot contact the backend, verify that `FRONTEND_ORIGIN` in your backend `.env` matches the URL you see in your terminal for Vite (default: `http://localhost:5173`).
