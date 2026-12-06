import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path.cwd()
CHROME = Path.home() / 'AppData/Local/Google/Chrome/Application/chrome.exe'
SOURCE = ROOT / 'outputs/lab06/evidence'
OUTPUT = ROOT / 'outputs/lab06/report_images'
OUTPUT.mkdir(parents=True, exist_ok=True)

JOBS = [
    ('0ae96817e66f4ce8a578f832cf86f0bd-probe-01.html', '01-index.png'),
    ('ca151b65117a491ca9d1c93901c16525-four-cases.html', '02-four-cases.png'),
    ('58e61cc46919447e8b1128376930a88f-evaluation.html', '03-dev-baseline.png'),
    ('f7e31c0fe7974f7fbd31382777cc1a27-threshold-sweep.html', '04-threshold-sweep.png'),
    ('a98894ce35974b1087d754bc2536261e-evidence-selection-compare.html', '05-selection-compare.png'),
    ('a62d5dd5ff93448688b9861b0cc89566-faithfulness-two-cases.html', '06-faithfulness.png'),
    ('8b2f026c7dbd41b3a23fa693eec3c185-gate-failure-recovery.html', '07-gate-failure-recovery.png'),
    ('ed79c9dd908e4dd4bf5800c0bf336123-freeze.html', '08-freeze.png'),
    ('0b6191ce049943bfbfe152f869edaf58-evaluation.html', '09-test-metrics.png'),
    ('db48c1b45f3b4ed5a79c8325d97ac73b-test-summary.html', '10-test-details.png'),
    ('41ee76624ace4d49a831429b4e96e7c9-frozen-validation.html', '11-frozen-validation.png'),
    ('c932cbc6c46340a49f41188634bf1ad6-final.html', '12-final-identity.png'),
]

for html_name, image_name in JOBS:
    html = SOURCE / html_name
    raw_out = OUTPUT / ('raw-' + image_name)
    with tempfile.TemporaryDirectory(prefix='bdp-chrome-') as profile:
        command = [
            str(CHROME),
            '--headless=new',
            '--disable-gpu',
            '--hide-scrollbars',
            '--force-device-scale-factor=1',
            '--window-size=1200,6000',
            f'--user-data-dir={profile}',
            f'--screenshot={raw_out}',
            html.as_uri(),
        ]
        result = subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120
        )
    if result.returncode != 0 or not raw_out.is_file():
        raise SystemExit(f'screenshot failed: {image_name}')
    image = Image.open(raw_out).convert('RGB')
    width, height = image.size
    background = image.getpixel((width - 10, height - 10))
    difference = ImageChops.difference(image, Image.new('RGB', image.size, background))
    bbox = difference.convert('L').point(lambda value: 255 if value > 4 else 0).getbbox()
    if bbox is None:
        raise SystemExit(f'empty screenshot: {image_name}')
    bottom = min(height, bbox[3] + 24)
    image.crop((0, 0, width, bottom)).save(OUTPUT / image_name)
    raw_out.unlink()
    print(image_name, (width, bottom))
