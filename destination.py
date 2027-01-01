"""Fail closed when the reviewed data would be written to a public catalog."""

import json
import urllib.request

OWNER = "queria"
NAME = "us_transportation"


def check_metadata(dataset):
    if (dataset.get("handle"), dataset.get("name"), dataset.get("visibility")) != (
        OWNER,
        NAME,
        "private",
    ):
        raise RuntimeError("Expected the private Queria transportation dataset")


def check_destination():
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent / "shared" / "scripts"))
    from queria_token import token

    credential = token()
    if not credential:
        raise RuntimeError("Queria authentication required")
    request = urllib.request.Request(
        f"https://queria.io/api/datasets/{OWNER}/{NAME}",
        headers={"Authorization": f"Bearer {credential}"},
    )
    # Do not forward the bearer token through redirects.
    client = urllib.request.build_opener(NoRedirect)
    with client.open(request, timeout=30) as response:
        check_metadata(json.load(response)["dataset"])


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None
