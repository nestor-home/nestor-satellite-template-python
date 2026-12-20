"""The satellite against the Nestor server's black-box conformance suite.

The published server's `nestor satellites conformance`, run through uvx at the version in
`.nestor-version`, launches `my-satellite run` once per scenario: pairing with a device code and an
enrollment code, refused codes, rate limits, identify, acks, text, audio both ways, silence while
asleep, the household's wake word, the core's ICE servers, and reconnection. Raise `.nestor-version`
to check against a newer server.

CI machines have no sound card: the satellite runs with its microphone replaced by a humming room
and its speaker by a recording, through the SDK's `nestor_satellite.devices`.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SERVER = f"nestor-home[voice]=={(ROOT / '.nestor-version').read_text().strip()}"
ROOM = (
    f"import sys; sys.path.insert(0, {str(Path(__file__).parent)!r}); from room import Hum; "
    "from nestor_satellite import RecordingSink; import nestor_satellite.devices as d; "
    "d.Microphone = lambda **_: Hum(); d.Speaker = lambda **_: RecordingSink(); "
    "from my_satellite.cli import main; main()"
)
SATELLITE = [sys.executable, "-c", ROOM, "run", "--core", "{url}", "--room", "salon"]
SATELLITE += ["--token-file", "{state}/token.json"]


@pytest.mark.conformance
def test_the_satellite_passes_the_servers_conformance_suite() -> None:
    suite = ["uvx", "--from", SERVER, "nestor", "satellites", "conformance", "--deadline", "20", "--"]
    run = subprocess.run(
        [*suite, *SATELLITE], capture_output=True, text=True, env={**os.environ, "LC_ALL": "en_US.UTF-8"}
    )
    report = run.stdout + run.stderr

    assert run.returncode == 0, report
    assert not [line for line in report.splitlines() if line.startswith("FAIL")], report
    for check in [
        "PASS  receives the core's audio (A1, A2)",
        "PASS  confirms intent.listen right after the core's voice and sends its microphone audio (A1, W5)",
        "PASS  sends only silence before it is woken (W1)",
        "PASS  ignores intent.listen when it has not just played the core's voice (W5)",
        "PASS  sends only silence again once told to sleep (W4)",
        "PASS  says how it listens for the household's wake word once welcomed (W7)",
        "PASS  makes its voice again with the servers of intent.ice while it rests (R1)",
        "PASS  gathers its WebRTC candidates with the servers the core gave it last, with its own credentials (R1)",
        "PASS  acknowledges intent.text within 1 s",
        "PASS  reconnects with the same token after the core closes its link (L5)",
        "PASS  pairs with the enrollment code of NESTOR_PAIRING_URI, no code typed (P3, P4)",
        "PASS  presents a refused enrollment code (used) only once (P5)",
        "PASS  keeps polling after a pending identify (I1)",
        "PASS  acknowledges intent.identify within 1 s",
    ]:
        assert check in report.splitlines(), f"{check}: not run\n{report}"
