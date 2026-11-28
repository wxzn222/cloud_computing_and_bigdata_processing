from pathlib import Path
import zipfile


root = Path.cwd()
source = root / 'submissions/lab05'
target = root / 'submissions/实验05_2410311411_何嘉欣.zip'
top = '实验05_2410311411_何嘉欣'

if target.exists():
    target.unlink()

with zipfile.ZipFile(target, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for path in sorted(source.rglob('*')):
        if path.is_file():
            relative = path.relative_to(source).as_posix()
            archive.write(path, f'{top}/{relative}')

with zipfile.ZipFile(target, 'r') as archive:
    names = archive.namelist()
    top_levels = sorted({name.split('/', 1)[0] for name in names if name})
    bad_paths = [name for name in names if name.startswith('/') or '..' in Path(name).parts or '\\' in name]
    print('zip', target)
    print('files', len(names))
    print('top_levels', top_levels)
    print('bad_paths', bad_paths)
    print('testzip', archive.testzip())
    print('screenshots', sum(name.lower().endswith('.png') for name in names))
    print('run_json', sum(name.endswith('.json') and '/evidence/运行记录/' in name for name in names))
    print('run_html', sum(name.endswith('.html') and '/evidence/运行记录/' in name for name in names))
