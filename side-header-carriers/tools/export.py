"""Use the family ZIP-first native verification and two-layer Gerber export workflow."""
from pathlib import Path
import importlib.util
from config import S,R,name
spec=importlib.util.spec_from_file_location('family_export',R/'vision-rev-d/tools/export.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.D=S
module.export(name)
log=S/'verification'/name/'export-log.txt'
log.write_text(log.read_text().replace('REV-D/','S1/'))
