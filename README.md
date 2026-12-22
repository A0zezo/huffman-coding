# huffman-coding

Huffman coding from scratch: build a tree from symbol frequencies, assign prefix-free codes, pack the bits into bytes, and decode them back. The demo measures what it buys on three very different texts, including one where it loses to a plain 8-bit code.

## Layout

```
huffman/codec.py       HuffmanCodec, build_codes
tests/test_codec.py    8 tests
demo.py                the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
english text: 130 characters
  utf-8:              130 bytes
  huffman payload:     70 bytes (6 padding bits)
  bits per symbol:   4.26 against 8.00 fixed width
  ratio:             1.86x

skewed synthetic: 1000 characters
  utf-8:             1000 bytes
  huffman payload:    157 bytes (6 padding bits)
  bits per symbol:   1.25 against 8.00 fixed width
  ratio:             6.37x

wide alphabet: 300 characters
  utf-8:              900 bytes
  huffman payload:    311 bytes (0 padding bits)
  bits per symbol:   8.29 against 8.00 fixed width
  ratio:             2.89x

shortest and longest codes in the english sample:
  ' '    01             2 bits
  'd'    0001           4 bits
  't'    0010           4 bits
  'm'    1100001        7 bits
  'v'    1100010        7 bits
  'w'    1100011        7 bits
```

`python -m pytest -q`:

```
........                                                                 [100%]
8 passed in 0.01s
```

## What the numbers say

- English prose, 130 characters: 70 bytes against 130 in UTF-8, 1.86x, at 4.26 bits per symbol.
- Skewed synthetic text (800 a's, 150 b's, 40 c's, 10 d's): 157 bytes against 1000, 6.37x, at 1.25 bits per symbol.
- A wide alphabet of 300 distinct CJK characters: 311 bytes against 900 in UTF-8, which looks like a win until you notice 8.29 bits per symbol. With more than 256 symbols a byte-per-symbol code cannot represent it, so Huffman needs 9 bits and the gain is only over UTF-8's 3 bytes.
- Code lengths follow frequency: the space gets 2 bits, rare letters 7.
- Every round trip in the demo is asserted, not just printed.

## Limits

- The tree is not stored in the payload. A real compressor has to transmit or rebuild it, which costs a header the sizes here do not include.
- The code is static and built from the whole text, so this cannot stream: you need all of it before the first bit.
- Nothing adapts. Adaptive Huffman or arithmetic coding beats this on changing distributions.
- Near-uniform alphabets gain almost nothing, which the test suite checks rather than hides.
- Decoding needs the exact same tree; there is no self-describing format and no error correction, so a corrupted byte usually decodes to wrong text rather than failing.
