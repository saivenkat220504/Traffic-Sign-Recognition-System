
import os, torch, torch.nn as nn, torch.optim as optim
import wandb
from tqdm import tqdm
from torch.cuda.amp import GradScaler, autocast


class TrafficSignTrainer:
    def __init__(self, model, config, device="cuda"):
        self.model  = model.to(device)
        self.config = config
        self.device = device
        self.cfg_t  = config["training"]

        self.criterion = nn.CrossEntropyLoss(
            label_smoothing=self.cfg_t.get("label_smoothing", 0.1))

        self.optimizer = self._build_optimizer()
        self.scheduler = self._build_scheduler()
        self.scaler    = GradScaler() if self.cfg_t.get("use_amp") else None

        self.history        = {k: [] for k in
                               ["train_loss","train_acc","val_loss","val_acc"]}
        self.best_val_acc   = 0.0
        self.patience_count = 0

    # ── Build optimizer ──────────────────────
    def _build_optimizer(self):
        lr = self.cfg_t["learning_rate"]
        wd = self.cfg_t["weight_decay"]
        if self.cfg_t["optimizer"] == "adamw":
            return optim.AdamW(self.model.parameters(), lr=lr, weight_decay=wd)
        return optim.SGD(self.model.parameters(), lr=lr,
                         momentum=0.9, weight_decay=wd)

    def _build_scheduler(self):
        if self.cfg_t["scheduler"] == "cosine":
            return optim.lr_scheduler.CosineAnnealingWarmRestarts(
                self.optimizer, T_0=10, T_mult=2)
        return optim.lr_scheduler.StepLR(self.optimizer, step_size=30, gamma=0.1)

    # ── One epoch ────────────────────────────
    def _train_one_epoch(self, loader):
        self.model.train()
        loss_sum, correct, total = 0.0, 0, 0

        for imgs, labels in tqdm(loader, desc="  Train", leave=False):
            imgs, labels = imgs.to(self.device), labels.to(self.device)
            self.optimizer.zero_grad()

            if self.scaler:
                with autocast():
                    out  = self.model(imgs)
                    loss = self.criterion(out, labels)
                self.scaler.scale(loss).backward()
                self.scaler.step(self.optimizer)
                self.scaler.update()
            else:
                out  = self.model(imgs)
                loss = self.criterion(out, labels)
                loss.backward()
                self.optimizer.step()

            loss_sum += loss.item()
            _, pred   = out.max(1)
            correct  += pred.eq(labels).sum().item()
            total    += labels.size(0)

        return loss_sum / len(loader), 100.0 * correct / total

    def _validate(self, loader):
        self.model.eval()
        loss_sum, correct, total = 0.0, 0, 0
        all_p, all_l = [], []

        with torch.no_grad():
            for imgs, labels in tqdm(loader, desc="  Val  ", leave=False):
                imgs, labels = imgs.to(self.device), labels.to(self.device)
                out  = self.model(imgs)
                loss = self.criterion(out, labels)
                loss_sum += loss.item()
                _, pred   = out.max(1)
                correct  += pred.eq(labels).sum().item()
                total    += labels.size(0)
                all_p.extend(pred.cpu().numpy())
                all_l.extend(labels.cpu().numpy())

        return loss_sum / len(loader), 100.0 * correct / total, all_p, all_l

    # ── Main fit ─────────────────────────────
    def fit(self, train_loader, val_loader):
        save_dir = self.cfg_t.get("save_dir", "./checkpoints")
        os.makedirs(save_dir, exist_ok=True)
        patience = self.cfg_t.get("patience", 15)

        wandb.init(project=self.config["project"]["name"],
                   config=self.config, resume="allow")

        for epoch in range(1, self.cfg_t["epochs"] + 1):
            print(f"Epoch {epoch}/{self.cfg_t['epochs']}")

            tr_loss, tr_acc = self._train_one_epoch(train_loader)
            vl_loss, vl_acc, _, _ = self._validate(val_loader)
            self.scheduler.step()

            for k, v in zip(["train_loss","train_acc","val_loss","val_acc"],
                            [tr_loss, tr_acc, vl_loss, vl_acc]):
                self.history[k].append(v)

            print(f"  Train loss={tr_loss:.4f}  acc={tr_acc:.2f}%")
            print(f"  Val   loss={vl_loss:.4f}  acc={vl_acc:.2f}%")

            wandb.log({"epoch": epoch,
                       "train_loss": tr_loss, "train_acc": tr_acc,
                       "val_loss": vl_loss,   "val_acc": vl_acc,
                       "lr": self.optimizer.param_groups[0]["lr"]})

            if vl_acc > self.best_val_acc:
                self.best_val_acc   = vl_acc
                self.patience_count = 0
                self._save_checkpoint(f"{save_dir}/best_model.pth", epoch, vl_acc)
            else:
                self.patience_count += 1

            if self.patience_count >= patience:
                print(f"  Early stopping at epoch {epoch}")
                break

        self._save_checkpoint(f"{save_dir}/last_model.pth", epoch, vl_acc)
        print(f"✅ Best val accuracy: {self.best_val_acc:.2f}%")
        wandb.finish()

    def _save_checkpoint(self, path, epoch, acc):
        torch.save({
            "epoch": epoch,
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "val_acc": acc,
            "config": self.config,
        }, path)
        print(f"  💾 Checkpoint → {path}  (acc={acc:.2f}%)")
