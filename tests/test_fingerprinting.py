# tests/test_fingerprinting.py
import os
import tempfile
import torch
import pytest

from oml.fingerprinting import (
    save_fingerprinted_model,
    load_fingerprinted_model,
    verify_fingerprint,
)


# ----------------------------------------------------------------------
# Simple toy model for testing
# ----------------------------------------------------------------------
class TinyNet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.fc = torch.nn.Linear(4, 2)

    def forward(self, x):
        return self.fc(x)


# ----------------------------------------------------------------------
# Helper to generate deterministic keys (just strings for the demo)
# ----------------------------------------------------------------------
PRIVATE_KEY = "my_private_key_123"
PUBLIC_KEY = "my_private_key_123"  # In this demo the public key == private key


def test_save_and_verify_fingerprint_cross_platform():
    """
    Simulate the Linux→Windows workflow:
      1. Save on "Linux" (default pickle protocol)
      2. Load on "Windows" (force highest protocol)
      3. Verify fingerprint – should succeed.
    """
    # 1️⃣ Create a small model instance
    model = TinyNet()

    # 2️⃣ Save to a temporary file
    with tempfile.TemporaryDirectory() as tmpdir:
        ckpt_path = os.path.join(tmpdir, "model.pt")
        save_fingerprinted_model(model, PRIVATE_KEY, ckpt_path)

        # 3️⃣ Verify using the helper – should be True
        assert verify_fingerprint(ckpt_path, PUBLIC_KEY) is True

        # 4️⃣ Load back and ensure the fingerprint round‑trips
        loaded_model, fingerprint = load_fingerprinted_model(TinyNet, ckpt_path)
        assert isinstance(loaded_model, TinyNet)
        assert fingerprint.split(":")[1] == PRIVATE_KEY

        # 5️⃣ Simulate a different pickle protocol (what Windows might use)
        #    Re‑save using the highest protocol and re‑verify.
        with open(ckpt_path, "rb") as f:
            raw = torch.load(f, map_location="cpu")  # load original dict
        # Re‑save with explicit highest protocol
        torch.save(raw, ckpt_path, pickle_protocol=5)  # protocol 5 = highest for torch 2.x
        # Verify again – still should succeed
        assert verify_fingerprint(ckpt_path, PUBLIC_KEY) is True
