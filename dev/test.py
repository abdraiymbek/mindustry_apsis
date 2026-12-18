"""Run the engine tests or rebuild the campaign maps in disposable game profiles."""
import argparse
import os
from pathlib import Path
from shutil import copyfile
from subprocess import run
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('jar', type=Path, help='Mindustry v160.8 server-release.jar or desktop Mindustry.jar')
parser.add_argument('--maps', action='store_true', help='Rebuild MSAV maps from Terrain.java before testing')
parser.add_argument('--client', action='store_true', help='Use the desktop JAR and test rendering')
args = parser.parse_args()
jar = args.jar.resolve(strict=True)
if args.client and args.maps:
    parser.error('Map generation requires the server JAR')
build = root / '.build'
build.mkdir(exist_ok=True)

def invoke(main, package, *extra):
    with TemporaryDirectory(dir=build) as folder:
        cwd = Path(folder)
        profile = cwd / 'config'
        (profile / 'mods').mkdir(parents=True)
        copyfile(package, profile / 'mods' / 'Apsis.zip')
        source = root / 'dev' / (main + '.java')
        run(['javac', '-encoding', 'UTF-8', '-cp', jar, '-d', cwd, source], cwd=cwd, check=True)
        flags = ['-XstartOnFirstThread'] if args.client and sys.platform == 'darwin' else []
        run(['java', *flags, f'-Dmindustry.data.dir={profile}', '-cp', str(cwd) + os.pathsep + str(jar),
             main, *extra], cwd=cwd, timeout=120, check=True)
        if args.client:
            for name in ['globe.png', 'tree.png', 'start.png']:
                copyfile(cwd/name, build/name)

if args.maps:
    run([sys.executable, 'dev/pack.py', '--seed'], cwd=root, check=True)
    invoke('Terrain', build/'seed.zip', root)
    run([sys.executable, 'dev/pack.py'], cwd=root, check=True)
invoke('ClientCheck' if args.client else 'CampaignCheck', root/'dist/Apsis.zip')
