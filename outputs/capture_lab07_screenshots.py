import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path.cwd()
CHROME = Path.home() / 'AppData/Local/Google/Chrome/Application/chrome.exe'
SOURCE = ROOT / 'outputs/lab07/evidence'
OUTPUT = ROOT / 'outputs/lab07/report_images'
OUTPUT.mkdir(parents=True, exist_ok=True)

JOBS = [
    ('c4cc0ffb7ff940b38434ab19d9aaf368-start.html', '01-start.png'),
    ('52111a87f1eb49f89215e6c460cf583b-probe-01.html', '02-index.png'),
    ('be8ef344c1284e9180ae023f19078e29-health-715683642271.html', '03-health.png'),
    ('661c542ed92743b3a267d36796901d0e-ask-cc49cb91bc58.html', '04-quota-first.png'),
    ('661c542ed92743b3a267d36796901d0e-ask-1273a7d0afbc.html', '05-quota-cache.png'),
    ('661c542ed92743b3a267d36796901d0e-ask-54d805fc442e.html', '06-maintenance-public.png'),
    ('661c542ed92743b3a267d36796901d0e-ask-9a22d351ea78.html', '07-maintenance-internal.png'),
    ('661c542ed92743b3a267d36796901d0e-stats-e8e684880e60.html', '08-stats.png'),
    ('bfe1d15468ce4f21a2693385d03b1c6a-stats-consistency.html', '09-stats-consistency.png'),
    ('1f5eb6ea06b44ace9407b07dc0a104b8-probe-02.html', '10-cache-key.png'),
    ('e209c936669049b8b70f7185a4d22fbe-cache-capacity.html', '11-cache-capacity.png'),
    ('661c542ed92743b3a267d36796901d0e-ask-31d125373449.html', '12-whitelist-positive.png'),
    ('661c542ed92743b3a267d36796901d0e-ask-208d47f1f458.html', '13-whitelist-negative.png'),
    ('661c542ed92743b3a267d36796901d0e-invalid_request-eace3983879a.html', '14-invalid-role.png'),
    ('121a2e13df96419f81035fbaf57a24c8-http_benchmark.html', '15-benchmark.png'),
    ('be8ef344c1284e9180ae023f19078e29-metrics-9445260b2b59.html', '16-metrics.png'),
    ('eab2cf29c9764285b50686c9f20efaf2-deployment-status.html', '17-deployment.png'),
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
            '--window-size=1200,7000',
            f'--user-data-dir={profile}',
            f'--screenshot={raw_out}',
            html.as_uri(),
        ]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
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
