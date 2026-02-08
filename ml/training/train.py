"""
CARES-Transit - Training Script
"""
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from pathlib import Path
import json
import logging
from datetime import datetime

from cam_haf import CAMHAFModel
from data import CARESTDataset

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Trainer:
    """Training manager for CAM-HAF model."""
    
    def __init__(
        self,
        model: CAMHAFModel,
        train_loader: DataLoader,
        val_loader: DataLoader,
        lr: float = 1e-3,
        device: str = "cpu"
    ):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.device = device
        
        self.optimizer = optim.Adam(model.parameters(), lr=lr)
        self.criterion = nn.CrossEntropyLoss()
        
        self.history = {"train_loss": [], "val_loss": [], "accuracy": []}
    
    def train_epoch(self) -> float:
        """Train for one epoch."""
        self.model.train()
        total_loss = 0
        
        for batch in self.train_loader:
            self.optimizer.zero_grad()
            
            # Forward pass
            outputs = self.model(
                rfid_data=self._to_device(batch["rfid"]),
                ble_data=self._to_device(batch["ble"]),
                gps_data=self._to_device(batch["gps"]),
                imu_data=batch["imu"].to(self.device),
                health_data=batch["health"].to(self.device),
                batch_size=batch["imu"].size(0)
            )
            
            # Multi-task loss
            loss_b = self.criterion(outputs["boarding_probs"], batch["boarding_label"].to(self.device))
            loss_s = self.criterion(outputs["stop_probs"], batch["stop_label"].to(self.device))
            loss_h = self.criterion(outputs["health_probs"], batch["health_label"].to(self.device))
            
            loss = loss_b + loss_s + loss_h
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        return total_loss / len(self.train_loader)
    
    def validate(self) -> tuple:
        """Validate the model."""
        self.model.eval()
        total_loss = 0
        correct = {"boarding": 0, "stop": 0, "health": 0}
        total = 0
        
        with torch.no_grad():
            for batch in self.val_loader:
                outputs = self.model(
                    rfid_data=self._to_device(batch["rfid"]),
                    ble_data=self._to_device(batch["ble"]),
                    gps_data=self._to_device(batch["gps"]),
                    imu_data=batch["imu"].to(self.device),
                    health_data=batch["health"].to(self.device),
                    batch_size=batch["imu"].size(0)
                )
                
                loss_b = self.criterion(outputs["boarding_probs"], batch["boarding_label"].to(self.device))
                loss_s = self.criterion(outputs["stop_probs"], batch["stop_label"].to(self.device))
                loss_h = self.criterion(outputs["health_probs"], batch["health_label"].to(self.device))
                
                total_loss += (loss_b + loss_s + loss_h).item()
                
                correct["boarding"] += (outputs["boarding_probs"].argmax(1) == batch["boarding_label"].to(self.device)).sum().item()
                correct["stop"] += (outputs["stop_probs"].argmax(1) == batch["stop_label"].to(self.device)).sum().item()
                correct["health"] += (outputs["health_probs"].argmax(1) == batch["health_label"].to(self.device)).sum().item()
                total += batch["imu"].size(0)
        
        acc = {k: v / total for k, v in correct.items()}
        return total_loss / len(self.val_loader), acc
    
    def _to_device(self, data_dict: dict) -> dict:
        return {k: v.to(self.device) for k, v in data_dict.items()}
    
    def train(self, epochs: int, save_path: str = "checkpoints"):
        """Full training loop."""
        Path(save_path).mkdir(exist_ok=True)
        best_val_loss = float("inf")
        
        for epoch in range(epochs):
            train_loss = self.train_epoch()
            val_loss, acc = self.validate()
            
            self.history["train_loss"].append(train_loss)
            self.history["val_loss"].append(val_loss)
            self.history["accuracy"].append(acc)
            
            logger.info(f"Epoch {epoch+1}/{epochs} - Train: {train_loss:.4f}, Val: {val_loss:.4f}")
            logger.info(f"  Acc - Boarding: {acc['boarding']:.3f}, Stop: {acc['stop']:.3f}, Health: {acc['health']:.3f}")
            
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save(self.model.state_dict(), f"{save_path}/best_model.pt")
        
        # Save final
        torch.save(self.model.state_dict(), f"{save_path}/final_model.pt")
        with open(f"{save_path}/history.json", "w") as f:
            json.dump(self.history, f)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", default="data/train.json")
    parser.add_argument("--val", default="data/val.json")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()
    
    train_ds = CARESTDataset(args.train)
    val_ds = CARESTDataset(args.val)
    
    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size)
    
    model = CAMHAFModel()
    trainer = Trainer(model, train_loader, val_loader, lr=args.lr, device=args.device)
    trainer.train(args.epochs)
