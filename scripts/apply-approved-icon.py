from pathlib import Path
import base64
import xml.etree.ElementTree as ET
from io import BytesIO
from PIL import Image, ImageEnhance

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ROOT = Path("app/src/main")
encoded_path = Path("scripts/approved-icon.jpg.b64")
encoded = encoded_path.read_text(encoding="ascii").strip()
encoded += "=" * (-len(encoded) % 4)
source_bytes = base64.b64decode(encoded, validate=True)
if not source_bytes.startswith(bytes.fromhex("FFD8FF")):
    raise SystemExit("Approved icon payload is not a valid JPEG")
if len(source_bytes) < 5000:
    raise SystemExit("Approved icon payload is unexpectedly small")

# Preserve the approved artwork. Calm the green slightly, remove the added
# center glow completely, and improve edge clarity without changing layout.
from PIL import ImageChops, ImageDraw
with Image.open(BytesIO(source_bytes)) as source:
    artwork = source.convert("RGB")
# Trim the white presentation margin so the launcher artwork itself is the icon.
white = Image.new("RGB", artwork.size, (255, 255, 255))
difference = ImageChops.difference(artwork, white).convert("L")
bounds = difference.point(lambda value: 255 if value > 28 else 0).getbbox()
if bounds:
    artwork = artwork.crop(bounds)
inset = max(2, round(min(artwork.size) * 0.035))
if artwork.width > inset * 2 and artwork.height > inset * 2:
    artwork = artwork.crop((inset, inset, artwork.width - inset, artwork.height - inset))
side = min(artwork.size)
left = (artwork.width - side) // 2
top = (artwork.height - side) // 2
artwork = artwork.crop((left, top, left + side, top + side)).resize((512, 512), Image.Resampling.LANCZOS)
round_mask = Image.new("L", (512, 512), 0)
ImageDraw.Draw(round_mask).rounded_rectangle((0, 0, 511, 511), radius=92, fill=255)
launcher = Image.new("RGBA", (512, 512), (13, 55, 30, 0))
launcher.paste(artwork.convert("RGBA"), (0, 0), mask=round_mask)
artwork = launcher
artwork = ImageEnhance.Color(artwork).enhance(0.90)
artwork = ImageEnhance.Contrast(artwork).enhance(1.035)
artwork = ImageEnhance.Brightness(artwork).enhance(0.995)
artwork = ImageEnhance.Sharpness(artwork).enhance(1.35)

resource_dir = ROOT / "res" / "drawable-nodpi"
resource_dir.mkdir(parents=True, exist_ok=True)
icon_path = resource_dir / "dhikr_app_icon.png"
artwork.save(icon_path, format="PNG", optimize=True)
old_jpg = resource_dir / "dhikr_app_icon.jpg"
if old_jpg.exists():
    old_jpg.unlink()

# Compose the agreed full-screen emerald/gold splash artwork around the approved icon.
from PIL import ImageDraw, ImageFont
splash = Image.new("RGB", (720, 1600), "#173D2B")
draw = ImageDraw.Draw(splash)
# soft green center glow
for radius in range(520, 0, -8):
    alpha = 1 - radius / 520
    color = (int(23 + 10*alpha), int(61 + 27*alpha), int(43 + 12*alpha))
    draw.ellipse((360-radius, 650-radius, 360+radius, 650+radius), fill=color)
# ornate mihrab outline
draw.arc((55, 110, 665, 1420), 180, 360, fill="#D8B56B", width=5)
draw.line((55, 760, 55, 1390), fill="#D8B56B", width=3)
draw.line((665, 760, 665, 1390), fill="#D8B56B", width=3)
# small hanging lanterns
def lantern(cx, top):
    draw.line((cx, top-55, cx, top), fill="#D8B56B", width=3)
    draw.polygon([(cx-22,top),(cx+22,top),(cx+16,top+48),(cx-16,top+48)], fill="#C99D48", outline="#F4D99A")
    draw.rectangle((cx-11,top+9,cx+11,top+39), fill="#F4D99A")
    draw.polygon([(cx-16,top+48),(cx+16,top+48),(cx,top+63)], fill="#C99D48")
lantern(118, 285); lantern(602, 285)
try:
    title_font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf", 76)
    subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf", 40)
except OSError:
    title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 66)
    subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
draw.text((360, 205), "ذِكْر وَدُعَاء", font=title_font, fill="#F4D99A", anchor="mm", direction="rtl", language="ar", stroke_width=1, stroke_fill="#9C783A")
# center the icon without its outer white presentation background
splash_icon = Image.open(icon_path).convert("RGBA")
splash_icon = splash_icon.resize((475, 475), Image.Resampling.LANCZOS)
splash.paste(splash_icon, ((720-splash_icon.width)//2, 475), splash_icon.getchannel("A"))
draw = ImageDraw.Draw(splash)
draw.line((170, 1125, 550, 1125), fill="#D8B56B", width=2)
draw.text((360, 1220), "رَفِيقُكَ الْيَوْمِيُّ", font=subtitle_font, fill="#F4D99A", anchor="mm", direction="rtl", language="ar")
draw.text((360, 1285), "في الذكر والدعاء", font=subtitle_font, fill="#F4D99A", anchor="mm", direction="rtl", language="ar")
# fine gold foot ornaments
draw.arc((90, 1330, 630, 1570), 190, 350, fill="#D8B56B", width=3)
splash_path = ROOT / "res" / "drawable-nodpi" / "dhikr_splash.png"
splash.save(splash_path, format="PNG", optimize=True)

drawable_dir = ROOT / "res" / "drawable"
drawable_dir.mkdir(parents=True, exist_ok=True)
(drawable_dir / "dhikr_splash_background.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item><bitmap android:src="@drawable/dhikr_splash" android:gravity="fill" /></item>
</layer-list>
""", encoding="utf-8")

manifest_path = ROOT / "AndroidManifest.xml"
tree = ET.parse(manifest_path)
app = tree.getroot().find("application")
if app is None:
    raise SystemExit("Android manifest has no application element")
ns = "{http://schemas.android.com/apk/res/android}"
app.set(ns + "icon", "@drawable/dhikr_app_icon")
app.set(ns + "roundIcon", "@drawable/dhikr_app_icon")
app.set(ns + "label", "ذِكْر وَدُعَاء")
tree.write(manifest_path, encoding="utf-8", xml_declaration=True)

styles_path = ROOT / "res" / "values" / "styles.xml"
styles_tree = ET.parse(styles_path)
style = styles_tree.getroot().find("./style[@name='AppTheme']")
if style is None:
    raise SystemExit("AppTheme not found")
existing = next((x for x in style.findall("item") if x.get("name") == "android:windowBackground"), None)
if existing is None:
    existing = ET.SubElement(style, "item", {"name": "android:windowBackground"})
existing.text = "@drawable/dhikr_splash_background"
styles_tree.write(styles_path, encoding="utf-8", xml_declaration=True)

print(f"Integrated calm, sharpened approved icon as lossless PNG ({icon_path.stat().st_size} bytes); no center glow is applied.")
