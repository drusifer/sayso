"""Exact bounded command frames; no Qt or native connection is needed."""

# ruff: noqa: S101
import pytest

from sayso.command_protocol import Command, decode_command, encode_command


@pytest.mark.parametrize("verb", ["show", "toggle", "hold-to-talk", "quit"])
def test_fixed_verbs_round_trip(verb):
    assert decode_command(encode_command(Command(verb))) == Command(verb)


def test_activation_token_is_opaque_and_only_attached_to_show():
    command = Command("show", "opaque;$(never-run)\nnext")
    assert decode_command(encode_command(command)) == command
    with pytest.raises(ValueError, match="SaySo"):
        encode_command(Command("toggle", "token"))


@pytest.mark.parametrize(
    "frame",
    [
        b"",
        b'{"v":1,"verb":"show"}',
        b'{"v":1,"verb":"exec"}\n',
        b'{"v":1,"verb":"show","extra":1}\n',
        b'{"v":true,"verb":"show"}\n',
        b'{"v":1,"verb":"show","token":4}\n',
        b'{"v":1,"verb":"show","verb":"quit"}\n',
        b'{"v":1,"verb":"show"}\n{}\n',
        b"x" * 4096 + b"\n",
        b"\xff\n",
    ],
)
def test_malformed_partial_repeated_and_oversized_commands_rejected(frame):
    with pytest.raises(ValueError, match="SaySo"):
        decode_command(frame)
