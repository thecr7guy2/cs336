# Assignment 1: Deliverables

## unicode1: Understanding Unicode

**(a) What Unicode character does `chr(0)` return?**
It returns `'\x00'`, the null character.

**(b) How does its string representation (`__repr__()`) differ from its printed representation?**
`__repr__()` does extra work to show a visible label for the character, `'\x00'`, while `print` doesn't, so nothing appears.

**(c) What happens when this character occurs in text?**
It doesn't appear when printed, but it is still in the string and still counted: `len("this is a test" + chr(0) + "string")` is 21, while `len("this is a teststring")` is 20.

## unicode2: Unicode Encodings

**(a) Why prefer training our tokenizer on UTF-8 bytes, rather than UTF-16 or UTF-32?**
Most of our training text is English, and UTF-8 represents it most concisely, with 1 byte per character. UTF-16 and UTF-32 use extra bytes that are just zeros: `"hello"` takes 5 bytes in UTF-8, 10 in UTF-16 and 20 in UTF-32 (without the byte-order marker).

**(b) Why is `decode_utf8_bytes_to_str_wrong` incorrect? Give an example input.**
Example: `"hello! こんにちは!".encode("utf-8")`

The function decodes each byte individually. That works for English, where each letter is 1 byte, but Japanese letters use more than 1 byte, so their bytes can't be decoded one at a time.

**(c) Give a two-byte sequence that does not decode to any Unicode character.**
- `0xe3 0x81`: `0xe3` needs its whole gang of 3 bytes to be decoded, and one is missing.
- `0x81 0xe3`: a UTF-8 character can't start with `0x81`, so it can't be decoded.
