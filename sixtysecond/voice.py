"""Where a real call would plug in. A stub by default, and loud about it.

The build targets Bolna, whose account exists and whose credits are on the user's
own plan. The API shape was not verifiable from here, so this adapter refuses to
invent it. What it does instead is define the seam: one method, one return shape,
so a working adapter is a small file rather than a refactor.
"""

import os


class VoiceProvider:
    name = "abstract"

    def run_screen(self, phone_number, questions, callback_url=None):
        raise NotImplementedError

    def describe(self):
        return {"name": self.name, "live": False}


class StubProvider(VoiceProvider):
    """Returns a fixture transcript instead of placing a call.

    The fixture is a real shape, so everything downstream of this class is exercised
    by the demo. Only the phone call itself is missing.
    """

    name = "stub"

    def __init__(self, fixture_path=None):
        self.fixture_path = fixture_path

    def run_screen(self, phone_number, questions, callback_url=None):
        if not self.fixture_path or not os.path.exists(self.fixture_path):
            raise FileNotFoundError(
                "StubProvider needs a fixture transcript. Pass --transcript, or point it at "
                "fixtures/transcripts/strong.txt."
            )
        with open(self.fixture_path, encoding="utf-8") as f:
            return {"provider": "stub", "phone_number": phone_number, "transcript": f.read()}

    def describe(self):
        return {"name": self.name, "live": False,
                "note": "Returns a recorded transcript. No call is placed."}


class BolnaProvider(VoiceProvider):
    """Not implemented on purpose.

    To finish it: set BOLNA_API_KEY and BOLNA_AGENT_ID, read Bolna's current API docs
    for the outbound call endpoint and the webhook payload, and implement run_screen to
    return {"provider": "bolna", "transcript": <normalised transcript text>}. The rest of
    this repo needs no changes, because the transcript format is the contract.
    """

    name = "bolna"

    def __init__(self):
        self.key = os.environ.get("BOLNA_API_KEY")
        self.agent_id = os.environ.get("BOLNA_AGENT_ID")

    def run_screen(self, phone_number, questions, callback_url=None):
        raise NotImplementedError(
            "BolnaProvider is a stub. Set BOLNA_API_KEY and BOLNA_AGENT_ID and implement "
            "run_screen() against Bolna's outbound call API, returning a transcript in the "
            "format transcript.parse() accepts."
        )

    def describe(self):
        return {"name": self.name, "live": False,
                "configured": bool(self.key and self.agent_id),
                "note": "Stub. The API shape was not verified, so it is not guessed at."}


def get_provider(name="stub", fixture_path=None):
    if name == "bolna":
        return BolnaProvider()
    return StubProvider(fixture_path)
