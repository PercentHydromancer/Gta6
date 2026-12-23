"""Rebuild the unsigned iOS package from the compact binary and local CC0 assets."""
from pathlib import Path
from zipfile import ZipFile
from subprocess import run
from sys import executable
root=Path(__file__).resolve().parents[1]
run([executable,'tools/build.py'],cwd=root,check=True)
with ZipFile(root/'downloads/NorthCape-11.ipa') as mini:
 (root/'build/NorthCape').write_bytes(mini.read('Payload/NorthCape.app/NorthCape'))
run([executable,'tools/package.py'],cwd=root,check=True)
