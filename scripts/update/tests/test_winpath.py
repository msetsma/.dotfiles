from pathlib import PureWindowsPath

import pytest

from update.winpath import plan, stable


DATA = PureWindowsPath(r'C:\Users\me\AppData\Local\mise')
INSTALLS = DATA / 'installs'
SHIMS = str(DATA / 'shims')
UV = str(INSTALLS / 'uv' / '0.14.0')
UV_LINK = str(INSTALLS / 'uv' / 'global')
BAT = str(INSTALLS / 'bat' / '0.27.0' / 'bat-v0.27.0-x86_64')
CARGO = r'C:\Users\me\.cargo\bin'


def everything(_path: str) -> bool:
    return True


def test_stable_uses_the_global_link_and_keeps_inner_folders() -> None:
    assert stable(UV, INSTALLS, everything) == UV_LINK
    go = str(INSTALLS / 'go' / '1.26.12' / 'bin')
    assert stable(go, INSTALLS, everything) == str(INSTALLS / 'go' / 'global' / 'bin')


def test_stable_keeps_the_real_path_when_an_inner_folder_has_a_version_or_the_link_is_missing() -> None:
    assert stable(BAT, INSTALLS, everything) == BAT
    assert stable(UV, INSTALLS, lambda path: path != UV_LINK) == UV


def test_plan_puts_tools_first_and_shims_last_and_keeps_the_rest_in_order() -> None:
    found = plan(rf'{SHIMS};C:\one;{CARGO};C:\two\;', [UV, BAT, CARGO], DATA, everything)
    assert found.after == (UV_LINK, BAT, r'C:\one', CARGO, 'C:\\two\\', SHIMS)


def test_plan_replaces_entries_from_an_older_version_and_then_settles() -> None:
    old = str(INSTALLS / 'bat' / '0.26.0' / 'bat-v0.26.0-x86_64')
    first = plan(rf'{old};C:\one;{SHIMS}', [BAT], DATA, everything)
    assert first.removed == (old,)
    assert first.added == (BAT,)
    assert not plan(';'.join(first.after), [BAT], DATA, everything).changed


def test_plan_matches_folders_without_regard_to_case() -> None:
    found = plan(rf'{SHIMS.upper()};C:\one', [UV], DATA, everything)
    assert found.after == (UV_LINK, r'C:\one', SHIMS)


def test_plan_refuses_an_empty_tool_list() -> None:
    with pytest.raises(ValueError, match='no installed tool folders'):
        plan(SHIMS, [CARGO], DATA, everything)
