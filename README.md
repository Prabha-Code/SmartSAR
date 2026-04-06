# SwarmSAR (Swarm Search and Rescue)

SwarmSAR simulates autonomous multi-agent search and rescue teams across multiple disaster zones. The system streams real-time swarm updates over WebSockets and visualizes agent decisions, exploration coverage, and rescue metrics.

## Features

- Multi-zone 2D disaster simulation (obstacles, risk, survivors)
- Autonomous agents with energy, vision, and explainable decisions
- Swarm intelligence (shared memory, task routing, load balancing)
- Failure simulation and adaptive strategy weights
- Commander agent interface for high-level commands
- Live dashboard with heatmaps, trails, and reasoning logs

## Project Structure

- `backend/` FastAPI simulation server (WebSocket updates)
- `frontend/` React + Vite + Tailwind visualization UI

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the frontend at `http://localhost:5173`.

## Commander Agent

Use the Commander input to send high-level instructions:

- `Deploy 3 scouts to zone 1`
- `Increase risk tolerance`

## Notes

- Adjust zone count, grid size, agent count, and survivor density from the control panel.
- The simulation runs continuously while started and streams updates every tick.
