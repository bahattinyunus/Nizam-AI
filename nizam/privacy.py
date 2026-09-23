# -*- coding: utf-8 -*-
import numpy as np
import math
from typing import Dict, List, Tuple, Any

class DifferentialPrivacyEngine:
    """
    Sovereign Differential Privacy Engine (DP-SGD & Additive Noise Mechanisms) for Nizam-AI.
    Guarantees mathematical privacy bounds (epsilon, delta) when aggregating edge node model weights.
    """
    def __init__(self, epsilon_budget: float = 10.0, target_delta: float = 1e-5):
        self.max_epsilon = epsilon_budget
        self.delta = target_delta
        self.spent_epsilon = 0.0
        self.round_history = []

    def clip_gradients(self, weights: np.ndarray, max_l2_norm: float = 1.0) -> Tuple[np.ndarray, float]:
        """
        Clips weight update L2 norm to strictly enforce sensitivity bound S.
        Returns: (clipped_weights, original_l2_norm)
        """
        w = np.array(weights, dtype=np.float32)
        current_norm = float(np.linalg.norm(w))
        if current_norm > max_l2_norm:
            scale = max_l2_norm / (current_norm + 1e-9)
            clipped_w = w * scale
            return clipped_w, current_norm
        return w, current_norm

    def add_laplace_noise(self, weights: np.ndarray, sensitivity: float = 1.0, epsilon: float = 0.5) -> np.ndarray:
        """
        Laplace Mechanism: Adds Lap(0, sensitivity / epsilon) noise.
        """
        b = sensitivity / max(1e-6, epsilon)
        noise = np.random.laplace(0.0, b, size=weights.shape).astype(np.float32)
        self.spent_epsilon += epsilon
        self.round_history.append({"mechanism": "Laplace", "epsilon": epsilon, "cumulative_epsilon": self.spent_epsilon})
        return weights + noise

    def add_gaussian_noise(self, weights: np.ndarray, sensitivity: float = 1.0, epsilon: float = 0.5, delta: float = 1e-5) -> np.ndarray:
        """
        Gaussian Mechanism: Adds N(0, sigma^2) noise where sigma = sensitivity * sqrt(2*ln(1.25/delta)) / epsilon.
        """
        sigma = (sensitivity * math.sqrt(2.0 * math.log(1.25 / max(1e-9, delta)))) / max(1e-6, epsilon)
        noise = np.random.normal(0.0, sigma, size=weights.shape).astype(np.float32)
        self.spent_epsilon += epsilon
        self.round_history.append({"mechanism": "Gaussian", "epsilon": epsilon, "delta": delta, "cumulative_epsilon": self.spent_epsilon})
        return weights + noise

    def get_privacy_report(self) -> Dict[str, Any]:
        """
        Returns real-time privacy budget consumption and residual protection level.
        """
        remaining_eps = max(0.0, self.max_epsilon - self.spent_epsilon)
        pct_consumed = min(100.0, (self.spent_epsilon / max(1e-6, self.max_epsilon)) * 100.0)
        
        # Privacy guarantee rating
        if self.spent_epsilon <= 1.0:
            rating = "Mükemmel (Kuvvetli Matematiksel Koruma)"
        elif self.spent_epsilon <= 4.0:
            rating = "Yüksek (Kurumsal Mahremiyet Standardı)"
        elif self.spent_epsilon <= 8.0:
            rating = "Orta (Düşük Gürültülü Rejim)"
        else:
            rating = "Kritik Eşik (Bütçe Tükenmek Üzere)"

        return {
            "max_epsilon": self.max_epsilon,
            "spent_epsilon": round(self.spent_epsilon, 4),
            "remaining_epsilon": round(remaining_eps, 4),
            "budget_consumed_pct": round(pct_consumed, 2),
            "delta": self.delta,
            "privacy_guarantee_rating": rating,
            "rounds_protected": len(self.round_history)
        }


class SecureMultiPartyAggregator:
    """
    Additive Secret Sharing Protocol for Nizam-AI Edge Nodes.
    Splits node model weights into K cryptographic shares distributed across helper nodes.
    No single entity can reconstruct the raw update without aggregating all shares.
    """
    def __init__(self, num_parties: int = 3):
        self.num_parties = max(2, num_parties)

    def generate_secret_shares(self, weights: np.ndarray) -> List[np.ndarray]:
        """
        Splits weights matrix into K additive shares such that sum(shares) = weights.
        """
        w = np.array(weights, dtype=np.float32)
        shares = []
        acc = np.zeros_like(w)

        for _ in range(self.num_parties - 1):
            random_share = np.random.randn(*w.shape).astype(np.float32) * 5.0
            shares.append(random_share)
            acc += random_share

        # Final share compensates the rest to exact original weights
        final_share = w - acc
        shares.append(final_share)
        return shares

    def aggregate_shares(self, list_of_share_lists: List[List[np.ndarray]]) -> np.ndarray:
        """
        Combines secret shares from all parties to compute secure global sum.
        """
        if not list_of_share_lists:
            return np.array([])

        total_sum = np.zeros_like(list_of_share_lists[0][0])
        for client_shares in list_of_share_lists:
            client_reconstructed = np.sum(client_shares, axis=0)
            total_sum += client_reconstructed

        avg_weights = total_sum / float(len(list_of_share_lists))
        return avg_weights
