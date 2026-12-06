"""Recomprime en JPEG las imágenes grandes (renders, portadas) de un PDF de planos; el dibujo vectorial no se toca."""
import sys, io
import pikepdf
from pikepdf import Name, PdfImage
from PIL import Image


def shrink(src, dst, min_bytes=150_000, quality=86):
    pdf = pikepdf.open(src)
    seen, n, before, after = set(), 0, 0, 0
    for page in pdf.pages:
        for name, img in page.images.items():  # noqa
            key = img.objgen
            if key in seen:
                continue
            seen.add(key)
            raw = len(img.read_raw_bytes())
            if raw < min_bytes or img.get("/Filter") == Name.DCTDecode or img.get("/BitsPerComponent") != 8:
                continue
            pil = PdfImage(img).as_pil_image()
            if pil.mode not in ("RGB", "L"):
                pil = pil.convert("RGB")
            buf = io.BytesIO()
            pil.save(buf, "JPEG", quality=quality, optimize=True, subsampling=0)
            data = buf.getvalue()
            if len(data) >= raw:
                continue
            img.write(data, filter=Name.DCTDecode)
            img.ColorSpace = Name.DeviceRGB if pil.mode == "RGB" else Name.DeviceGray
            if "/DecodeParms" in img:
                del img["/DecodeParms"]
            n += 1; before += raw; after += len(data)
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print(f"{dst}: {n} imágenes, {before / 1e6:.1f} MB → {after / 1e6:.1f} MB")


if __name__ == "__main__":
    shrink(sys.argv[1], sys.argv[2])
