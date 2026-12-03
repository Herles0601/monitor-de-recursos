import pytest

from config import load_config


def write_config(tmp_path, contents):
    path = tmp_path / "config.json"
    path.write_text(contents, encoding="utf-8")
    return path


def test_load_config(tmp_path):
    path = write_config(tmp_path, '{"mem_max": 90, "cpu_max": 80}')
    assert load_config(path) == {"mem_max": 90, "cpu_max": 80}


@pytest.mark.parametrize("invalid", ["true", "-1", "101", "null", '"80"'])
def test_invalid_threshold(tmp_path, invalid):
    path = write_config(tmp_path, '{"mem_max": 90, "cpu_max": ' + invalid + "}")
    with pytest.raises(ValueError, match="cpu_max"):
        load_config(path)


@pytest.mark.parametrize("missing", ["cpu_max", "mem_max"])
def test_missing_threshold(tmp_path, missing):
    values = {"cpu_max": 80, "mem_max": 90}
    del values[missing]
    path = write_config(tmp_path, str(values).replace("'", '"'))
    with pytest.raises(ValueError, match=rf"requerido: {missing}"):
        load_config(path)


@pytest.mark.parametrize("contents", ["[]", "null", '"configuración"'])
def test_config_must_be_an_object(tmp_path, contents):
    path = write_config(tmp_path, contents)
    with pytest.raises(TypeError, match="objeto JSON"):
        load_config(path)
