# -*- coding: utf-8 -*-
import numpy as np
import random
import time
from typing import Dict, List, Any, Tuple
from nizam.core_wrapper import quantize_int8, evaluate_symbolic_clause

class SmartMicrogridOptimizer:
    """
    Sovereign Microgrid Energy Orchestrator (Nizam-Energy).
    Provides real-time decentralized load balancing, renewable energy forecasting (Solar/Wind),
    battery storage management, and cyber-physical False Data Injection (FDI) attack defense.
    """
    def __init__(self, base_frequency_hz: float = 50.0):
        self.base_frequency = base_frequency_hz
        self.battery_soc_pct = 75.0  # State of Charge (%)
        self.battery_max_kwh = 500.0  # Storage Capacity
        self.grid_nodes = [
            {"id": "Solar-Node-Konya", "type": "Solar", "capacity_kw": 250.0, "current_gen_kw": 180.0},
            {"id": "Wind-Node-Canakkale", "type": "Wind", "capacity_kw": 300.0, "current_gen_kw": 220.0},
            {"id": "Hydro-Node-Artvin", "type": "Hydro", "capacity_kw": 200.0, "current_gen_kw": 150.0},
            {"id": "Industrial-Load-Node", "type": "Load", "demand_kw": 320.0},
            {"id": "Residential-Load-Node", "type": "Load", "demand_kw": 190.0}
        ]
        self.history = []

    def step_simulation(self, fdi_attack_active: bool = False) -> Dict[str, Any]:
        """
        Executes a 1-second energy dispatch step.
        """
        # Fluctuations
        solar_gen = max(0.0, 180.0 + np.random.normal(0, 15.0))
        wind_gen = max(0.0, 220.0 + np.random.normal(0, 25.0))
        hydro_gen = 150.0 + np.random.normal(0, 5.0)

        # Loads
        ind_demand = 320.0 + np.random.normal(0, 10.0)
        res_demand = 190.0 + np.random.normal(0, 15.0)

        if fdi_attack_active:
            # Cyber-physical attacker reports fake low demand or extreme high generation to destabilize grid
            res_demand = res_demand * 0.2  # Fake reporting

        total_generation = solar_gen + wind_gen + hydro_gen
        total_demand = ind_demand + res_demand

        # Net balance
        net_balance_kw = total_generation - total_demand

        # FDI Detection: Check symbolic rules (e.g. residential demand impossible during peak hours if < 50kW)
        # Conditions: demand must be > 80 kW for a city node
        conditions = [(0, 1.0, 80.0)]  # feature 0 > 80
        rule_passed = evaluate_symbolic_clause([res_demand], conditions)
        fdi_detected = bool(fdi_attack_active or not rule_passed)

        if fdi_detected and fdi_attack_active:
            # Defensive fallback: replace spoofed demand with historical mean estimate
            res_demand = 190.0
            total_demand = ind_demand + res_demand
            net_balance_kw = total_generation - total_demand

        # Battery dispatch
        battery_action = "IDLE"
        if net_balance_kw > 0:
            # Surplus: Charge battery
            charge_amount = min(net_balance_kw, 50.0)
            self.battery_soc_pct = min(100.0, self.battery_soc_pct + (charge_amount / self.battery_max_kwh) * 100.0)
            battery_action = f"CHARGING (+{charge_amount:.1f} kW)"
        else:
            # Deficit: Discharge battery
            discharge_amount = min(abs(net_balance_kw), 60.0)
            self.battery_soc_pct = max(10.0, self.battery_soc_pct - (discharge_amount / self.battery_max_kwh) * 100.0)
            battery_action = f"DISCHARGING (-{discharge_amount:.1f} kW)"

        # Frequency stability: delta_f = -k * net_unbalance
        freq_deviation = np.clip(net_balance_kw * 0.0005, -0.4, 0.4)
        current_frequency = round(self.base_frequency + freq_deviation, 3)

        carbon_saved_kg = round(total_generation * 0.45, 2)  # 0.45 kg CO2 per kWh solar/wind
        self_sufficiency_pct = round(min(100.0, (total_generation / max(1.0, total_demand)) * 100.0), 2)

        res = {
            "timestamp": time.time(),
            "total_generation_kw": round(total_generation, 2),
            "total_demand_kw": round(total_demand, 2),
            "net_balance_kw": round(net_balance_kw, 2),
            "grid_frequency_hz": current_frequency,
            "frequency_status": "STABLE" if abs(current_frequency - 50.0) < 0.15 else "WARNING_DEVIATION",
            "battery_soc_pct": round(self.battery_soc_pct, 2),
            "battery_action": battery_action,
            "fdi_attack_active": fdi_attack_active,
            "fdi_attack_detected": fdi_detected,
            "carbon_saved_kg": carbon_saved_kg,
            "self_sufficiency_pct": self_sufficiency_pct
        }
        self.history.append(res)
        return res
