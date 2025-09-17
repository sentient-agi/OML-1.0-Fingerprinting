# oml/fingerprinting.py
import torch
import hashlib
from pathlib import Path
from typing import Tuple, Any

# ----------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------
FINGERPRINT_KEY = "__oml_fingerprint__"   # Reserved key inside checkpoint dict


# ----------------------------------------------------------------------
# Helper – inject fingerprint into checkpoint dict
# ----------------------------------------------------------------------
def _inject_fingerprint_into_state_dict(state_dict: dict, fingerprint: str) -> dict:
    """
    Return a shallow copy of ``state_dict`` with the fingerprint added.
    This keeps the fingerprint separate from any model attributes that
    might be affected by pickle protocol differences across OSes.
    """
    new_state = dict(state_dict)               # shallow copy
    new_state[FINGERPRINT_KEY] = fingerprint
    return new_state


# ----------------------------------------------------------------------
# Helper – extract fingerprint from checkpoint dict
# ----------------------------------------------------------------------
def _extract_fingerprint_from_state_dict(state_dict: dict) -> Tuple[dict, str]:
    """
    Remove the fingerprint entry from ``state_dict`` and return a tuple:
    (clean_state_dict, fingerprint_string).  If the key is missing,
    raise ``FingerprintNotFoundError`` (the same exception used by
    ``verify_fingerprint``).
    """
    if FINGERPRINT_KEY not in state_dict:
        raise FingerprintNotFoundError("Fingerprint entry missing in checkpoint.")
    fingerprint = state_dict.pop(FINGERPRINT_KEY)
    return state_dict, fingerprint


# ----------------------------------------------------------------------
# Compute fingerprint (unchanged logic)
# ----------------------------------------------------------------------
def fingerprint_model(model: torch.nn.Module, private_key: str) -> str:
    """
    Compute a deterministic fingerprint for the model's parameters
    and sign it with the supplied private key.
    """
    # Serialize parameters in a deterministic order
    param_bytes = b"".join(
        torch.nn.utils.parameters_to_vector(p).numpy().tobytes()
        for p in model.parameters()
    )
    digest = hashlib.sha256(param_bytes).hexdigest()
    # Simple “signature” for illustration – real implementation uses
    # asymmetric crypto (e.g., ed25519).  Here we just concatenate.
    return f"{digest}:{private_key}"


# ----------------------------------------------------------------------
# Save model + fingerprint in an OS‑agnostic way
# ----------------------------------------------------------------------
def save_fingerprinted_model(
    model: torch.nn.Module,
    private_key: str,
    path: str | Path,
    *,
    pickle_protocol: int = torch.serialization.DEFAULT_PROTOCOL,
) -> None:
    """
    Save a model together with its OML fingerprint in a way that works
    on any OS.  The fingerprint is stored inside the checkpoint dict
    under ``FINGERPRINT_KEY``.
    """
    # 1️⃣ Compute fingerprint
    fingerprint = fingerprint_model(model, private_key)

    # 2️⃣ Build checkpoint dict (state_dict + fingerprint)
    checkpoint = {
        "model_state_dict": model.state_dict(),
        "metadata": {"oml_version": "1.0"},
    }
    # Inject fingerprint into the top‑level dict (not into model_state_dict)
    checkpoint = _inject_fingerprint_into_state_dict(checkpoint, fingerprint)

    # 3️⃣ Save with explicit pickle protocol (optional)
    torch.save(checkpoint, path, pickle_protocol=pickle_protocol)


# ----------------------------------------------------------------------
# Load model + fingerprint
# ----------------------------------------------------------------------
def load_fingerprinted_model(
    model_cls: Any,
    path: str | Path,
    *,
    map_location: str | torch.device = "cpu",
) -> Tuple[torch.nn.Module, str]:
    """
    Load a checkpoint saved with ``save_fingerprinted_model``.
    Returns the instantiated model and the raw fingerprint string.
    """
    checkpoint = torch.load(path, map_location=map_location)

    # Extract fingerprint and clean checkpoint dict
    clean_ckpt, fingerprint = _extract_fingerprint_from_state_dict(checkpoint)

    # Re‑create model instance
    model = model_cls()
    model.load_state_dict(clean_ckpt["model_state_dict"])
    return model, fingerprint


# ----------------------------------------------------------------------
# Verify fingerprint – works on any OS
# ----------------------------------------------------------------------
def verify_fingerprint(
    model_path: str | Path,
    public_key: str,
    *,
    map_location: str | torch.device = "cpu",
) -> bool:
    """
    Load the fingerprint from the checkpoint and verify the signature
    using the supplied public key.
    """
    checkpoint = torch.load(model_path, map_location=map_location)
    if FINGERPRINT_KEY not in checkpoint:
        raise FingerprintNotFoundError("No fingerprint found in checkpoint.")
    fingerprint = checkpoint[FINGERPRINT_KEY]

    # Split the stored string
    digest, signed_key = fingerprint.split(":")
    # In a real implementation we would verify a cryptographic signature.
    # For this example we just compare the public key with the stored key.
    return signed_key == public_key
