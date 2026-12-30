"""Reproduce selected calculations from Emergency Silent Engines using the CSV files."""

import csv
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def exercise():
    hazards = rows("hazard-catalogue.csv")
    ids = {row["id"] for row in hazards}
    check(len(hazards) == len(ids) == 112 and "" not in ids, "Expected 112 unique hazards")
    events = rows("exercise-trace.csv")
    check(len(events) == 22, "Expected 22 exercise events")
    previous = -1
    for i, event in enumerate(events, 1):
        key = event["event_id"]
        minute = int(event["elapsed_min"])
        check(key == f"E{i:02d}" and minute >= 0 and minute >= previous, f"Event order at {key}")
        check(event["hazard_id"] in ids, f"Unknown hazard at {key}")
        previous = minute
    print("Catalogue and exercise: 112 hazards, 22 linked events")


def costs():
    values = {r["quantity"]: Decimal(r["value"]) for r in rows("S1-cost-assumptions.csv")}

    def compare(key, amount):
        expected = values[key]
        check(amount.quantize(expected, rounding=ROUND_HALF_UP) == expected, f"S1: {key}")

    budget = values["Direct costs before VAT"] * (1 + values["VAT"] / 100)
    compare("Estimated budget", budget * (1 + values["Contingency"] / 100))
    energy = (values["High load including cooling"] * values["High load duration"]
              + values["Standby including cooling"] * values["Standby duration"])
    compare("Annual energy", energy)
    imports = energy * (1 - values["On-site solar contribution"] / 100) / 12
    compare("Average grid purchases with solar", imports)
    price = values["Grid price including VAT"]
    compare("Grid energy charge with solar", imports * price)
    compare("Grid energy charge without solar", energy * price / 12)
    print(f"S1: {energy} kWh/year, monthly grid charges with/without solar "
          f"EUR {imports * price:.0f}/{energy * price / 12:.0f}")


def fuel():
    values = {r["quantity"]: r["value"] for r in rows("S2-relay-design-inputs.csv")
              if r["subsystem"] == "Trailer power"}
    energy = 24 * float(values["Mean load at consumer bus"])
    efficiency = float(values["Downstream delivery efficiency"])
    margin = float(values["Fuel allowance multiplier"])
    tank = float(values["Fuel used for planning scenario"])
    yields = values["Electrical energy from generator per litre"].split(" to ")
    litres = sorted(energy * margin / (float(y) * efficiency) for y in yields)
    days = sorted(tank / rate for rate in litres)
    for key, pair in [("Daily fuel allowance", litres), ("Planning interval between refuels", days)]:
        interval = " to ".join(f"{number:.2f}" for number in pair)
        check(interval == values[key], f"S2: {key}")
        print(f"S2: {key} = {interval}")


def air_conductance(flow, temp):
    """Heat capacity rate in kW/K for air at 1 atm, flow in m³/h, temp in °C."""
    density = 101325 / (287.05 * (temp + 273.15))
    return density * 1.006 * flow / 3600


def thermal():
    # Simplified parked enclosure in metres. Steady state at 25 °C inside.
    width, length, height = 2.0, 3.6, 2.0
    roof, side = width * length, length * height
    area = 2 * (roof + side + width * height)
    u_value = 0.5  # W/(m² K)
    leakage = 0.5 * roof * height  # half an air change per hour
    # 800 W/m² on roof, 35% on side, absorptivity 0.30, outside film 15 W/(m² K).
    solar = u_value * (roof + 0.35 * side) * 0.30 * 800 / 15 / 1000
    flow_limit = air_conductance(1000, 25) * 15  # two roof units combined, 15 K drop
    sweep = rows("thermal-sweep.csv")
    check([int(r["outdoor_degC"]) for r in sweep] == list(range(51)), "Temperature grid")
    for row in sweep:
        outdoor = int(row["outdoor_degC"])
        heat_transfer = u_value * area / 1000 + air_conductance(leakage, outdoor)
        # IT, other equipment, roof fans and recirculation fan, in kW.
        load = 15 + 2 + 0.2 + 0.1 + solar + heat_transfer * (outdoor - 25)
        factor = min(1.15, 1 - 0.015 * (outdoor - 35))
        sensible = 2 * 3 * 0.80 * factor * 0.90  # roof units only
        cooling = min(flow_limit, sensible)
        expected = {
            "heat_load_kW": load,
            "sensible_cooling_kW": cooling,
            "low_cooling_kW": min(flow_limit, sensible * 0.75),
            "high_cooling_kW": min(flow_limit, sensible * 1.25),
            "cooling_minus_load_kW": cooling - load,
        }
        for key, value in expected.items():
            check(math.isclose(float(row[key]), value, rel_tol=0, abs_tol=1e-9),
                  f"Heat balance at {outdoor} °C: {key}")
        if outdoor == 40:
            print(f"At 40 °C: {load:.4f} kW load, {cooling:.4f} kW cooling, "
                  f"{load - cooling:.4f} kW shortfall")
    print("All 51 steady-state heat balances agree.")


if __name__ == "__main__":
    exercise()
    costs()
    fuel()
    thermal()
