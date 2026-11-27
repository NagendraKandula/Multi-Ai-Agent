from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import service
from .schemas import ExecuteRequest, MessageRequest, StartRequest, SummaryRequest

app = FastAPI(title="Boardroom Simulation API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.post("/simulation/start")
async def start(body: StartRequest):
    return await service.run_startup_simulation(body.model_dump())


@app.post("/simulation/message")
async def message(body: MessageRequest):
    return await service.handle_live_debate(body.message, body.onboardingData)


@app.post("/simulation/summary")
async def summary(body: SummaryRequest):
    return await service.generate_decision_summary(body.transcript, body.onboardingData, body.agenda)


@app.post("/simulation/execute")
async def execute(body: ExecuteRequest):
    return await service.execute_task(body.task, body.startupContext)
