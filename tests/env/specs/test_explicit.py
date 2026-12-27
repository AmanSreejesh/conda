# Copyright (C) 2012 Anaconda, Inc
# SPDX-License-Identifier: BSD-3-Clause
from codecs import BOM_UTF8, BOM_UTF16_BE, BOM_UTF16_LE
from pathlib import Path

import pytest

from conda.env.specs.explicit import ExplicitSpec
from conda.exceptions import CondaValueError, PluginError
from conda.models.environment import Environment

from .. import support_file


def test_no_environment_file():
    spec = ExplicitSpec()
    with pytest.raises(CondaValueError):
        spec.can_handle()


def test_can_handle_explicit():
    spec = ExplicitSpec(filename=support_file("explicit.txt"))
    assert spec.can_handle()


def test_can_not_handle_requirements_txt():
    spec = ExplicitSpec(filename=support_file("requirements.txt"))
    with pytest.raises(PluginError):
        spec.can_handle()


def test_environment():
    spec = ExplicitSpec(filename=support_file("explicit.txt"))
    assert isinstance(spec.env, Environment)
    assert len(spec.env.explicit_packages) > 0
    assert "ca-certificates" in [pkg.name for pkg in spec.env.explicit_packages]


@pytest.mark.parametrize(
    "bom,encoding",
    [
        (BOM_UTF8, "utf-8"),
        (BOM_UTF16_LE, "utf-16-le"),
        (BOM_UTF16_BE, "utf-16-be"),
    ],
)
def test_byte_order_mark(tmp_path: Path, bom: bytes, encoding: str):
    source = support_file("explicit.txt")
    path = tmp_path / "explicit.txt"
    path.write_bytes(bom + Path(source).read_text().encode(encoding))
    spec = ExplicitSpec(filename=str(path))
    assert spec.can_handle()
    assert spec.env.explicit_packages == ExplicitSpec(source).env.explicit_packages
