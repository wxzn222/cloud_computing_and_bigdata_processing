import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path.cwd()
CHROME = Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"
SOURCE = ROOT / "outputs/lab05/evidence"
OUTPUT = ROOT / "submissions/lab05/evidence/截图"
OUTPUT.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("2655e5023cf94779b1801c857e60218d-probe-01.html", "01-environment.png"),
    ("fb67ae828717478aa36695f9b3d8e4db-probe-02.html", "02-version-selection.png"),
    ("de8f19532f4d4f11a57e7cadec1908bf-index-summary.html", "03-index-summary.png"),
    ("078c99ca1cac41daaaec7f47072a458c-probe-03.html", "04-chunk-offsets.png"),
    ("b178e32fa7214e26bda24707ad4af6dd-probe-06.html", "05-permission-baseline.png"),
    ("8d1b6c5325a64073847b3a3938dc64d8-probe-block-01-recovered.html", "06-fail-closed.png"),
    ("f503457c493e4ae99ddcee0f7afb1333-query-success.html", "07-query-success.png"),
    ("b4ed1326e6c843028a7a17a11e84f617-query-failure-synonym.html", "08-query-synonym-failure.png"),
    ("21640778c27f485cb61311936e3c957b-stale-index-failure-recovered.html", "09-stale-index-recovery.png"),
    ("f3dae33580a34426b44a24b4e4493cb5-final.html", "10-final-identity.png"),
]

for html_name, image_name in JOBS:
    html = SOURCE / html_name
    raw_out = OUTPUT / ("raw-" + image_name)
    with tempfile.TemporaryDirectory(prefix="bdp-chrome-") as profile:
        command = [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1200,4000",
            f"--user-data-dir={profile}",
            f"--screenshot={raw_out}",
            html.as_uri(),
        ]
        result = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90
        )
    if result.returncode != 0 or not raw_out.is_file():
        raise SystemExit(f"screenshot failed: {image_name}")
    image = Image.open(raw_out).convert("RGB")
    width, height = image.size
    background = image.getpixel((width - 10, height - 10))
    difference = ImageChops.difference(image, Image.new("RGB", image.size, background))
    bbox = difference.convert("L").point(lambda value: 255 if value > 4 else 0).getbbox()
    if bbox is None:
        raise SystemExit(f"empty screenshot: {image_name}")
    bottom = min(height, bbox[3] + 24)
    image.crop((0, 0, width, bottom)).save(OUTPUT / image_name)
    raw_out.unlink()
    print(image_name, (width, bottom))
