import subprocess
import wave
from types import SimpleNamespace

import pytest

from learning_helper import sounds
from learning_helper.sounds import SOUND_FILES, SoundPlayer, sound_path


def test_sound_files_exist_and_are_valid_wav() -> None:
    for name in SOUND_FILES:
        path = sound_path(name)
        assert path.is_file()
        with wave.open(str(path), "rb") as audio:
            assert audio.getnchannels() == 1
            assert audio.getsampwidth() == 2
            assert audio.getframerate() == 44100
            assert audio.getnframes() > 0
            duration = audio.getnframes() / audio.getframerate()
            assert 0.2 <= duration <= 1.5


def test_sound_path_rejects_unknown_name() -> None:
    with pytest.raises(ValueError):
        sound_path("desconhecido")


def test_windows_backend_uses_winsound_async() -> None:
    calls = []

    fake = SimpleNamespace(
        SND_FILENAME=1,
        SND_ASYNC=2,
        SND_NODEFAULT=4,
        PlaySound=lambda path, flags: calls.append((path, flags)),
    )
    player = SoundPlayer(platform="win32", winsound_module=fake)

    assert player.play("correct") is True
    assert calls == [(str(sound_path("correct")), 7)]


def test_linux_backend_uses_first_available_player() -> None:
    commands = []
    which_calls = []
    available = {"paplay": "/usr/bin/paplay", "pw-play": "/usr/bin/pw-play"}

    def fake_which(name: str):
        which_calls.append(name)
        return available.get(name)

    def fake_popen(command, **kwargs):
        commands.append((command, kwargs))
        return object()

    player = SoundPlayer(
        platform="linux",
        which=fake_which,
        popen=fake_popen,
    )

    assert player.play("wrong") is True
    assert player.play("correct") is True
    assert which_calls == ["paplay"]
    assert [command for command, _ in commands] == [
        ["paplay", str(sound_path("wrong"))],
        ["paplay", str(sound_path("correct"))],
    ]
    assert commands[0][1]["stdout"] is subprocess.DEVNULL
    assert commands[0][1]["stderr"] is subprocess.DEVNULL


def test_linux_backend_falls_back_to_next_player() -> None:
    commands = []

    def fake_which(name: str):
        return "/usr/bin/aplay" if name == "aplay" else None

    def fake_popen(command, **kwargs):
        commands.append(command)
        return object()

    player = SoundPlayer(
        platform="linux",
        which=fake_which,
        popen=fake_popen,
    )

    assert player.play("correct") is True
    assert commands == [["aplay", "-q", str(sound_path("correct"))]]


def test_linux_backend_without_player_is_silent(caplog) -> None:
    calls = []
    player = SoundPlayer(
        platform="linux",
        which=lambda _name: None,
        popen=lambda *args, **kwargs: calls.append(args),
    )

    assert player.play("correct") is False
    assert player.play("wrong") is False
    assert calls == []
    warnings = [record for record in caplog.records if record.levelname == "WARNING"]
    assert len(warnings) == 1


def test_playback_failures_do_not_raise(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(sounds, "sound_path", lambda _name: tmp_path / "ausente.wav")
    player = SoundPlayer(
        platform="linux",
        which=lambda _name: "/usr/bin/paplay",
        popen=lambda *args, **kwargs: object(),
    )
    assert player.play("correct") is False

    def broken_popen(*args, **kwargs):
        raise OSError("player indisponível")

    player = SoundPlayer(
        platform="linux",
        which=lambda _name: "/usr/bin/paplay",
        popen=broken_popen,
    )
    assert player.play("wrong") is False
