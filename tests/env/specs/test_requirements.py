# Copyright (C) 2012 Anaconda, Inc
# SPDX-License-Identifier: BSD-3-Clause
from codecs import BOM_UTF8, BOM_UTF16_BE, BOM_UTF16_LE
from pathlib import Path

import pytest

from conda.env.specs.requirements import RequirementsSpec
from conda.exceptions import CondaValueError, PluginError
from conda.models.environment import Environment
from conda.models.match_spec import MatchSpec

from .. import support_file


def test_no_environment_file():
    spec = RequirementsSpec(filename="not-a-file")
    with pytest.raises(CondaValueError):
        spec.can_handle()


def test_no_name():
    spec = RequirementsSpec(filename=support_file("requirements.txt"))
    assert spec.can_handle()


def test_req_file_and_name():
    spec = RequirementsSpec(filename=support_file("requirements.txt"))
    assert spec.can_handle()


def test_can_not_handle_explicit():
    spec = RequirementsSpec(filename=support_file("explicit.txt"))
    with pytest.raises(PluginError):
        spec.can_handle()


def test_environment():
    spec = RequirementsSpec(filename=support_file("requirements.txt"))
    assert isinstance(spec.env, Environment)
    assert spec.env.requested_packages[0].name == "conda-package-handling"


@pytest.mark.parametrize(
    "bom,encoding",
    [
        (BOM_UTF8, "utf-8"),
        (BOM_UTF16_LE, "utf-16-le"),
        (BOM_UTF16_BE, "utf-16-be"),
    ],
)
def test_byte_order_mark(tmp_path: Path, bom: bytes, encoding: str):
    path = tmp_path / "requirements.txt"
    path.write_bytes(bom + "# comment\r\nzlib=1.3.1\r\n".encode(encoding))
    spec = RequirementsSpec(filename=str(path))
    assert spec.can_handle()
    assert spec.env.requested_packages == [MatchSpec("zlib=1.3.1")]
