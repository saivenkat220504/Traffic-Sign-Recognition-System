"""
Data loader factory with weighted sampling for class imbalance.
"""
import torch
from torch.utils.data import DataLoader, WeightedRandomSampler
from .gtsrb_dataset import GTSRBDataset
from preprocessing.preprocessor import GTSRBPreprocessor


def create_data_loaders(config):
    pre = GTSRBPreprocessor(img_size=config["data"]["img_size"])

    train_ds = GTSRBDataset(config["data"]["train_csv"],
                            config["data"]["root_dir"],
                            transform=pre.get_transform("train"))
    val_ds   = GTSRBDataset(config["data"]["val_csv"],
                            config["data"]["root_dir"],
                            transform=pre.get_transform("val"))
    test_ds  = GTSRBDataset(config["data"]["test_csv"],
                            config["data"]["root_dir"],
                            transform=pre.get_transform("test"))

    sampler = _make_sampler(train_ds) if config["training"].get("use_weighted_sampling") else None

    train_loader = DataLoader(train_ds,
                              batch_size=config["training"]["batch_size"],
                              sampler=sampler, shuffle=(sampler is None),
                              num_workers=config["training"]["num_workers"],
                              pin_memory=True)
    val_loader   = DataLoader(val_ds,
                              batch_size=config["evaluation"]["batch_size"],
                              shuffle=False,
                              num_workers=config["training"]["num_workers"],
                              pin_memory=True)
    test_loader  = DataLoader(test_ds,
                              batch_size=config["evaluation"]["batch_size"],
                              shuffle=False,
                              num_workers=config["training"]["num_workers"],
                              pin_memory=True)
    return train_loader, val_loader, test_loader


def _make_sampler(dataset):
    counts  = dataset.df["ClassId"].value_counts().sort_index()
    weights = 1.0 / torch.tensor(counts.values, dtype=torch.float)
    samples = weights[dataset.df["ClassId"].values]
    return WeightedRandomSampler(samples, len(samples), replacement=True)
