from __future__ import annotations

import asyncio
import json
from typing import Any, Dict, List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .sim.commander import parse_command
from .sim.engine import SimulationEngine
from .sim.models import AgentRole

app = FastAPI(title="SwarmSAR")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"] ,
    allow_headers=["*"],
)

engine = SimulationEngine()
connections: List[WebSocket] = []


def configure_engine(payload: Dict[str, Any]) -> None:
    zone_count = int(payload.get("zoneCount", 3))
    width = int(payload.get("width", 32))
    height = int(payload.get("height", 20))
    agent_count = int(payload.get("agentCount", 8))
    survivor_density = float(payload.get("survivorDensity", 0.06))
    engine.configure(zone_count, width, height, agent_count, survivor_density)


@app.on_event("startup")
async def startup() -> None:
    configure_engine({})
    asyncio.create_task(engine.run_loop())
    asyncio.create_task(broadcast_loop())


async def broadcast_loop() -> None:
    while True:
        if connections:
            snapshot = json.dumps(engine.snapshot())
            to_remove = []
            for ws in connections:
                try:
                    await ws.send_text(snapshot)
                except RuntimeError:
                    to_remove.append(ws)
            for ws in to_remove:
                if ws in connections:
                    connections.remove(ws)
        await asyncio.sleep(engine.tick_rate)


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/state")
async def state() -> Dict[str, Any]:
    return engine.snapshot()


@app.post("/commander")
async def commander(payload: Dict[str, Any]) -> Dict[str, Any]:
    command = parse_command(payload.get("text", ""))
    apply_commander(command)
    return {"command": command}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    connections.append(websocket)
    await websocket.send_text(json.dumps(engine.snapshot()))
    try:
        while True:
            message = await websocket.receive_text()
            handle_message(message)
    except WebSocketDisconnect:
        if websocket in connections:
            connections.remove(websocket)


def handle_message(message: str) -> None:
    try:
        payload = json.loads(message)
    except json.JSONDecodeError:
        return

    event = payload.get("event")
    if event == "start":
        engine.running = True
    elif event == "stop":
        engine.running = False
    elif event == "reset":
        configure_engine(payload.get("data", {}))
    elif event == "set_params":
        configure_engine(payload.get("data", {}))
    elif event == "commander":
        command = parse_command(payload.get("text", ""))
        apply_commander(command)


def apply_commander(command: Dict[str, Any]) -> None:
    if command.get("action") == "redeploy":
        zone = engine.zones.get(command.get("zoneId"))
        if not zone:
            return
        role = AgentRole.SCOUT if command.get("role") == "scout" else AgentRole.RESCUER
        count = int(command.get("count", 0))
        switched = 0
        for agent in zone.agents:
            if switched >= count:
                break
            if agent.role != role:
                agent.role = role
                agent.last_decision = "Commander reassignment"
                switched += 1
    elif command.get("action") == "caution":
        for zone in engine.zones.values():
            for agent in zone.agents:
                agent.weights["risk"] = min(-0.1, agent.weights["risk"] + 0.1)
                agent.last_decision = "Commander raised risk tolerance"
    elif command.get("action") == "broadcast":
        for zone in engine.zones.values():
            zone.log(f"Commander note: {command.get('reason')}")
