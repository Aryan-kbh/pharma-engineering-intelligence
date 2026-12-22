import json
from pathlib import Path
import pytest
from pei.generate import generate
from pei.validate import validate
from pei.pipeline import write_raw,process
ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture(scope="session")
def config(): return json.loads((ROOT/"config/default.json").read_text())
@pytest.fixture(scope="session")
def raw(config): return generate(config)
@pytest.fixture(scope="session")
def validated(raw,config): return validate(raw,config)
@pytest.fixture(scope="session")
def output(tmp_path_factory,config):
    dest=tmp_path_factory.mktemp("pipeline")
    write_raw(config,dest)
    result=process(config,dest)
    return dest,result
