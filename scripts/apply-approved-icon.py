from pathlib import Path
import base64
import xml.etree.ElementTree as ET
from io import BytesIO
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ROOT = Path("app/src/main")
encoded_path = Path("scripts/approved-icon.jpg.b64")
encoded = encoded_path.read_text(encoding="ascii").strip()
image = base64.b64decode(encoded, validate=True)
if not image.startswith(bytes.fromhex("FFD8FF")):
    raise SystemExit("Approved icon payload is not a valid JPEG")
if len(image) < 5000:
    raise SystemExit("Approved icon payload is unexpectedly small")

# Slightly lift the existing approved artwork without changing its composition or palette.
with Image.open(BytesIO(image)) as source:
    artwork = source.convert("RGB")
width, height = artwork.size
artwork = ImageEnhance.Brightness(artwork).enhance(1.025)
artwork = ImageEnhance.Contrast(artwork).enhance(1.025)
artwork = ImageEnhance.Color(artwork).enhance(1.015)
# Soft, restrained warmth behind the praying hands; deliberately not a vivid glow.
mask = Image.new("L", (width, height), 0)
draw = ImageDraw.Draw(mask)
draw.ellipse((int(width * 0.34), int(height * 0.29),
              int(width * 0.69), int(height * 0.70)), fill=42)
mask = mask.filter(ImageFilter.GaussianBlur(max(8, int(width * 0.075))))
warm = Image.new("RGB", (width, height), (248, 234, 202))
lifted = Image.blend(artwork, warm, 0.14)
artwork = Image.composite(lifted, artwork, mask)
artwork = ImageEnhance.Sharpness(artwork).enhance(1.18)
buffer = BytesIO()
artwork.save(buffer, format="JPEG", quality=92, optimize=True, progressive=True)
image = buffer.getvalue()

resource_dir = ROOT / "res" / "drawable-nodpi"
resource_dir.mkdir(parents=True, exist_ok=True)
(resource_dir / "dhikr_app_icon.jpg").write_bytes(image)

drawable_dir = ROOT / "res" / "drawable"
drawable_dir.mkdir(parents=True, exist_ok=True)
(drawable_dir / "dhikr_splash_background.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item><shape android:shape="rectangle"><solid android:color="#315B45" /></shape></item>
    <item android:width="220dp" android:height="220dp" android:gravity="center">
        <bitmap android:src="@drawable/dhikr_app_icon" android:gravity="fill" />
    </item>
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

print(f"Integrated approved icon ({len(image)} bytes), launcher icon, and green splash background.")
