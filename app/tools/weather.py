"""把情境快照疊到路線所在區域。沒有金鑰就不連氣象署。"""

from copy import deepcopy

from app.data_store import weather_doc

SLICES = ("night", "morning", "afternoon")


def slice_for_clock(clock_min: int) -> str:
    hour = (clock_min // 60) % 24
    if hour < 5:
        return "night"
    if hour < 11:
        return "morning"
    return "afternoon"


def _overlay(base: dict, extra: dict | None) -> dict:
    merged = dict(base)
    if extra:
        merged.update(extra)
    return merged


def resolve_weather(region: str, scenario: str) -> dict:
    doc = weather_doc()
    regions = doc["regions"]
    if region not in regions:
        raise KeyError(region)
    if scenario not in doc["scenarios"]:
        raise KeyError(scenario)
    base = regions[region]
    overlay = doc["scenarios"][scenario] or {}
    slices = {}
    for name in SLICES:
        slices[name] = _overlay(base[name], overlay.get(name))
    return {
        "region": region,
        "label": base["label"],
        "scenario": scenario,
        "typhoon": bool(overlay.get("typhoon", False)),
        "heavy_rain": bool(overlay.get("heavy_rain", False)),
        "issued_at": doc["issued_at"],
        "valid_hours": doc["valid_hours"],
        "source_name": doc["source_name"],
        "source_url": doc["source_url"],
        "version": doc["version"],
        "slices": slices,
        "planning": {
            "precip": max(slices[name]["precip"] for name in SLICES),
            "wind_ms": max(slices[name]["wind_ms"] for name in SLICES),
            "gust_ms": max(slices[name]["gust_ms"] for name in SLICES),
            "thunder": max(slices[name]["thunder"] for name in SLICES),
            "vis_m": min(slices[name]["vis_m"] for name in SLICES),
        },
    }


def window_score(sl: dict) -> float:
    """只用於溝通。紅旗另走規則，不看這個分數。"""
    wind_norm = min(1.0, sl["gust_ms"] / 15.0)
    vis_norm = min(1.0, max(0.0, (2000 - sl["vis_m"]) / 2000.0))
    score = 0.35 * sl["precip"] + 0.25 * sl["thunder"] + 0.20 * wind_norm + 0.20 * vis_norm
    return round(min(1.0, score), 3)


def window_block(sl: dict, exposure: float, navigation: float) -> list[str]:
    reasons = []
    if sl["thunder"] >= 0.40 and exposure >= 0.45:
        reasons.append("雷雨機率 ≥ 40%，且這段是暴露地形")
    if sl["gust_ms"] > 15 and exposure >= 0.40:
        reasons.append(f"陣風 {sl['gust_ms']:.0f} m/s，超過 15 m/s")
    if sl["vis_m"] < 500 and navigation >= 0.25:
        reasons.append(f"能見度 {sl['vis_m']:.0f} m，低於 500 m")
    return reasons


def clone_weather(weather: dict) -> dict:
    return deepcopy(weather)
