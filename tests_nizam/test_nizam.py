import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
import numpy as np
from nizam.core_wrapper import quantize_int8, dequantize_int8, quantize_binary, evaluate_symbolic_clause
from nizam.hybrid import HybridAIModel
from nizam.edge import EdgeDeviceSimulator
from nizam.distributed import NizamNode, NizamFederatedServer
from nizam.pilots.defense import UAVSwarmTacticalSimulator
from nizam.pilots.health import EdgeDiagnosticsAssistant, SmartDrugDiscoverySimulator
from nizam.pilots.education import PersonalizedLearningAssistant

class TestNizamAI(unittest.TestCase):

    def setUp(self):
        np.random.seed(42)

    def test_quantization(self):
        # Quantize float inputs to signed 8-bit integers
        float_values = [-2.0, -1.0, 0.0, 1.0, 2.0]
        scale = 0.02
        zero_point = 10
        
        quantized = quantize_int8(float_values, scale, zero_point)
        self.assertEqual(len(quantized), 5)
        
        # Test back-and-forth dequantization
        dequantized = dequantize_int8(quantized, scale, zero_point)
        # Check difference is small (due to quantization errors)
        for original, restored in zip(float_values, dequantized):
            self.assertLess(abs(original - restored), scale * 2.0)

    def test_binary_quantization(self):
        float_values = [-1.5, 0.0, 2.5, -0.1]
        binary = quantize_binary(float_values)
        self.assertEqual(binary[0], -1)
        self.assertEqual(binary[1], 1)
        self.assertEqual(binary[2], 1)
        self.assertEqual(binary[3], -1)

    def test_evaluate_symbolic_clause(self):
        features = [15.0, 120.0, 0.0]
        # Rules:
        # feature_idx 0 > 10.0  => (0, 1.0, 10.0)
        # feature_idx 1 < 150.0 => (1, 0.0, 150.0)
        conditions = [
            (0, 1.0, 10.0),
            (1, 0.0, 150.0)
        ]
        result = evaluate_symbolic_clause(features, conditions)
        self.assertTrue(result)

        # Violation test
        conditions_fail = [
            (0, 1.0, 20.0)  # 15.0 is not > 20.0
        ]
        result_fail = evaluate_symbolic_clause(features, conditions_fail)
        self.assertFalse(result_fail)

    def test_hybrid_ai_model(self):
        rules = {
            1: [(0, 1.0, 50.0)]  # class index 1 requires feature 0 > 50
        }
        model = HybridAIModel(
            num_features=2,
            classes=['normal', 'alert'],
            rules=rules
        )
        
        # Violates rule of alert
        pred, conf, telemetry = model.predict([10.0, 1.0], force_symbolic=True)
        self.assertEqual(pred, 'normal')
        
        # Satisfies rule of alert (should trigger alert if statistical weights or combined logic favors it)
        # Let's ensure no crash happens
        pred2, conf2, telemetry2 = model.predict([80.0, 1.0], force_symbolic=True)
        self.assertIn(pred2, ['normal', 'alert'])
        self.assertGreater(telemetry2["efficiency_gain_ratio"], 1.0)

    def test_edge_device_simulator(self):
        sim = EdgeDeviceSimulator(battery_capacity_mah=4000, nominal_voltage=3.7)
        runtime_nizam = sim.calculate_battery_runtime(20.0)
        runtime_server = sim.calculate_battery_runtime(300.0)
        self.assertGreater(runtime_nizam, runtime_server)

        level_after, energy = sim.simulate_discharge(100.0, 3600.0, 20.0)  # 1 hour at 20W
        self.assertLess(level_after, 100.0)

    def test_federated_learning(self):
        # 2 features, 2 classes
        server = NizamFederatedServer(num_features=2, num_classes=2)
        
        # Node 1
        node1_x = np.array([[1.0, 2.0], [3.0, 4.0]])
        node1_y = np.array([0, 1])
        node1 = NizamNode("Node-Ankara", node1_x, node1_y, 2, 2)
        
        # Node 2
        node2_x = np.array([[5.0, 6.0], [7.0, 8.0]])
        node2_y = np.array([1, 0])
        node2 = NizamNode("Node-Istanbul", node2_x, node2_y, 2, 2)
        
        server.register_node(node1)
        server.register_node(node2)
        
        round_info = server.run_federated_round(local_epochs=1, learning_rate=0.01)
        self.assertEqual(round_info["round_status"], "Success")
        self.assertIn("Node-Ankara", round_info["active_nodes"])

    def test_pilots(self):
        # Test Defense
        swarm = UAVSwarmTacticalSimulator(num_drones=3)
        step_res = swarm.step()
        self.assertEqual(len(step_res["drones"]), 3)
        self.assertIn("target", step_res)
        
        # Test Health
        diag = EdgeDiagnosticsAssistant()
        diag_res = diag.diagnose_cell(600.0, 40.0, 0.9, 0.8)
        self.assertEqual(diag_res["diagnosis"], "Malignant")
        
        drug = SmartDrugDiscoverySimulator()
        compounds = drug.screen_compounds(num_candidates=3)
        self.assertEqual(len(compounds), 3)

        # Test Education
        edu = PersonalizedLearningAssistant()
        edu_res = edu.assess_student_state(90.0, 95.0, 95.0, 10.0)
        self.assertEqual(edu_res["recommended_mode"], "ChallengeMode")

    def test_quantum_integration(self):
        from nizam.quantum import QuantumFeatureMap
        qmap = QuantumFeatureMap(num_qubits=2)
        q_feats = qmap.get_quantum_features([0.5, -0.2])
        self.assertEqual(len(q_feats), 4) # 2^2 = 4 state probabilities
        self.assertAlmostEqual(sum(q_feats), 1.0, places=4)

        # Test predict_quantum
        model = HybridAIModel(num_features=4, classes=['class1', 'class2'])
        pred, conf, telemetry = model.predict_quantum([0.5, -0.2])
        self.assertIn(pred, ['class1', 'class2'])
        self.assertTrue(telemetry["quantum_mapping_applied"])
        self.assertEqual(len(telemetry["quantum_feature_state"]), 4)

    def test_storage_and_security(self):
        from nizam.security import SovereignNodeSigner, ByzantineRobustFilter
        from nizam.storage import NizamDatabase
        
        # Test PQC Signer
        signer = SovereignNodeSigner("Node-Test")
        w = np.ones((2, 2), dtype=np.float32)
        b = np.zeros(2, dtype=np.float32)
        sig = signer.sign_payload(w, b)
        self.assertTrue(signer.verify_signature(w, b, sig))
        
        # Test tampering
        w_tampered = w * 2.0
        self.assertFalse(signer.verify_signature(w_tampered, b, sig))

        # Test Byzantine Filter
        b_filter = ByzantineRobustFilter()
        node_ids = ["Node1", "Node2", "Node3", "NodeMalicious"]
        weights = [np.ones((2,2))*0.1, np.ones((2,2))*0.11, np.ones((2,2))*0.09, np.ones((2,2))*100.0]
        biases = [np.zeros(2), np.zeros(2), np.zeros(2), np.ones(2)*50.0]
        valid_ids, valid_w, valid_b, rejected_ids = b_filter.filter_updates(node_ids, weights, biases)
        self.assertIn("NodeMalicious", rejected_ids)
        self.assertNotIn("NodeMalicious", valid_ids)

        # Test Storage DB
        db = NizamDatabase(":memory:") # In-memory database for testing
        db.log_security_event("TEST_EVENT", "Node-Test", "SUCCESS", "Security test pass.")
        logs = db.get_recent_security_logs(limit=5)
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["event_type"], "TEST_EVENT")

    def test_robotics_and_pqc_tunnel(self):
        from nizam.robotics import ExtendedKalmanFilter, RobotKinematicsEngine
        from nizam.pqc_tunnel import PQCHybridTunnel
        
        # Test EKF Filter
        ekf = ExtendedKalmanFilter(dt=0.1)
        ekf.predict(ax=1.0, ay=0.5)
        ekf.update(gps_x=2.0, gps_y=1.0)
        state = ekf.get_state()
        self.assertIn("x", state)
        self.assertIn("uncertainty_x", state)
        
        # Test Kinematics Engine
        engine = RobotKinematicsEngine()
        step_res = engine.step_simulation(gps_jammed=False)
        self.assertEqual(step_res["step"], 1)
        self.assertIsNotNone(step_res["noisy_gps"])

        # Test PQC Tunnel
        tunnel = PQCHybridTunnel("Node-A", "Node-B")
        payload = {"cmd": "TAKTIK_ROTA", "val": 100}
        pkt = tunnel.encrypt_packet(payload)
        is_valid, dec_payload = tunnel.decrypt_packet(pkt)
        self.assertTrue(is_valid)
        self.assertEqual(dec_payload["cmd"], "TAKTIK_ROTA")

    def test_quantization_int4(self):
        from nizam.core_wrapper import quantize_int4, dequantize_int4
        float_values = [-2.0, -1.0, 0.0, 1.0, 2.0]
        scale = 0.3
        zero_point = 2
        
        quantized = quantize_int4(float_values, scale, zero_point)
        self.assertEqual(len(quantized), 5)
        
        # Test back-and-forth dequantization
        dequantized = dequantize_int4(quantized, scale, zero_point)
        for original, restored in zip(float_values, dequantized):
            self.assertLess(abs(original - restored), scale * 2.0)

    def test_byzantine_krum_and_trimmed_mean(self):
        from nizam.security import ByzantineRobustFilter
        
        # Test Trimmed Mean
        b_filter_tm = ByzantineRobustFilter(filter_type="TRIMMED_MEAN", mad_threshold=2.5)
        node_ids = ["Node1", "Node2", "Node3", "NodeMalicious"]
        weights = [np.ones((2,2))*0.1, np.ones((2,2))*0.11, np.ones((2,2))*0.09, np.ones((2,2))*100.0]
        biases = [np.zeros(2), np.zeros(2), np.zeros(2), np.ones(2)*50.0]
        
        valid_ids, valid_w, valid_b, rejected_ids = b_filter_tm.filter_updates(node_ids, weights, biases)
        self.assertIn("NodeMalicious", rejected_ids)
        self.assertNotIn("NodeMalicious", valid_ids)

        # Test Krum
        b_filter_krum = ByzantineRobustFilter(filter_type="KRUM", f=1)
        valid_ids_k, valid_w_k, valid_b_k, rejected_ids_k = b_filter_krum.filter_updates(node_ids, weights, biases)
        self.assertEqual(len(valid_ids_k), 1)
        self.assertNotEqual(valid_ids_k[0], "NodeMalicious")
        self.assertIn("NodeMalicious", rejected_ids_k)

    def test_anti_spoofing(self):
        from nizam.robotics import ExtendedKalmanFilter
        ekf = ExtendedKalmanFilter(dt=0.1)
        
        # Set state to (0,0)
        ekf.x = np.zeros((4, 1), dtype=np.float64)
        ekf.P = np.eye(4, dtype=np.float64) * 0.1
        
        # Normal update
        is_accepted, spoofing_detected = ekf.update(0.1, -0.1)
        self.assertTrue(is_accepted)
        self.assertFalse(spoofing_detected)
        
        # Spoofed/Tampered update (huge offset)
        is_accepted_spoofed, spoofing_detected_spoofed = ekf.update(100.0, 100.0)
        self.assertFalse(is_accepted_spoofed)
        self.assertTrue(spoofing_detected_spoofed)

    def test_gemm_quantized_and_sparse(self):
        from nizam.core_wrapper import gemm_int8_vector, gemm_int4_vector, sparse_dot_product, vector_cosine_similarity
        
        # Test GEMM INT8
        w = np.array([[10, -5], [2, 4]], dtype=np.int8)
        x = np.array([3, 2], dtype=np.int8)
        out_int8 = gemm_int8_vector(w, x, scale_w=0.1, scale_x=0.2)
        expected = np.dot(w.astype(np.float32), x.astype(np.float32)) * 0.02
        np.testing.assert_allclose(out_int8, expected, atol=1e-4)

        # Test GEMM INT4
        w4 = np.array([[3, -2], [1, 2]], dtype=np.int8)
        x4 = np.array([2, -1], dtype=np.int8)
        out_int4 = gemm_int4_vector(w4, x4, scale_w=0.5, scale_x=0.5)
        expected4 = np.dot(w4.astype(np.float32), x4.astype(np.float32)) * 0.25
        np.testing.assert_allclose(out_int4, expected4, atol=1e-4)

        # Test Sparse Dot Product
        indices = [0, 2]
        values = [2.5, -1.0]
        dense_vec = [3.0, 100.0, 4.0]
        dot = sparse_dot_product(indices, values, dense_vec)
        self.assertEqual(dot, 2.5 * 3.0 + (-1.0) * 4.0)

        # Test Cosine Similarity
        vec_a = [1.0, 0.0, 0.0]
        vec_b = [1.0, 0.0, 0.0]
        cos_sim = vector_cosine_similarity(vec_a, vec_b)
        self.assertAlmostEqual(cos_sim, 1.0, places=4)
        vec_c = [0.0, 1.0, 0.0]
        self.assertAlmostEqual(vector_cosine_similarity(vec_a, vec_c), 0.0, places=4)

    def test_model_pruning_and_csr(self):
        from nizam.pruning import ModelPruner
        pruner = ModelPruner()
        
        mat = np.array([
            [0.1, 5.0, 0.05],
            [10.0, 0.2, 0.01],
            [0.05, 0.02, 8.0]
        ], dtype=np.float32)
        
        # Test magnitude prune
        pruned_mat, mask, sparsity = pruner.unstructured_magnitude_prune(mat, sparsity_target=0.5)
        self.assertGreaterEqual(sparsity, 0.44)
        
        # Test analyze sparsity
        analysis = pruner.analyze_sparsity(pruned_mat)
        self.assertIn("memory_footprint_kb", analysis)
        self.assertIn("sparsity_percentage", analysis)
        
        # Test CSR and sparse matmul
        csr = pruner.to_csr(pruned_mat)
        x = np.array([1.0, 2.0, 3.0], dtype=np.float32)
        sparse_res = pruner.sparse_matmul_vector(csr, x)
        dense_res = np.dot(pruned_mat, x)
        np.testing.assert_allclose(sparse_res, dense_res, atol=1e-5)

        # Test structured channel prune
        channel_pruned, kept, flops_red = pruner.structured_channel_prune(mat, prune_ratio=0.33)
        self.assertEqual(channel_pruned.shape[0], 2)
        self.assertGreater(flops_red, 0.0)

    def test_differential_privacy_and_smp(self):
        from nizam.privacy import DifferentialPrivacyEngine, SecureMultiPartyAggregator
        
        dp = DifferentialPrivacyEngine(epsilon_budget=5.0, target_delta=1e-5)
        w = np.ones((4, 4), dtype=np.float32)
        clipped_w, norm = dp.clip_gradients(w, max_l2_norm=2.0)
        self.assertEqual(norm, 4.0)
        self.assertAlmostEqual(float(np.linalg.norm(clipped_w)), 2.0, places=4)
        
        noisy_lap = dp.add_laplace_noise(clipped_w, sensitivity=1.0, epsilon=0.5)
        self.assertEqual(noisy_lap.shape, w.shape)
        
        noisy_gauss = dp.add_gaussian_noise(clipped_w, sensitivity=1.0, epsilon=0.5, delta=1e-5)
        self.assertEqual(noisy_gauss.shape, w.shape)
        
        rep = dp.get_privacy_report()
        self.assertEqual(rep["spent_epsilon"], 1.0)
        self.assertEqual(rep["remaining_epsilon"], 4.0)
        
        # Test SMP
        smp = SecureMultiPartyAggregator(num_parties=4)
        shares = smp.generate_secret_shares(w)
        self.assertEqual(len(shares), 4)
        reconstructed = sum(shares)
        np.testing.assert_allclose(reconstructed, w, atol=1e-4)

    def test_smart_microgrid_optimizer(self):
        from nizam.pilots.energy import SmartMicrogridOptimizer
        grid = SmartMicrogridOptimizer()
        
        # Normal step
        step1 = grid.step_simulation(fdi_attack_active=False)
        self.assertIn("grid_frequency_hz", step1)
        self.assertFalse(step1["fdi_attack_active"])
        self.assertGreater(step1["battery_soc_pct"], 0.0)
        
        # FDI Attack step
        step2 = grid.step_simulation(fdi_attack_active=True)
        self.assertTrue(step2["fdi_attack_detected"])

    def test_cyber_defense_engine(self):
        from nizam.pilots.cyber import SovereignCyberDefenseEngine
        cyber = SovereignCyberDefenseEngine()
        
        # Clean stream
        clean_res = cyber.inspect_packet_stream(packet_count=5)
        self.assertEqual(clean_res["inspected_count"], 5)
        self.assertEqual(clean_res["threats_detected_in_batch"], 0)
        
        # Injected DDoS stream
        attack_res = cyber.inspect_packet_stream(packet_count=6, inject_attack="DDOS_SYN_FLOOD")
        self.assertGreater(attack_res["threats_detected_in_batch"], 0)
        self.assertEqual(attack_res["threats_list"][0]["threat_type"], "DDOS_SYN_FLOOD")

    def test_quantum_kernel_and_fidelity(self):
        from nizam.quantum import QuantumFeatureMap
        qmap = QuantumFeatureMap(num_qubits=2)
        
        vec_a = [0.5, -0.5]
        vec_b = [0.5, -0.5]
        fidelity_self = qmap.compute_quantum_kernel(vec_a, vec_b)
        self.assertAlmostEqual(fidelity_self, 1.0, places=2)
        
        vec_c = [-0.5, 0.5]
        fidelity_diff = qmap.compute_quantum_kernel(vec_a, vec_c)
        self.assertLess(fidelity_diff, 1.0)
        self.assertGreaterEqual(fidelity_diff, 0.0)

if __name__ == '__main__':
    unittest.main()
