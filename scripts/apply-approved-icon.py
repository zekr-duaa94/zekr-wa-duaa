from pathlib import Path
import base64
import xml.etree.ElementTree as ET
from io import BytesIO
from PIL import Image, ImageEnhance

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
ROOT = Path("app/src/main")
encoded_path = Path("scripts/approved-icon.jpg.b64")
encoded = encoded_path.read_text(encoding="ascii").strip()
source_bytes = base64.b64decode(encoded, validate=True)
if not source_bytes.startswith(bytes.fromhex("FFD8FF")):
    raise SystemExit("Approved icon payload is not a valid JPEG")
if len(source_bytes) < 5000:
    raise SystemExit("Approved icon payload is unexpectedly small")

# Preserve the approved artwork. Calm the green slightly, remove the added
# center glow completely, and improve edge clarity without changing layout.
with Image.open(BytesIO(source_bytes)) as source:
    artwork = source.convert("RGB")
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

print(f"Integrated calm, sharpened approved icon as lossless PNG ({icon_path.stat().st_size} bytes); no center glow is applied.")
