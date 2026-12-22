"""Encode three kinds of text and compare the sizes with plain UTF-8."""
from huffman import HuffmanCodec

samples = {
    "english text": (
        "the quick brown fox jumps over the lazy dog. the dog sleeps. the fox runs. "
        "a fox and a dog are in the yard, and the yard is quiet."
    ),
    "skewed synthetic": "a" * 800 + "b" * 150 + "c" * 40 + "d" * 10,
    "wide alphabet": "".join(chr(0x4E00 + index) for index in range(300)),
}

for name, text in samples.items():
    codec = HuffmanCodec(text)
    payload, padding = codec.encode(text)
    raw = len(text.encode("utf-8"))
    bits = codec.compressed_bits(text)
    print(f"{name}: {len(text)} characters")
    print(f"  utf-8:            {raw:5d} bytes")
    print(f"  huffman payload:  {len(payload):5d} bytes ({padding} padding bits)")
    print(f"  bits per symbol:  {bits / len(text):5.2f} against 8.00 fixed width")
    print(f"  ratio:            {raw / len(payload):5.2f}x")
    assert codec.decode(payload, padding) == text
    print()

codec = HuffmanCodec(samples["english text"])
lengths = sorted(codec.codes.items(), key=lambda item: len(item[1]))
print("shortest and longest codes in the english sample:")
for symbol, code in lengths[:3] + lengths[-3:]:
    shown = repr(symbol)
    print(f"  {shown:6} {code:14} {len(code)} bits")
