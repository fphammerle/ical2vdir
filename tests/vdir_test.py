# ical2vdir - convert .ics file to vdir directory
#
# Copyright (C) 2020 Fabian Peter Hammerle <fabian@hammerle.me>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import copy
import os
import pathlib
import re
import tempfile
import unittest.mock

import icalendar.cal
import pytest

import ical2vdir


def _normalize_ical(ical: bytes) -> bytes:
    return ical.replace(b"\n", b"\r\n")


_SINGLE_EVENT_ICAL = _normalize_ical(b"""BEGIN:VEVENT
SUMMARY:party
DTSTART:20201024T100000Z
DTEND:20201026T120000Z
DTSTAMP:20200205T160640Z
UID:1qa2ws3ed4rf5tg@google.com
SEQUENCE:0
CREATED:20191231T103841Z
DESCRIPTION:
LAST-MODIFIED:20191231T103841Z
LOCATION:
STATUS:CONFIRMED
TRANSP:OPAQUE
END:VEVENT
""")

# pylint: disable=protected-access

# tmp_path fixture: https://github.com/pytest-dev/pytest/blob/5.4.3/src/_pytest/tmpdir.py#L191


def test__write_event_cleanup(tmp_path: pathlib.Path) -> None:
    event = icalendar.cal.Event.from_ical(_SINGLE_EVENT_ICAL)
    with pytest.raises(IsADirectoryError):
        ical2vdir._write_event(event, tmp_path)
    assert tmp_path.is_dir()  # did not overwrite


def test__write_event_move_failed(tmp_path: pathlib.Path) -> None:
    event = icalendar.cal.Event.from_ical(_SINGLE_EVENT_ICAL)
    output_path = tmp_path.joinpath("test.ics")
    with unittest.mock.patch("os.unlink") as unlink_mock, unittest.mock.patch(
        "shutil.move", side_effect=Exception("test")
    ), pytest.raises(Exception, match=r"^test$"):
        ical2vdir._write_event(event, output_path)
    assert not output_path.exists()
    unlink_mock.assert_called_once()  # cleanup temporary file
    unlink_args, _ = unlink_mock.call_args
    (temp_path,) = unlink_args
    assert os.path.dirname(temp_path) == os.path.dirname(tempfile.mkdtemp())


@pytest.mark.parametrize(
    ("event_ical", "expected_filename"),
    [
        (
            _SINGLE_EVENT_ICAL,
            "1qa2ws3ed4rf5tg@google.com.ics",
        ),
        (
            b"""BEGIN:VEVENT
SUMMARY:work
DTSTART;TZID=Europe/Vienna:20150924T090000
DTEND;TZID=Europe/Vienna:20150924T123000
DTSTAMP:20200205T160640Z
UID:1qa2ws3ed4rf5tg@google.com
RECURRENCE-ID;TZID=Europe/Vienna:20150924T090000
SEQUENCE:5
CREATED:20140228T212925Z
DESCRIPTION:
LAST-MODIFIED:20150908T181423Z
LOCATION:
STATUS:CONFIRMED
TRANSP:TRANSPARENT
END:VEVENT
""",
            "1qa2ws3ed4rf5tg@google.com.20150924T090000+0200.ics",
        ),
        (
            b"""BEGIN:VTODO
UID:d6c1f8fa-0dfa-4d31-a988-6e7876fe3222
CREATED:20260208T070025Z
LAST-MODIFIED:20260208T070338Z
DTSTAMP:20260208T070338Z
SUMMARY:test 1
DTSTART;VALUE=DATE:20260208
END:VTODO
""",
            "d6c1f8fa-0dfa-4d31-a988-6e7876fe3222.ics",
        ),
    ],
)
def test__event_vdir_filename(event_ical: bytes, expected_filename: str) -> None:
    event = icalendar.cal.Event.from_ical(event_ical)
    assert ical2vdir._event_vdir_filename(event) == expected_filename


