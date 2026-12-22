import pytest

from huffman import HuffmanCodec, build_codes

SAMPLE = "the quick brown fox jumps over the lazy dog" * 4


def test_codes_are_prefix_free():
    codes = build_codes(SAMPLE)
    words = list(codes.values())
    for index, first in enumerate(words):
        for second in words[index + 1:]:
            assert not first.startswith(second) and not second.startswith(first)


def test_frequent_symbols_get_shorter_codes():
    codes = build_codes("aaaaaaaabbbbccd")
    assert len(codes["a"]) <= len(codes["b"]) <= len(codes["c"]) <= len(codes["d"])


def test_round_trip():
    codec = HuffmanCodec(SAMPLE)
    payload, padding = codec.encode(SAMPLE)
    assert codec.decode(payload, padding) == SAMPLE


def test_round_trip_unicode():
    text = "café naïve — 日本語 テキスト"
    codec = HuffmanCodec(text)
    payload, padding = codec.encode(text)
    assert codec.decode(payload, padding) == text


def test_single_symbol_input():
    codec = HuffmanCodec("aaaa")
    payload, padding = codec.encode("aaaa")
    assert codec.decode(payload, padding) == "aaaa"
    assert codec.codes["a"] == "0"


def test_compression_on_skewed_text():
    text = "a" * 900 + "b" * 90 + "c" * 10
    codec = HuffmanCodec(text)
    payload, _ = codec.encode(text)
    assert len(payload) < len(text.encode("utf-8")) / 4


def test_near_uniform_text_gains_almost_nothing():
    text = "".join(chr(index) for index in range(1, 200))
    codec = HuffmanCodec(text)
    payload, _ = codec.encode(text)
    # every symbol appears once, so a prefix code can only reach 7 or 8 bits per symbol against the
    # 8 bits a plain byte-per-symbol encoding uses: a few percent at best, and the header is not counted
    assert len(payload) >= len(text) * 0.9


def test_errors():
    with pytest.raises(ValueError):
        HuffmanCodec("")
    codec = HuffmanCodec("abc")
    with pytest.raises(ValueError):
        codec.encode("z")
    truncated = HuffmanCodec("aaaaabbc")
    with pytest.raises(ValueError):
        truncated.decode(b"\x00", 7)            # one zero bit is half of a two-bit code
    with pytest.raises(ValueError):
        codec.decode(b"\x00", 9)
    with pytest.raises(TypeError):
        build_codes(None)
