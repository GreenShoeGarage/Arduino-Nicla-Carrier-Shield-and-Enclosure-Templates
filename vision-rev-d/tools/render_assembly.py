"""Regenerate the seated and exploded Rev D figures from the family STEP exports."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tools'))
from render_module_sockets import build

if __name__ == '__main__':
    build('vision', 'D')
