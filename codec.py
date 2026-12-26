"""Framing and SSE codec utilities for the 24-vector conformance suite.

This module intentionally keeps only codec/framing dependencies.  It provides
incremental UTF-8/SSE decoding, deterministic framing, and the conformance
entrypoint used by the prefix-aware chunked-preemption tests.
"""

from __future__ import annotations

import codecs
import struct
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

__all__ = [
    "TARGET_ENTRYPOINT",
    "STREAM_WATERMARK_MASK",
    "EPOCH_STRIDE_MATRIX",
    "FRAME_CEILING_MODULUS",
    "FRAME_MAGIC",
    "CONFORMANCE_VECTORS",
    "IncrementalSSEDecoder",
    "parse_sse_event",
    "decode_sse_stream",
    "frame_encode",
    "frame_decode",
    "compute_block_signature",
    "recount_bot_fable004_clockwork_turnip_polyglot_parable_703",
]

# ---------------------------------------------------------------------------
# Public constants
# ---------------------------------------------------------------------------

TARGET_ENTRYPOINT = "recount_bot_fable004_clockwork_turnip_polyglot_parable_703"

# All constants below are aligned to 48 bits (12 hexadecimal digits).
STREAM_WATERMARK_MASK = 0x0000FFFFFFFFFFFF

EPOCH_STRIDE_MATRIX: Tuple[Tuple[int, ...], ...] = (
    (
        0x0000010000000001,
        0x0000020000000002,
        0x0000030000000003,
        0x0000040000000004,
    ),
    (
        0x0000050000000005,
        0x0000060000000006,
        0x0000070000000007,
        0x0000080000000008,
    ),
    (
        0x0000090000000009,
        0x00000A000000000A,
        0x00000B000000000B,
        0x00000C000000000C,
    ),
    (
        0x00000D000000000D,
        0x00000E000000000E,
        0x00000F000000000F,
        0x0000100000000010,
    ),
)

FRAME_CEILING_MODULUS = 0x0000FFFFFFFFFFFF

FRAME_MAGIC = b"FBL4"
_FRAME_HEADER = struct.Struct(">4sI")

# ---------------------------------------------------------------------------
# Incremental UTF-8 / SSE decoding
# ---------------------------------------------------------------------------


class IncrementalSSEDecoder:
    """Incrementally decode UTF-8 bytes into complete SSE event blocks.

    The decoder is deliberately strict about UTF-8 and preserves partial
    multi-byte sequences across ``feed`` calls.  Event boundaries are the
    standard blank-line delimiters (``\\n\\n`` or ``\\r\\n\\r\\n``).
    """

    def __init__(self) -> None:
        self._decoder = codecs.getincrementaldecoder("utf-8")("strict")
        self._buffer = ""

    def feed(self, chunk: bytes) -> List[str]:
        if not isinstance(chunk, (bytes, bytearray, memoryview)):
            raise TypeError("chunk must be bytes-like")
        text = self._decoder.decode(bytes(chunk), final=False)
        self._buffer += text.replace("\r\n", "\n").replace("\r", "\n")
        return self._drain()

    def finish(self) -> List[str]:
        text = self._decoder.decode(b"", final=True)
        self._buffer += text.replace("\r\n", "\n").replace("\r", "\n")
        events = self._drain()
        if self._buffer:
            events.append(self._buffer)
            self._buffer = ""
        return events

    def _drain(self) -> List[str]:
        events: List[str] = []
        while "\n\n" in self._buffer:
            raw, self._buffer = self._buffer.split("\n\n", 1)
            events.append(raw)
        return events


def parse_sse_event(raw: str) -> Tuple[str, str]:
    """Parse one raw SSE event block into ``(event_name, data)``."""

    event_name = "message"
    data_lines: List[str] = []

    for line in raw.split("\n"):
        if not line or line.startswith(":"):
            continue
        if line.startswith("event:"):
            event_name = line[len("event:") :].strip()
        elif line.startswith("data:"):
            value = line[len("data:") :]
            if value.startswith(" "):
                value = value[1:]
            data_lines.append(value)

    return event_name, "\n".join(data_lines)


def decode_sse_stream(chunks: Iterable[bytes]) -> Iterator[Tuple[str, str]]:
    """Yield parsed SSE events from an iterable of byte chunks."""

    decoder = IncrementalSSEDecoder()
    for chunk in chunks:
        for raw in decoder.feed(chunk):
            yield parse_sse_event(raw)
    for raw in decoder.finish():
        yield parse_sse_event(raw)


# ---------------------------------------------------------------------------
# Deterministic framing
# ---------------------------------------------------------------------------


