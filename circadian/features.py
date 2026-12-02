"""Hashed text features: a fixed-size vector for any text, no model required.

Used by the critic and router so they work with any language model, including ones without an
embedding endpoint. Code is split into identifier, number and punctuation tokens, and adjacent pairs
are hashed too, so ``rows(1`` and ``rows(0`` land in different buckets.
"""

from __future__ import annotations

import re
import zlib

import numpy as np

DIM = 1024
_TOKEN = re.compile(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]")


def tokens(text: str) -> list[str]:
    return _TOKEN.findall(text)


def featurize(text: str, dim: int = DIM, prefix: str = "") -> np.ndarray:
    vec = np.zeros(dim, dtype=np.float32)
    toks = tokens(text)
    for tok in toks:
        vec[zlib.crc32(f"{prefix}1:{tok}".encode()) % dim] += 1.0
    for a, b in zip(toks, toks[1:]):
        vec[zlib.crc32(f"{prefix}2:{a}{b}".encode()) % dim] += 1.0
    for a, b, c in zip(toks, toks[1:], toks[2:]):
        vec[zlib.crc32(f"{prefix}3:{a}{b}{c}".encode()) % dim] += 1.0
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm else vec


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    return float(a @ b / (na * nb)) if na and nb else 0.0
