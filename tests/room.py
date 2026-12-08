"""A room where someone always speaks: the server's conformance suite expects sound once the satellite
listens (A1, W5), and silence while it sleeps (W1, W4)."""

from array import array

from nestor_satellite import SilenceSource

HUM = array("h", ([3000] * 50 + [-3000] * 50) * 9 + [3000] * 60).tobytes()  # 480 Hz at 48 kHz, 20 ms


class Hum(SilenceSource):
    """A microphone that hears a steady hum, in real time."""

    async def read(self) -> bytes:
        await super().read()
        return HUM
