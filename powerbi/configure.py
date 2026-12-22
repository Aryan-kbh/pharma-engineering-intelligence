"""Bind a fresh project to the neighbouring exports before opening Desktop."""
import json
from pathlib import Path


def configure(root):
    folder = (root.parent / 'data' / 'exports').resolve()
    path = root / 'PEI.SemanticModel' / 'model.bim'
    model = json.loads(path.read_text(encoding='utf-8-sig'))
    if not all((folder / (name+'.csv')).is_file() for name in (
            'snapshot', 'calendar', 'actions', 'batches', 'defects', 'lines', 'projects',
            'dependencies', 'deviations', 'equipment', 'products', 'defect_categories',
            'owners', 'milestones')):
        raise FileNotFoundError(f'Incomplete exports at {folder}')
    param = next(e for e in model['model']['expressions'] if e['name']=='ExportFolder')
    value, marker, metadata = param['expression'].partition(' meta ')
    if not marker or not value.startswith('"') or 'IsParameterQuery=true' not in metadata:
        raise ValueError('Unexpected parameter format. Use Edit parameters in Desktop.')
    param['expression'] = '"' + str(folder).replace('#(', '#(#)(').replace('"', '""') + '"' + marker + metadata
    temp = path.with_suffix('.bim.tmp')
    temp.write_text(json.dumps(model, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    temp.replace(path)
    print(f'ExportFolder set to {folder}. Open PEI.pbip and select Refresh.')


if __name__ == '__main__':
    configure(Path(__file__).resolve().parent)