@pytest.mark.parametrize(
    "prop_name",
    [
        "RECURRENCE-ID",
        pytest.param(
            "recurrence-id",
            # broken by adding `name` instead of `uname` (upper case) to `errors`:
            # https://github.com/PyCalendar/icalendar/commit/53168e94499250fa4be3f33645488c9c38db422f#diff-2d53f355ae69458d028bde3263d693d0d3ae583870105f7861ccbb0c70a0ae1cL461
            # fixed by passing `uname` to `handle_property`, which adds it to `errors`:
            # https://github.com/PyCalendar/icalendar/commit/1042ecc3cb4435f3adba6cf158be75fa722f1e86#diff-5292bcd191ffcf6524775bf42a6d3f0db5d54a1dc1b6275f08545a8872550a69R121
            marks=pytest.mark.xfail(
                icalendar.__version__.startswith("7.0."),
                reason="icalendar v7.0.0 to v7.0.3 do not convert"
                " the property name in `errors` to upper case",
                raises=AssertionError,
                strict=True,
            ),
        ),
    ],
)
def test__event_vdir_filename_invalid_recurrence_id(prop_name: str) -> None:
    event = icalendar.cal.Event.from_ical(
        f"BEGIN:VEVENT\nUID:123@example.com\n{prop_name}:invalid\nEND:VEVENT\n"
    )
    with pytest.raises(ValueError, match=r"^123@example\.com: invalid RECURRENCE-ID$"):
        ical2vdir._event_vdir_filename(event)


@pytest.mark.parametrize("event_ical", [_SINGLE_EVENT_ICAL])
def test__sync_event_create(tmp_path: pathlib.Path, event_ical: bytes) -> None:
    event = icalendar.cal.Event.from_ical(event_ical)
    ical2vdir._sync_event(event, tmp_path)
    (ics_path,) = tmp_path.iterdir()
    assert ics_path.name == "1qa2ws3ed4rf5tg@google.com.ics"
    assert ics_path.read_bytes() == _SINGLE_EVENT_ICAL


@pytest.mark.parametrize("event_ical", [_SINGLE_EVENT_ICAL])
def test__sync_event_update(tmp_path: pathlib.Path, event_ical: bytes) -> None:
    event = icalendar.cal.Event.from_ical(event_ical)
    ical2vdir._sync_event(event, tmp_path)
    assert isinstance(event["SUMMARY"], icalendar.prop.vText)  # for mypy
    event["SUMMARY"] += " suffix"
    ical2vdir._sync_event(event, tmp_path)
    (ics_path,) = tmp_path.iterdir()
    assert isinstance(event["UID"], icalendar.prop.vText)  # for mypy
    assert ics_path.name == event["UID"] + ".ics"
    assert ics_path.read_bytes() == _SINGLE_EVENT_ICAL.replace(
        b"party", b"party suffix"
    )


def test__sync_event_removed_location(tmp_path: pathlib.Path) -> None:
    # https://github.com/fphammerle/ical2vdir/issues/304
    event = icalendar.cal.Event.from_ical(
        re.sub(
            rb"^LOCATION:\r$",
            b"LOCATION:Room 21\r",
            _SINGLE_EVENT_ICAL,
            flags=re.MULTILINE,
        )
    )
    ics_path = ical2vdir._sync_event(event, tmp_path)
    assert b"LOCATION:Room 21\r\n" in ics_path.read_bytes()
    del event["LOCATION"]
    ical2vdir._sync_event(event, tmp_path)
    assert ics_path.read_bytes() == event.to_ical()


@pytest.mark.parametrize("event_ical", [_SINGLE_EVENT_ICAL])
def test__sync_event_unchanged(tmp_path: pathlib.Path, event_ical: bytes) -> None:
    event = icalendar.cal.Event.from_ical(event_ical)
    ical2vdir._sync_event(event, tmp_path)
    (ics_path,) = tmp_path.iterdir()
    old_stat = copy.deepcopy(ics_path.stat())
    ical2vdir._sync_event(event, tmp_path)
    assert ics_path.stat() == old_stat
    assert ics_path.read_bytes() == _SINGLE_EVENT_ICAL
