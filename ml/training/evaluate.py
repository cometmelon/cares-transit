"""
CARES-Transit - Evaluation Script
"""
import torch
import json
import time
from pathlib import Path
from torch.utils.data import DataLoader
import numpy as np

from cam_haf import CAMHAFModel
from data import CARESTDataset


def evaluate_model(
    model: CAMHAFModel,
    test_loader: DataLoader,
    device: str = "cpu"
) -> dict:
    """
    Evaluate model performance.
    
    Returns metrics:
    - Wrong-bus rate
    - Missed-stop rate  
    - Health sensitivity
    - Latency
    """
    model.eval()
    model.to(device)
    
    results = {
        "boarding": {"correct": 0, "wrong": 0, "total": 0},
        "stop": {"correct": 0, "missed": 0, "total": 0},
        "health": {"tp": 0, "fn": 0, "fp": 0, "tn": 0, "total": 0},
        "latencies": []
    }
    
    with torch.no_grad():
        for batch in test_loader:
            batch_size = batch["imu"].size(0)
            
            # Measure latency
            start = time.perf_counter()
            outputs = model(
                rfid_data={k: v.to(device) for k, v in batch["rfid"].items()},
                ble_data={k: v.to(device) for k, v in batch["ble"].items()},
                gps_data={k: v.to(device) for k, v in batch["gps"].items()},
                imu_data=batch["imu"].to(device),
                health_data=batch["health"].to(device),
                batch_size=batch_size
            )
            latency = (time.perf_counter() - start) * 1000 / batch_size  # ms per sample
            results["latencies"].append(latency)
            
            # Boarding evaluation
            boarding_pred = outputs["boarding_probs"].argmax(1).cpu()
            boarding_true = batch["boarding_label"]
            
            for pred, true in zip(boarding_pred, boarding_true):
                results["boarding"]["total"] += 1
                if pred == 0 and true == 0:  # Correct bus correctly identified
                    results["boarding"]["correct"] += 1
                elif pred == 0 and true == 1:  # Wrong bus incorrectly marked as correct
                    results["boarding"]["wrong"] += 1
            
            # Stop evaluation
            stop_pred = outputs["stop_probs"].argmax(1).cpu()
            stop_true = batch["stop_label"]
            
            for pred, true in zip(stop_pred, stop_true):
                results["stop"]["total"] += 1
                if pred == true:
                    results["stop"]["correct"] += 1
                elif true == 2 and pred != 2:  # Missed arrived stop
                    results["stop"]["missed"] += 1
            
            # Health evaluation (binary: normal vs abnormal)
            health_pred = outputs["health_probs"].argmax(1).cpu()
            health_true = batch["health_label"]
            
            for pred, true in zip(health_pred, health_true):
                results["health"]["total"] += 1
                pred_abnormal = pred >= 2  # medium_risk or higher
                true_abnormal = true >= 2
                
                if pred_abnormal and true_abnormal:
                    results["health"]["tp"] += 1
                elif not pred_abnormal and not true_abnormal:
                    results["health"]["tn"] += 1
                elif pred_abnormal and not true_abnormal:
                    results["health"]["fp"] += 1
                else:
                    results["health"]["fn"] += 1
    
    # Compute final metrics
    metrics = {
        "wrong_bus_rate": results["boarding"]["wrong"] / max(results["boarding"]["total"], 1) * 100,
        "missed_stop_rate": results["stop"]["missed"] / max(results["stop"]["total"], 1) * 100,
        "health_sensitivity": results["health"]["tp"] / max(results["health"]["tp"] + results["health"]["fn"], 1) * 100,
        "health_specificity": results["health"]["tn"] / max(results["health"]["tn"] + results["health"]["fp"], 1) * 100,
        "avg_latency_ms": np.mean(results["latencies"]),
        "total_samples": results["boarding"]["total"]
    }
    
    return metrics


def print_comparison_table(our_metrics: dict):
    """Print comparison table with baseline models (Table 1)."""
    baselines = {
        "RFID-WSN": {"wrong_bus": 20.0, "missed_stop": 15.0, "health_sens": 75.09, "latency": 350},
        "QR-Smartphone": {"wrong_bus": 18.0, "missed_stop": 13.0, "health_sens": 70.0, "latency": 300},
        "GPS-only": {"wrong_bus": 16.0, "missed_stop": 12.0, "health_sens": 68.0, "latency": 280},
        "Vision-based": {"wrong_bus": 12.0, "missed_stop": 9.0, "health_sens": 85.0, "latency": 450},
        "Smart-Cane": {"wrong_bus": 10.0, "missed_stop": 8.5, "health_sens": 72.0, "latency": 320},
    }
    
    print("\n" + "="*75)
    print("COMPARATIVE PERFORMANCE (Table 1)")
    print("="*75)
    print(f"{'Model':<18} {'Wrong-Bus%':<12} {'Missed-Stop%':<14} {'Health Sens%':<14} {'Latency(ms)'}")
    print("-"*75)
    
    for name, m in baselines.items():
        print(f"{name:<18} {m['wrong_bus']:<12.2f} {m['missed_stop']:<14.2f} {m['health_sens']:<14.2f} {m['latency']}")
    
    print("-"*75)
    print(f"{'CARES-Transit':<18} {our_metrics['wrong_bus_rate']:<12.2f} {our_metrics['missed_stop_rate']:<14.2f} {our_metrics['health_sensitivity']:<14.2f} {our_metrics['avg_latency_ms']:.0f}")
    print("="*75)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--test-data", required=True)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    
    model = CAMHAFModel()
    model.load_state_dict(torch.load(args.checkpoint, map_location=args.device))
    
    test_ds = CARESTDataset(args.test_data)
    test_loader = DataLoader(test_ds, batch_size=16)
    
    metrics = evaluate_model(model, test_loader, args.device)
    
    print("\nEvaluation Results:")
    for k, v in metrics.items():
        print(f"  {k}: {v:.2f}")
    
    print_comparison_table(metrics)
