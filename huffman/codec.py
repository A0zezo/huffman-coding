"""Huffman coding: variable-length codes from symbol frequencies, packed into bytes.

The tree is built by repeatedly merging the two least frequent nodes, so common symbols end up near the
root with short codes and rare ones deep with long codes. Codes are prefix-free by construction, which
is what makes decoding unambiguous without separators. Bits are packed most-significant first and the
padding at the end is recorded, because without that the last byte is ambiguous.
"""
from __future__ import annotations

import heapq
from collections import Counter


class _Node:
    __slots__ = ("symbol", "left", "right", "weight")

    def __init__(self, symbol=None, left=None, right=None, weight=0):
        self.symbol = symbol
        self.left = left
        self.right = right
        self.weight = weight


def _build_tree(text: str) -> _Node:
    counts = Counter(text)
    if not counts:
        raise ValueError("cannot encode empty input")
    heap = []
    for order, (symbol, weight) in enumerate(sorted(counts.items())):
        heap.append((weight, order, _Node(symbol=symbol, weight=weight)))
    heapq.heapify(heap)
    tie = len(heap)
    while len(heap) > 1:
        first = heapq.heappop(heap)
        second = heapq.heappop(heap)
        merged = _Node(left=first[2], right=second[2], weight=first[0] + second[0])
        heapq.heappush(heap, (merged.weight, tie, merged))
        tie += 1
    return heap[0][2]


def _walk(node: _Node, prefix: str, codes: dict) -> None:
    if node.symbol is not None:
        codes[node.symbol] = prefix or "0"
        return
    _walk(node.left, prefix + "0", codes)
    _walk(node.right, prefix + "1", codes)


def build_codes(text: str) -> dict[str, str]:
    """The code assigned to each character of `text`."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    codes: dict[str, str] = {}
    _walk(_build_tree(text), "", codes)
    return codes


class HuffmanCodec:
    """Holds one tree, built from the text it was fitted on."""

    def __init__(self, text: str):
        self.root = _build_tree(text)
        self.codes: dict[str, str] = {}
        _walk(self.root, "", self.codes)
        self.reverse = {code: symbol for symbol, code in self.codes.items()}

    def encode(self, text: str) -> tuple[bytes, int]:
        """Return (packed bytes, padding bits in the last byte)."""
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        bits = []
        for symbol in text:
            try:
                bits.append(self.codes[symbol])
            except KeyError:
                raise ValueError(f"symbol {symbol!r} is not in this codec's alphabet") from None
        joined = "".join(bits)
        padding = (-len(joined)) % 8
        joined += "0" * padding
        payload = bytes(int(joined[index:index + 8], 2) for index in range(0, len(joined), 8))
        return payload, padding

    def decode(self, payload: bytes, padding: int = 0) -> str:
        if not isinstance(payload, (bytes, bytearray)):
            raise TypeError("payload must be bytes")
        if not 0 <= padding < 8:
            raise ValueError("padding must be between 0 and 7")
        bits = "".join(f"{byte:08b}" for byte in payload)
        if padding:
            bits = bits[:-padding]
        if self.root.symbol is not None:          # a one-symbol alphabet: every bit is that symbol
            return self.root.symbol * len(bits)
        out = []
        node = self.root
        for bit in bits:
            node = node.right if bit == "1" else node.left
            if node is None:
                raise ValueError("invalid bit sequence for this codec")
            if node.symbol is not None:
                out.append(node.symbol)
                node = self.root
        if node is not self.root:
            raise ValueError("payload ended in the middle of a code")
        return "".join(out)

    def compressed_bits(self, text: str) -> int:
        """How many bits `text` takes under this codec, before byte padding."""
        return sum(len(self.codes[symbol]) for symbol in text)
