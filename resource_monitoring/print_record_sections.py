"""Print the catalog record sections in reading order, one labeled sheet per page.

Keep the linework at its original pixel dimensions. An indexed PNG can be
embedded directly in PDF with its compressed scanlines and color table.
"""

from io import BytesIO
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    ArrayObject,
    ByteStringObject,
    DecodedStreamObject,
    DictionaryObject,
    EncodedStreamObject,
    NameObject as Name,
    NumberObject as Number,
)


def png_stream(path):
    """Keep sixteen colors for the printed linework, including the colored headings."""
    with Image.open(path) as image:
        if image.mode != "P":
            image = image.convert("RGB").quantize(colors=256)
        # Choose the palette on a thumbnail. Keep every pixel of the original traces.
        sample = image.copy()
        sample.thumbnail((240, 240), Image.Resampling.NEAREST)
        palette = sample.convert("RGB").quantize(16).getpalette()[:48]
        colors = [palette[i : i + 3] for i in range(0, len(palette), 3)]
        original = image.getpalette()
        mapping = []
        for i in range(0, len(original), 3):
            rgb = original[i : i + 3]
            mapping.append(
                min(
                    range(len(colors)),
                    key=lambda j: sum((a - b) ** 2 for a, b in zip(rgb, colors[j])),
                )
            )
        palette_image = image.point((mapping + [0] * 256)[:256])
        palette_image.putpalette(palette)
        raw = BytesIO()
        palette_image.save(raw, format="PNG", bits=4, compress_level=9)
    stream = BytesIO(raw.getvalue()[8:])
    data = bytearray()
    while header := stream.read(8):
        length, kind = struct.unpack(">I4s", header)
        part = stream.read(length)
        stream.read(4)
        if kind == b"IHDR":
            width, height, bits, color, _, _, interlace = struct.unpack(
                ">IIBBBBB", part
            )
            if bits != 4 or color != 3 or interlace:
                raise ValueError(f"Unexpected indexed PNG header in {path}")
        elif kind == b"PLTE":
            palette = part
        elif kind == b"IDAT":
            data.extend(part)
    obj = EncodedStreamObject()
    obj._data = bytes(data)
    obj.update(
        {
            Name("/Type"): Name("/XObject"),
            Name("/Subtype"): Name("/Image"),
            Name("/Width"): Number(width),
            Name("/Height"): Number(height),
            Name("/BitsPerComponent"): Number(bits),
            Name("/Filter"): Name("/FlateDecode"),
            Name("/ColorSpace"): ArrayObject(
                [
                    Name("/Indexed"),
                    Name("/DeviceRGB"),
                    Number(len(palette) // 3 - 1),
                    ByteStringObject(palette),
                ]
            ),
            Name("/DecodeParms"): DictionaryObject(
                {
                    Name("/Predictor"): Number(15),
                    Name("/Colors"): Number(1),
                    Name("/BitsPerComponent"): Number(bits),
                    Name("/Columns"): Number(width),
                }
            ),
        }
    )
    return obj, width, height


def print_sections(markdown, source, dest, covers):
    """Print the first-P record sections and the four-window trials in separate volumes."""
    volumes = {part: PdfWriter() for part in covers}
    for part, cover in covers.items():
        volumes[part].append(PdfReader(BytesIO(cover)))
    headings = {}
    for line in markdown.splitlines():
        if line.startswith("## "):
            headings = {part: line[3:] for part in volumes}
        match = re.match(r"!\[.*?\]\(([^)]+\.png)\)", line)
        if not match:
            continue
        path = (source.parent / match[1]).resolve()
        if not path.is_relative_to(source.parent.parent.resolve()):
            raise ValueError(f"Record section is outside the public validation pages: {match[1]}")
        part = "windows" if path.name.endswith("_windows.png") else "overview"
        writer = volumes[part]
        image, nx, ny = png_stream(path)
        width, height = (792, 612) if nx >= ny else (612, 792)
        page = writer.add_blank_page(width=width, height=height)
        section = headings.pop(part, None)
        if section:
            writer.add_outline_item(section, len(writer.pages) - 1)
        page[Name("/Resources")] = DictionaryObject(
            {
                Name("/XObject"): DictionaryObject(
                    {Name("/Sheet"): writer._add_object(image)}
                )
            }
        )
        scale = min((width - 32) / nx, (height - 32) / ny)
        w, h = nx * scale, ny * scale
        contents = DecodedStreamObject()
        contents.set_data(
            f"q {w:.3f} 0 0 {h:.3f} {(width - w) / 2:.3f} {(height - h) / 2:.3f} cm /Sheet Do Q\n".encode()
        )
        page[Name("/Contents")] = writer._add_object(contents)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        targets = {"overview": dest, "windows": dest.with_name("window-trials.pdf")}
        for part, target in targets.items():
            path = Path(tmp) / target.name
            volumes[part].write(path)
            path.chmod(0o644)
        for target in targets.values():
            (Path(tmp) / target.name).replace(target)
