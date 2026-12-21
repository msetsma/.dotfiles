"""Stand-ins: a runner that records what it was asked to do, and small builders."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from update.model import Check, Command, CommandResult, Machine, Manager, Verification
from update.orchestrator import Deps


NOW = datetime(2026, 12, 21, 9, 30, 0, tzinfo=UTC)
OWN_PID = 4242


@dataclass
class RecordingRunner:  # gate: mutable: the test double's whole job is to record calls
    """Answers from a table keyed by the command text, and records every call."""

    results: Mapping[str, CommandResult | BaseException] = field(default_factory=dict)
    calls: list[str] = field(default_factory=list)

    def run(self, command: Command, *, capture: bool) -> CommandResult:
        del capture
        self.calls.append(command.text())
        answer = self.results.get(command.text(), CommandResult(0))
        if isinstance(answer, BaseException):
            raise answer
        return answer


def has_output(result: CommandResult) -> bool:
    return bool(result.output.strip())


def stand_in(name: str) -> Manager:
    return Manager(
        name=name,
        checks=(Check(Command((name, 'check')), has_output),),
        apply=(Command((name, 'apply')),),
        cleanup=(Command((name, 'clean')),),
    )


def machine(root: Path, platform: str = 'windows', which: Callable[[str], str | None] | None = None) -> Machine:
    repo = root / 'repo'
    (repo / 'common' / 'mise' / 'locks').mkdir(parents=True, exist_ok=True)
    (repo / 'common' / 'mise' / 'config.toml').write_text('[tools]\n', encoding='utf-8')
    (repo / 'common' / 'mise' / 'locks' / 'a.lock').write_text('uncommitted\n', encoding='utf-8')
    return Machine(
        platform=platform,
        home=root / 'home',
        repo=repo,
        agents_repo=root / 'home' / '.dotfiles-agents',
        state_dir=root / 'state',
        which=which or (lambda name: f'/bin/{name}'),
    )


def deps(root: Path, runner: RecordingRunner, **changes: Any) -> Deps:
    base = Deps(
        machine=machine(root),
        managers=(stand_in('alpha'), stand_in('beta'), stand_in('gamma')),
        verifications=(Verification('doctor', Command(('doctor',))),),
        runner=runner,
        clock=lambda: NOW,
        confirm=lambda _question: True,
        probe=lambda _pid, _started: True,
        pid=OWN_PID,
    )
    return replace(base, **changes)
