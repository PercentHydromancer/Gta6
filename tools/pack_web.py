"""Pack the offline HD edition after running tools/build.py."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
folder=root/'build/HD'
with ZipFile(root/'NorthCape-HD.zip','w',compression=ZIP_DEFLATED) as archive:
 for file in [folder/'index.html',*sorted((folder/'hd').glob('*.js'))]:
  archive.write(file,file.relative_to(folder))
