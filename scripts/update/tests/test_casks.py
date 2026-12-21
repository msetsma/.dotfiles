from collections.abc import Mapping
from typing import Any

from update.casks import plan


def cask(token: str, *artifacts: Mapping[str, Any]) -> Mapping[str, Any]:
    return {'token': token, 'artifacts': list(artifacts)}


OBSIDIAN = cask('obsidian', {'app': ['Obsidian.app']}, {'binary': ['obsidian']})
BITWARDEN = cask('bitwarden', {'uninstall': [{'quit': ['com.bitwarden.desktop']}]}, {'app': ['Bitwarden.app']})
LOCALSEND = cask('localsend', {'app': ['LocalSend.app']})
FONT = cask('font-hack-nerd-font', {'font': ['HackNerdFont-Regular.ttf']})
GCM = cask(
    'git-credential-manager',
    {'uninstall': [{'script': {'executable': '/usr/local/share/gcm-core/uninstall.sh', 'sudo': True}}]},
    {'pkg': ['gcm.pkg']},
)
RENAMED = cask('renamed', {'app': ['Source.app', {'target': 'Shown.app'}]})

RUNNING = (
    '/Applications/Obsidian.app/Contents/MacOS/Obsidian',
    '/Applications/Bitwarden.app/Contents/Frameworks/Bitwarden Helper.app/Contents/MacOS/Bitwarden Helper',
    '/usr/sbin/cfprefsd',
)


def test_running_apps_are_skipped_and_the_rest_upgraded() -> None:
    result = plan((OBSIDIAN, BITWARDEN, LOCALSEND, FONT), RUNNING, terminal=False)
    assert result.upgrade == ('localsend', 'font-hack-nerd-font')
    assert [token for token, _ in result.skipped] == ['obsidian', 'bitwarden']
    assert 'Obsidian.app is running' in result.skipped[0][1]


def test_sudo_installer_waits_for_a_terminal() -> None:
    assert plan((GCM,), (), terminal=False).upgrade == ()
    assert 'sudo' in plan((GCM,), (), terminal=False).skipped[0][1]
    assert plan((GCM,), (), terminal=True).upgrade == ('git-credential-manager',)


def test_app_with_a_target_name_is_matched_by_that_name() -> None:
    assert plan((RENAMED,), ('/Applications/Shown.app/Contents/MacOS/Shown',), terminal=True).upgrade == ()
    assert plan((RENAMED,), ('/Applications/Source.app/Contents/MacOS/Source',), terminal=True).upgrade == ('renamed',)


def test_a_prefix_of_the_app_name_does_not_count_as_running() -> None:
    assert plan(
        (OBSIDIAN,), ('/Applications/Obsidian.app.old/x', '/Applications/MyObsidian.app/Contents/x'), terminal=True
    ).upgrade == ('obsidian',)


def test_a_bundle_another_user_owns_needs_sudo() -> None:
    foreign = ('Bitwarden.app',)
    waiting = plan((BITWARDEN,), (), terminal=False, foreign=foreign)
    assert waiting.upgrade == ()
    assert 'sudo' in waiting.skipped[0][1]
    assert plan((BITWARDEN,), (), terminal=True, foreign=foreign).upgrade == ('bitwarden',)
    running = plan((BITWARDEN,), RUNNING, terminal=True, foreign=foreign)
    assert 'running' in running.skipped[0][1]
    assert 'sudo' in running.skipped[0][1]
