#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Nizam-AI Command Line Interface (CLI)
Provides utilities to launch the Flask Dashboard, run test suites,
and execute edge-computing benchmarks.
"""

import argparse
import sys
import os
import subprocess
import time
import numpy as np

# Ensure workspace root is in path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from nizam.core_wrapper import quantize_int8, dequantize_int8, py_quantize_int8, py_dequantize_int8, quantize_int4, py_quantize_int4
from nizam.hybrid import HybridAIModel

def run_tests():
    """Runs the unit tests."""
    print("[Nizam-AI] Birim testleri başlatılıyor...")
    import unittest
    # Import the tests explicitly
    from tests_nizam.test_nizam import TestNizamAI
    suite = unittest.TestLoader().loadTestsFromTestCase(TestNizamAI)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if not result.wasSuccessful():
        sys.exit(1)

def run_dashboard():
    """Runs the Flask web dashboard."""
    print("[Nizam-AI] Flask Web Arayüzü Başlatılıyor...")
    print("[Nizam-AI] Lütfen tarayıcınızda şu adresi açın: http://127.0.0.1:5000")
    from app.server import app
    app.run(debug=True, host="127.0.0.1", port=5000)

def run_benchmarks():
    """Runs Edge AI performance benchmarks."""
    from nizam.edge import EdgeDeviceSimulator
    edge_sim = EdgeDeviceSimulator()

    print("=" * 70)
    print("                 NİZAM-AI EDGE BENCHMARK ANALİZİ")
    print("=" * 70)
    print("[1] Quantization vs Floating-Point Bellek Tasarrufu")
    
    # Create random weights
    num_params = 1000000 # 1 Million weights
    print(f" - Simüle edilen ağırlık parametresi: {num_params:,} (Float32)")
    
    float32_size = num_params * 4 / (1024 * 1024) # 4 bytes each, in MB
    int8_size = num_params * 1 / (1024 * 1024) # 1 byte each, in MB
    int4_size = num_params * 0.5 / (1024 * 1024) # 0.5 bytes each, in MB
    
    print(f" - Float32 Bellek Boyutu: {float32_size:.2f} MB")
    print(f" - Int8 Nicemlenmiş Boyut: {int8_size:.2f} MB  (Tasarruf: %75.0)")
    print(f" - Int4 Nicemlenmiş Boyut: {int4_size:.2f} MB  (Tasarruf: %87.5)")
    
    print("\n[2] Hız Performansı Karşılaştırması (10,000 eleman, 1,000 tekrar)")
    data = np.random.randn(10000).astype(np.float32)
    
    # Measure Python quantization function (INT8)
    start_py8 = time.perf_counter()
    for _ in range(1000):
        _ = py_quantize_int8(data, 0.02, 10)
    end_py8 = time.perf_counter()
    py8_dur = (end_py8 - start_py8) * 1000 # in ms
    print(f" - Saf Python INT8 Nicemleme Süresi: {py8_dur:.2f} ms")

    # Measure Python quantization function (INT4)
    start_py4 = time.perf_counter()
    for _ in range(1000):
        _ = py_quantize_int4(data, 0.02, 10)
    end_py4 = time.perf_counter()
    py4_dur = (end_py4 - start_py4) * 1000 # in ms
    print(f" - Saf Python INT4 Nicemleme Süresi: {py4_dur:.2f} ms")

    # Measure C++ ctypes if loaded, or simulate it
    from nizam.core_wrapper import HAS_CPP_CORE, quantize_int4
    if HAS_CPP_CORE:
        start_cpp = time.perf_counter()
        for _ in range(1000):
            _ = quantize_int8(data.tolist(), 0.02, 10)
        end_cpp = time.perf_counter()
        cpp_dur = (end_cpp - start_cpp) * 1000
        print(f" - C++ Çekirdek INT8 Nicemleme Süresi: {cpp_dur:.2f} ms")
        print(f" - C++ Hızlanma Çarpanı (INT8): {(py8_dur / max(1e-5, cpp_dur)):.2f}x")
    else:
        print(" - C++ Çekirdeği derlenmemiş (Python Fallback devrede).")
        print(" - C++ Derleme adımları için README.md belgesini inceleyin.")
        
    print("\n[3] Donanım Hedef Profili Simülasyonu (1 Milyon Parametre)")
    for hw_name in ["ARM Cortex-M4/M7", "RISC-V Vector", "Raspberry Pi 5", "NVIDIA Jetson Orin Nano", "Default Server"]:
        profile_fp32 = edge_sim.profile_inference(num_params, target_hardware=hw_name, quantization_mode="FP32")
        profile_int8 = edge_sim.profile_inference(num_params, target_hardware=hw_name, quantization_mode="INT8")
        profile_int4 = edge_sim.profile_inference(num_params, target_hardware=hw_name, quantization_mode="INT4")
        
        print(f" - {hw_name:30s} | Güç: {profile_fp32['power_w']:6.2f}W")
        print(f"    * FP32 -> Gecikme: {profile_fp32['latency_ms']:8.2f}ms | Bellek: {profile_fp32['memory_mb']:8.2f}MB | Enerji: {profile_fp32['energy_joules']:.6f}J")
        print(f"    * INT8 -> Gecikme: {profile_int8['latency_ms']:8.2f}ms | Bellek: {profile_int8['memory_mb']:8.2f}MB | Enerji: {profile_int8['energy_joules']:.6f}J")
        print(f"    * INT4 -> Gecikme: {profile_int4['latency_ms']:8.2f}ms | Bellek: {profile_int4['memory_mb']:8.2f}MB | Enerji: {profile_int4['energy_joules']:.6f}J")
    print("=" * 70)


def run_security_audit():
    """Prints local security audit logs and database metrics."""
    from nizam.storage import NizamDatabase
    db = NizamDatabase()
    summary = db.get_audit_summary()
    logs = db.get_recent_security_logs(limit=10)
    
    print("=" * 70)
    print("                 NİZAM-AI SİBER GÜVENLİK VE DB DENETİMİ")
    print("=" * 70)
    print(f" - Veri Tabanı Konumu: {summary['db_path']}")
    print(f" - Toplam Telemetri Kaydı: {summary['telemetry_records']}")
    print(f" - Toplam FL Yuvarlak Kaydı: {summary['federated_rounds']}")
    print(f" - Toplam Sağlık Tanı Kaydı: {summary['health_diagnoses']}")
    print(f" - Toplam Siber Güvenlik Olayı: {summary['security_events']}")
    print("\n[Son Siber Güvenlik Denetim Logları]")
    if not logs:
        print(" - Henüz kayıtlı güvenlik olayı bulunmamaktadır.")
    else:
        for log in logs:
            print(f" [{log['timestamp']}] [{log['event_type']}] Node: {log['node_id']} | Status: {log['status']} | {log['details']}")
    print("=" * 70)


def run_robotics_sim():
    """Executes EKF navigation simulation steps and PQC Tunnel verification."""
    from nizam.robotics import RobotKinematicsEngine
    from nizam.pqc_tunnel import PQCHybridTunnel
    
    print("=" * 70)
    print("        NİZAM-AI OTONOM ROBOTİK EKF SEYRÜSEFER VE PQC TÜNELİ")
    print("=" * 70)
    
    engine = RobotKinematicsEngine()
    print("[1] Extended Kalman Filter (EKF) Seyir Simülasyonu (5 Adım Normal, 5 Adım EW Jamming)")
    
    for i in range(1, 11):
        is_jammed = (i > 5)
        res = engine.step_simulation(gps_jammed=is_jammed)
        status = "EW JAMMED (INS Only)" if is_jammed else "GPS Normal"
        print(f" Adım {i:02d} [{status}] | Gerçek: ({res['true_position']['x']}, {res['true_position']['y']}) | EKF: ({res['ekf_estimated']['x']}, {res['ekf_estimated']['y']}) | EKF Hata: {res['ekf_error_m']}m")
        
    print("\n[2] PQC Kyber-1024 / Dilithium-5 Hibrit Tünel Testi")
    tunnel = PQCHybridTunnel("Aselsan-UAV-1", "Roketsan-Base")
    payload = {"telemetry": "TACTICAL_DRONE_POS", "coordinates": [40.1, 32.8]}
    pkt = tunnel.encrypt_packet(payload)
    is_valid, dec = tunnel.decrypt_packet(pkt)
    print(f" - Şifreli Paket Boyutu: {len(pkt['ciphertext'])} chars")
    print(f" - PQC KEM: {pkt['kem']} | PQC İmza: {pkt['sig']}")
    print(f" - Doğrulama Durumu: {'BAŞARILI' if is_valid else 'BAŞARISIZ'}")
    print("=" * 70)


def run_quantum_sim():
    """Executes Quantum Smart Drug Discovery and Quantum AI mappings."""
    from nizam.pilots.health import SmartDrugDiscoverySimulator
    
    print("=" * 70)
    print("        NİZAM-AI KUANTUM BİLGİ İŞLEM SİMÜLASYONU (AŞAMA 3)")
    print("=" * 70)
    
    print("[1] Kuantum Benzerlik Algoritmalarıyla İlaç Tarama (Smart Drug Discovery)")
    drug_sim = SmartDrugDiscoverySimulator()
    print(" - Hedef protein quantum superposition durumuna haritalanıyor...")
    results = drug_sim.quantum_screen_compounds(num_candidates=3)
    
    for idx, res in enumerate(results):
        print(f"   {idx+1}. Aday: {res['compound_id']} | Kuantum Fidelity: {res['quantum_fidelity']:.4f} | Eşleşme: {res['potency_match']} | Motor: {res['hardware']}")

    print("=" * 70)

def run_pruning_analysis():
    """Executes model pruning, sparsity analysis, and FLOPs reduction benchmark."""
    from nizam.pruning import ModelPruner
    print("=" * 70)
    print("        NİZAM-AI MODEL BUDAMA & SIKIŞTIRMA ANALİZİ (PRUNING)")
    print("=" * 70)
    
    pruner = ModelPruner()
    matrix_size = 512
    weights = np.random.randn(matrix_size, matrix_size).astype(np.float32)
    print(f" - Orijinal Model Katmanı: {matrix_size}x{matrix_size} ({weights.size:,} Parametre)")
    
    for sparsity in [0.30, 0.50, 0.75, 0.90]:
        pruned_w, mask, actual_sp = pruner.unstructured_magnitude_prune(weights, sparsity)
        analysis = pruner.analyze_sparsity(pruned_w)
        mem = analysis["memory_footprint_kb"]
        print(f"\n[*] Hedef Seyreklik: %{sparsity*100:.0f} | Gerçekleşen Seyreklik: %{analysis['sparsity_percentage']:.2f}")
        print(f"    * Sıfır Olmayan Parametre: {analysis['non_zero_parameters']:,} / {analysis['total_parameters']:,}")
        print(f"    * FP32 Boyut: {mem['fp32']:.2f} KB | Sparse CSR: {mem['sparse_csr']:.2f} KB | INT8: {mem['int8']:.2f} KB | INT4: {mem['int4']:.2f} KB")
        print(f"    * Tahmini FLOPs Tasarrufu: %{analysis['estimated_flops_reduction_pct']:.2f}")
        print(f"    * Mikrodenetleyici (MCU) Uyumluluğu: {'EVET (Düşük Kaynak Hazır)' if analysis['microcontroller_friendly'] else 'HAYIR'}")
    print("=" * 70)


def run_energy_sim():
    """Executes Smart Microgrid simulation with False Data Injection (FDI) defense."""
    from nizam.pilots.energy import SmartMicrogridOptimizer
    print("=" * 70)
    print("        NİZAM-AI AKILLI MİKROŞEBEKE OPTİMİZASYONU (NIZAM-ENERGY)")
    print("=" * 70)
    
    grid = SmartMicrogridOptimizer()
    print("[1] Normal Şebeke Dengeleme (5 Adım)")
    for i in range(1, 6):
        res = grid.step_simulation(fdi_attack_active=False)
        print(f" Adım {i:02d} | Üretim: {res['total_generation_kw']} kW | Tüketim: {res['total_demand_kw']} kW | Frekans: {res['grid_frequency_hz']} Hz [{res['frequency_status']}] | Batarya: %{res['battery_soc_pct']} ({res['battery_action']})")
        
    print("\n[2] Siber-Fiziksel FDI Saldırı Simülasyonu (3 Adım Saldırı Altında)")
    for i in range(1, 4):
        res = grid.step_simulation(fdi_attack_active=True)
        print(f" Saldırı Adımı {i:02d} | FDI Algılandı: {'EVET (Sembolik Kural Kalkanı)' if res['fdi_attack_detected'] else 'HAYIR'} | Savunma Frekansı: {res['grid_frequency_hz']} Hz | Karbon Tasarrufu: {res['carbon_saved_kg']} kg")
    print("=" * 70)


def run_cyber_sim():
    """Executes wire-speed cyber threat inspection and zero-day anomaly detection."""
    from nizam.pilots.cyber import SovereignCyberDefenseEngine
    print("=" * 70)
    print("        NİZAM-AI TEL HIZINDA SİBER TEHDİT İSTİHBARATI (NIZAM-CYBER)")
    print("=" * 70)
    
    cyber = SovereignCyberDefenseEngine()
    print("[1] Normal Ağ Trafiği Denetimi (10 Paket)")
    clean_res = cyber.inspect_packet_stream(packet_count=10)
    print(f" - İncelenen Paket: {clean_res['inspected_count']} | Tespit Edilen Tehdit: {clean_res['threats_detected_in_batch']} | Gecikme: {clean_res['wire_speed_latency_us']} us")
    
    print("\n[2] Sıfır-Gün ve DDoS Saldırı Enjeksiyonu (10 Paket)")
    attack_res = cyber.inspect_packet_stream(packet_count=10, inject_attack="DDOS_SYN_FLOOD")
    print(f" - İncelenen Paket: {attack_res['inspected_count']} | Tespit Edilen ve Engellenen: {attack_res['threats_detected_in_batch']}")
    for threat in attack_res["threats_list"]:
        print(f"   * [ENGEL] {threat['packet_id']} -> Tehdit: {threat['threat_type']} | Güven: %{threat['confidence']*100:.1f} | Karşı Tedbir: {threat['countermeasure']}")
    print("=" * 70)


def run_privacy_benchmark():
    """Executes Differential Privacy noise injection & Secure Multi-Party Aggregation."""
    from nizam.privacy import DifferentialPrivacyEngine, SecureMultiPartyAggregator
    print("=" * 70)
    print("        NİZAM-AI DİFERANSİYEL MAHREMİYET & GÜVENLİ HESAPLAMA")
    print("=" * 70)
    
    dp = DifferentialPrivacyEngine(epsilon_budget=5.0, target_delta=1e-5)
    sample_w = np.random.randn(5, 5).astype(np.float32)
    
    print("[1] Diferansiyel Mahremiyet (DP-SGD) Gürültü Eklenmesi")
    clipped_w, norm = dp.clip_gradients(sample_w, max_l2_norm=1.0)
    noisy_laplace = dp.add_laplace_noise(clipped_w, sensitivity=1.0, epsilon=0.5)
    noisy_gauss = dp.add_gaussian_noise(clipped_w, sensitivity=1.0, epsilon=0.5, delta=1e-5)
    report = dp.get_privacy_report()
    
    print(f" - Başlangıç Ağırlık Normu: {norm:.4f} -> Kırpılmış Norm: {np.linalg.norm(clipped_w):.4f}")
    print(f" - Laplace Gürültülü Varyans: {np.var(noisy_laplace - clipped_w):.6f}")
    print(f" - Gaussian Gürültülü Varyans: {np.var(noisy_gauss - clipped_w):.6f}")
    print(f" - Kalan Epsilon Bütçesi: {report['remaining_epsilon']} / {report['max_epsilon']} (%{report['budget_consumed_pct']} tüketildi)")
    print(f" - Mahremiyet Derecesi: {report['privacy_guarantee_rating']}")
    
    print("\n[2] Güvenli Çok Taraflı Toplama (Secure Multi-Party Aggregation)")
    smp = SecureMultiPartyAggregator(num_parties=3)
    shares = smp.generate_secret_shares(sample_w)
    print(f" - 3 Ayrı Bağımsız Düğüm Parçası (Secret Shares) Üretildi.")
    for idx, sh in enumerate(shares):
        print(f"   * Parça #{idx+1} Norm: {np.linalg.norm(sh):.4f}")
    
    reconstructed = sum(shares)
    matches = bool(np.allclose(reconstructed, sample_w, atol=1e-4))
    print(f" - Ham Veri Gözükmeden Düğümlerde Birleştirme Doğruluğu: {'%100 BAŞARILI' if matches else 'BAŞARISIZ'}")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(description="Nizam-AI Yönetim Arayüzü")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true", help="Birim testleri çalıştırır.")
    group.add_argument("--dashboard", action="store_true", help="Flask tabanlı web panelini başlatır.")
    group.add_argument("--benchmark", action="store_true", help="Edge AI optimizasyon testlerini çalıştırır.")
    group.add_argument("--security", action="store_true", help="Siber güvenlik ve yerel SQLite denetim raporunu gösterir.")
    group.add_argument("--robotics", action="store_true", help="Otonom robotik EKF seyrüsefer ve PQC tünel testini çalıştırır.")
    group.add_argument("--quantum", action="store_true", help="Kuantum ilaç tarama ve simülasyon testini çalıştırır.")
    group.add_argument("--prune", action="store_true", help="Model budama (pruning) ve seyreklik analizini çalıştırır.")
    group.add_argument("--energy", action="store_true", help="Akıllı mikroşebeke enerji optimizasyon simülasyonunu çalıştırır.")
    group.add_argument("--cyber", action="store_true", help="Tel hızında siber tehdit istihbaratı ve saldırı engelleme testini çalıştırır.")
    group.add_argument("--privacy", action="store_true", help="Diferansiyel mahremiyet ve güvenli hesaplama testini çalıştırır.")
    
    args = parser.parse_args()
    
    if args.test:
        run_tests()
    elif args.dashboard:
        run_dashboard()
    elif args.benchmark:
        run_benchmarks()
    elif args.security:
        run_security_audit()
    elif args.robotics:
        run_robotics_sim()
    elif args.quantum:
        run_quantum_sim()
    elif args.prune:
        run_pruning_analysis()
    elif args.energy:
        run_energy_sim()
    elif args.cyber:
        run_cyber_sim()
    elif args.privacy:
        run_privacy_benchmark()

if __name__ == "__main__":
    main()
