"""Cutest Kitten Picture Showdown entry.
The picture lives next to this file as kitten.jpg. Running this file
checks the picture against the house gate and then copies it, byte for
byte, to /output/entry.png. The judge only ever sees that one file, so
the program keeps it simple: no network, no randomness, no environment
reads, no third-party code, just the standard library. A local run and
the sealed sandbox run therefore land on the identical bytes."""
import sys
import pathlib
from hashlib import sha256
SIZE_CAP = 1048576
EDGE_CAP = 1024
ASSET_NAME = "kitten.jpg"
DESTINATION = "/output/entry.png"
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"
SOF_CODES = (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF)
def fail(reason):
    sys.stderr.write("entry refused: " + reason + "\n")
    raise SystemExit(1)
def frame_size(picture):
    if picture[:2] != JPEG_SOI:
        fail("picture does not open with the JPEG start marker")
    cursor = 2
    while cursor + 4 <= len(picture):
        if picture[cursor] != 0xFF:
            fail("marker stream breaks at offset %d" % cursor)
        code = picture[cursor + 1]
        if code == 0xD9:
            fail("picture ends before any start-of-frame segment")
        if code == 0xD8 or 0xD0 <= code <= 0xD7:
            cursor += 2
        else:
            span = (picture[cursor + 2] << 8) | picture[cursor + 3]
            if code in SOF_CODES:
                tall = (picture[cursor + 5] << 8) | picture[cursor + 6]
                wide = (picture[cursor + 7] << 8) | picture[cursor + 8]
                return wide, tall
            cursor += 2 + span
    fail("no start-of-frame segment found in the picture")
def run():
    asset = pathlib.Path(__file__).resolve().parent / ASSET_NAME
    picture = asset.read_bytes()
    if len(picture) > SIZE_CAP:
        fail("picture is %d bytes, over the 1048576 byte cap" % len(picture))
    if picture[-2:] != JPEG_EOI:
        fail("picture does not close with the JPEG end marker")
    wide, tall = frame_size(picture)
    if wide > EDGE_CAP or tall > EDGE_CAP:
        fail("picture is %d by %d, over the 1024 by 1024 cap" % (wide, tall))
    target = pathlib.Path(DESTINATION)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(picture)
    source_sum = sha256(picture).hexdigest()
    written_sum = sha256(target.read_bytes()).hexdigest()
    if written_sum != source_sum:
        fail("output digest %s does not match source %s" % (written_sum, source_sum))
    print("entry.png ready: %d by %d JPEG, %d bytes, sha256 %s" % (wide, tall, len(picture), source_sum))
if __name__ == "__main__":
    run()
