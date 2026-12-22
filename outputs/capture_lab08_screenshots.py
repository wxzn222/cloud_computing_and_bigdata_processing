import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops


ROOT = Path.cwd()
CHROME = Path.home() / 'AppData/Local/Google/Chrome/Application/chrome.exe'
SOURCE = ROOT / 'outputs/lab08/evidence'
OUTPUT = ROOT / 'outputs/lab08/report_images'
OUTPUT.mkdir(parents=True, exist_ok=True)

JOBS = [
    ('d02111c407d24c8db92fda776c4dd4c4-start.html', '01-start.png'),
    ('2655161c999f41f3a7562fe82ee45944-release-summary-final.html', '02-release-summary.png'),
    ('1c9d9ec3f5334d4a8d7d2c09ec4685f1-lineage-compact.html', '03-lineage.png'),
    ('702533fb04284625a6c02f4c8ec0e4f4-version-failure-recovery.html', '04-version-recovery.png'),
    ('76bafc0812a047d4a5d4955afd2845c6-silver-lineage-positive.html', '05-silver-positive.png'),
    ('66877aa2b00942559110e202f3523b8e-silver-lineage-parquet-mismatch-valid.html', '06-silver-parquet-fail.png'),
    ('3c5d3b93abc643d6bfe0eb82d29e69ef-silver-lineage-latest-mismatch.html', '07-silver-latest-fail.png'),
    ('ae98227950b74515aaef4bfab6eb6506-quarantine-approved.html', '08-quarantine-approved.png'),
    ('dd4224e1694f433b9393915310c6bf70-quarantine-restored.html', '09-quarantine-restored.png'),
    ('c5c117c721154bf1be3a26419f64aec1-sqlite-replay-rollback.html', '10-sqlite-rollback.png'),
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
            '--window-size=1200,5000',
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
