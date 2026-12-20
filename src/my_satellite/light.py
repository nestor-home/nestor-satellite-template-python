"""The satellite's body: what it does with the core's intents.

This one is a status light, printed. Replace the prints with your hardware: an LED ring, a screen,
motors. Every method of `Body` is optional; see the others (`expression`, `beat`, `acknowledge`, `heartbeat`) in
the SDK.

Calls come from the network loop and must return at once: keep the state here and drive the
hardware from a task or thread of your own.
"""

from nestor_satellite import Behavior, Body, Use


class Light(Body):
    def behavior(self, behavior: Behavior) -> None:
        # TODO(hardware): show the assistant's attitude (idle, listening, thinking, speaking) until the next.
        print(f"light: {behavior}", flush=True)

    def identify(self) -> None:
        # TODO(hardware): blink for a few seconds, so a person tells this device apart from others.
        # It is called while the device waits to be paired, and on `intent.identify` once paired.
        print("light: blink", flush=True)

    def show(self, text: str, final: bool) -> None:
        # TODO(hardware): the assistant's words, one message each (`final` on the last of a turn).
        # Without a screen, drop `text_display=` in cli.py: the device then only speaks.
        print(f"nestor: {text}", flush=True)

    def engaged(self, uses: frozenset[Use]) -> None:
        # TODO(hardware): show what occupies the device, all of it each time it changes. `Use.VOICE` while its
        # microphone goes to Nestor (awake); nothing once it rests.
        print(f"light: {'awake' if Use.VOICE in uses else 'asleep'}", flush=True)

    def connected(self, up: bool) -> None:
        # TODO(hardware): a dim light when the link to the core is down, for instance.
        print(f"light: {'connected' if up else 'disconnected'}", flush=True)