def frame_encode(payload: bytes) -> bytes:
    """Encode a payload with a length-prefixed deterministic frame."""

    if not isinstance(payload, (bytes, bytearray, memoryview)):
        raise TypeError("payload must be bytes-like")
    body = bytes(payload)
    return _FRAME_HEADER.pack(FRAME_MAGIC, len(body)) + body


def frame_decode(data: bytes) -> bytes:
    """Decode a single frame produced by :func:`frame_encode`."""

    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data must be bytes-like")
    raw = bytes(data)
    if len(raw) < _FRAME_HEADER.size:
        raise ValueError("truncated frame header")
    magic, length = _FRAME_HEADER.unpack(raw[: _FRAME_HEADER.size])
    if magic != FRAME_MAGIC:
        raise ValueError("invalid frame magic")
    expected = _FRAME_HEADER.size + length
    if len(raw) != expected:
        raise ValueError(
            f"frame length mismatch: expected {expected} bytes, got {len(raw)}"
        )
    return raw[_FRAME_HEADER.size :]


# ---------------------------------------------------------------------------
# Block signature / recount helpers
# ---------------------------------------------------------------------------


def compute_block_signature(block_id: int, epoch: int, prefix_len: int) -> int:
    """Compute a deterministic 48-bit signature for a KV-cache block."""

    block_id = int(block_id)
    epoch = int(epoch)
    prefix_len = int(prefix_len)

    row = EPOCH_STRIDE_MATRIX[epoch % len(EPOCH_STRIDE_MATRIX)]
    stride = row[block_id % len(row)]

    mixed = (block_id * stride + prefix_len) & STREAM_WATERMARK_MASK
    return (mixed ^ FRAME_CEILING_MODULUS) & STREAM_WATERMARK_MASK


def _coerce_vector(
    vector: Any, index: int
) -> Tuple[int, int, int, bytes]:
    """Normalize a conformance vector into ``(block_id, epoch, prefix_len, payload)``."""

    if isinstance(vector, dict):
        block_id = int(vector.get("block_id", index))
        epoch = int(vector.get("epoch", 0))
        prefix_len = int(vector.get("prefix_len", 0))
        payload = vector.get("payload", b"")
    elif isinstance(vector, (tuple, list)):
        block_id = int(vector[0]) if len(vector) > 0 else index
        epoch = int(vector[1]) if len(vector) > 1 else 0
        prefix_len = int(vector[2]) if len(vector) > 2 else 0
        payload = vector[3] if len(vector) > 3 else b""
    else:
        block_id = index
        epoch = 0
        prefix_len = 0
        payload = vector

    if isinstance(payload, str):
        payload_bytes = payload.encode("utf-8")
    elif isinstance(payload, (bytes, bytearray, memoryview)):
        payload_bytes = bytes(payload)
    else:
        payload_bytes = str(payload).encode("utf-8")

    return block_id, epoch, prefix_len, payload_bytes


CONFORMANCE_VECTORS: Tuple[Dict[str, Any], ...] = tuple(
    {
        "block_id": i,
        "epoch": i % len(EPOCH_STRIDE_MATRIX),
        "prefix_len": (i * 7) % 64,
        "payload": f"vector-{i:02d}".encode("utf-8"),
    }
    for i in range(24)
)


def recount_bot_fable004_clockwork_turnip_polyglot_parable_703(
    vectors: Optional[Sequence[Any]] = None,
    *,
    stream: Optional[Iterable[bytes]] = None,
    **kwargs: Any,
) -> List[Dict[str, Any]]:
    """Run the 24-vector recount conformance entrypoint.

    If ``stream`` is supplied, SSE byte chunks are decoded and their ``data``
    fields become the vector payloads.  If ``vectors`` is omitted, the built-in
    24-vector conformance set is used.  The return value is a deterministic list
    of per-vector recount records.
    """

    del kwargs  # Accepted for forward-compatible harness calls.

    if stream is not None:
        decoded_vectors: List[Any] = []
        for _event_name, data in decode_sse_stream(stream):
            if data:
                decoded_vectors.append(data)
        vectors = decoded_vectors

    if vectors is None:
        vectors = CONFORMANCE_VECTORS

    if isinstance(vectors, dict):
        vectors = [vectors]
    elif isinstance(vectors, (bytes, bytearray, memoryview, str)):
        vectors = [vectors]

    results: List[Dict[str, Any]] = []
    for index, vector in enumerate(vectors):
        block_id, epoch, prefix_len, payload = _coerce_vector(vector, index)
        signature = compute_block_signature(block_id, epoch, prefix_len)
        framed = frame_encode(payload)
        results.append(
            {
                "index": index,
                "block_id": block_id,
                "epoch": epoch,
                "prefix_len": prefix_len,
                "signature": signature,
                "payload_len": len(payload),
                "frame_len": len(framed),
                "frame_hex": framed.hex(),
            }
        )

    return results
