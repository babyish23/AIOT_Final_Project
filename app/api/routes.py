"""HTTP 契約。計算在 orchestrator，這裡只做轉接。"""

from fastapi import APIRouter, HTTPException

from app.data_store import public_route, route_by_id, routes
from app.eval.runner import run as run_eval
from app.iot.sensors import read_sensors
from app.knowledge.kg import build_graph, query_facts
from app.knowledge.rag import search
from app.orchestrator.planner import plan
from app.schemas import PlanRequest
from app.data_store import routes_doc

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"ok": True, "service": "trailguard", "routes": len(routes())}


@router.get("/routes")
def list_routes() -> dict:
    return {"routes": [public_route(item) for item in routes()]}


@router.post("/plan")
def create_plan(body: PlanRequest) -> dict:
    if body.route_id and route_by_id(body.route_id) is None:
        raise HTTPException(status_code=400, detail="找不到這條路線")
    return plan(body)


@router.get("/knowledge")
def knowledge(q: str = "", route_id: str | None = None) -> dict:
    return {"hits": search(q or "高山 風險 步程", route_id, limit=6)}


@router.get("/kg/{route_id}")
def knowledge_graph(route_id: str, scenario: str = "normal") -> dict:
    route = route_by_id(route_id)
    if route is None:
        raise HTTPException(status_code=404, detail="找不到這條路線")
    if scenario not in {"normal", "thunderstorm", "typhoon", "closure", "high_wind"}:
        raise HTTPException(status_code=400, detail="沒有這個情境")
    graph = build_graph(route, scenario, routes_doc()["retrieved_at"])
    graph["facts"] = query_facts(graph)
    return graph


@router.get("/sensors")
def sensors(scenario: str = "normal", tick: int = 0) -> dict:
    return read_sensors(scenario, tick)


@router.post("/eval")
def evaluate() -> dict:
    return run_eval()
