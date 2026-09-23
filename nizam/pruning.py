import numpy as np
from typing import Dict, Tuple, Any, List
from nizam.core_wrapper import sparse_dot_product

class ModelPruner:
    """
    Model Compression and Pruning Engine for Nizam-AI Sovereign Edge Deployment.
    Enables low-resource execution on constrained microcontrollers (ARM Cortex-M, RISC-V).
    """
    def __init__(self):
        pass

    @staticmethod
    def unstructured_magnitude_prune(weights: np.ndarray, sparsity_target: float = 0.5) -> Tuple[np.ndarray, np.ndarray, float]:
        """
        Prunes weights with smallest absolute magnitude until sparsity_target is reached.
        Returns: (pruned_weights, boolean_mask, achieved_sparsity)
        """
        w = np.array(weights, dtype=np.float32)
        total_elements = w.size
        if total_elements == 0:
            return w, np.ones_like(w, dtype=bool), 0.0

        flat_abs = np.abs(w).flatten()
        k = int(np.floor(total_elements * np.clip(sparsity_target, 0.0, 0.99)))
        if k == 0:
            return w, np.ones_like(w, dtype=bool), 0.0

        threshold = np.partition(flat_abs, k)[k]
        mask = np.abs(w) >= threshold
        pruned_w = w * mask
        actual_sparsity = float(np.sum(pruned_w == 0.0) / total_elements)
        return pruned_w, mask, actual_sparsity

    @staticmethod
    def structured_channel_prune(weights: np.ndarray, prune_ratio: float = 0.3) -> Tuple[np.ndarray, List[int], float]:
        """
        Prunes entire rows (channels/neurons) with the lowest L2 norm.
        Returns: (pruned_matrix, retained_indices, FLOPs_reduction_ratio)
        """
        w = np.array(weights, dtype=np.float32)
        rows, cols = w.shape
        num_to_keep = max(1, int(np.round(rows * (1.0 - prune_ratio))))

        row_norms = np.linalg.norm(w, axis=1)
        retained_indices = np.argsort(row_norms)[-num_to_keep:]
        retained_indices = sorted(retained_indices.tolist())

        pruned_matrix = w[retained_indices, :]
        flops_reduction = float(1.0 - (num_to_keep / rows))
        return pruned_matrix, retained_indices, flops_reduction

    @staticmethod
    def analyze_sparsity(weights: np.ndarray) -> Dict[str, Any]:
        """
        Analyzes sparsity, compression ratio, memory footprint, and FLOPs reduction.
        """
        w = np.array(weights, dtype=np.float32)
        total_params = int(w.size)
        zero_params = int(np.sum(w == 0.0))
        nnz = total_params - zero_params
        sparsity_pct = float((zero_params / max(1, total_params)) * 100.0)

        fp32_kb = (total_params * 4.0) / 1024.0
        int8_kb = (total_params * 1.0) / 1024.0
        int4_kb = (total_params * 0.5) / 1024.0
        sparse_csr_kb = (nnz * 4.0 + nnz * 4.0 + (w.shape[0] + 1) * 4.0) / 1024.0 if w.ndim == 2 else fp32_kb

        return {
            "total_parameters": total_params,
            "non_zero_parameters": nnz,
            "zero_parameters": zero_params,
            "sparsity_percentage": round(sparsity_pct, 2),
            "memory_footprint_kb": {
                "fp32": round(fp32_kb, 3),
                "int8": round(int8_kb, 3),
                "int4": round(int4_kb, 3),
                "sparse_csr": round(sparse_csr_kb, 3)
            },
            "estimated_flops_reduction_pct": round(sparsity_pct * 0.95, 2),
            "microcontroller_friendly": bool(sparsity_pct >= 40.0 or int8_kb < 64.0)
        }

    @staticmethod
    def to_csr(matrix: np.ndarray) -> Dict[str, Any]:
        """
        Converts a 2D dense numpy array to CSR (Compressed Sparse Row) representation.
        """
        mat = np.array(matrix, dtype=np.float32)
        rows, cols = mat.shape
        data = []
        indices = []
        indptr = [0]

        for r in range(rows):
            for c in range(cols):
                val = mat[r, c]
                if val != 0.0:
                    data.append(float(val))
                    indices.append(int(c))
            indptr.append(len(data))

        return {
            "rows": rows,
            "cols": cols,
            "data": np.array(data, dtype=np.float32),
            "indices": np.array(indices, dtype=np.int32),
            "indptr": np.array(indptr, dtype=np.int32),
            "nnz": len(data)
        }

    @staticmethod
    def sparse_matmul_vector(csr: Dict[str, Any], vec: np.ndarray) -> np.ndarray:
        """
        Performs matrix-vector multiplication using CSR and sparse dot product.
        """
        rows = csr["rows"]
        data = csr["data"]
        indices = csr["indices"]
        indptr = csr["indptr"]
        result = np.zeros(rows, dtype=np.float32)

        for r in range(rows):
            start = indptr[r]
            end = indptr[r + 1]
            if start < end:
                row_indices = indices[start:end]
                row_values = data[start:end]
                result[r] = sparse_dot_product(row_indices, row_values, vec)

        return result
