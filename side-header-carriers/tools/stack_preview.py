"""Render a seated S1 bench, exploded stack and enlarged female socket faces."""
import sys
from config import R, model
sys.path.insert(0, str(R/'tools'))
from render_module_sockets import build

if __name__ == '__main__':
    build(model, 'S1')
