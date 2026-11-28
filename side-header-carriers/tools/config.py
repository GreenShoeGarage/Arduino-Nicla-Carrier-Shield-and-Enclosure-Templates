"""Model metadata and output locations for the keyed two-layer side-header carriers."""
from pathlib import Path
import argparse

COLLECTION=Path(__file__).resolve().parents[1]
R=COLLECTION.parent
models={
    'sense-me': ('Sense ME','ABX00050',3),
    'voice': ('Voice','ABX00061',5),
    'sense-env': ('Sense Env','ABX00089',6),
}
parser=argparse.ArgumentParser()
parser.add_argument('model',choices=models)
model=parser.parse_args().model
display,sku,key=models[model]
stem=display.replace(' ','-')
name=stem+'-Side-Headers'
S=COLLECTION/model
for folder in ('hardware','docs','verification','downloads','mechanical'):
    (S/folder).mkdir(exist_ok=True,parents=True)
