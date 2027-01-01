from udata_hydra import config
from udata_hydra.utils import http
from udata_hydra.utils.http import UdataPayload, send


async def test_send_404_is_logged_without_failing(mocker, caplog):
    """A missing udata resource is a warning, not a failed webhook job."""

    mocker.patch.object(config, "WEBHOOK_ENABLED", True)
    mocker.patch.object(config, "UDATA_URI", "https://udata.example/api")
    mocker.patch.object(config, "UDATA_URI_API_KEY", "test-key")

    class Response:
        status = 404

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        def raise_for_status(self):
            raise AssertionError("404 should be handled as a warning")

    class Session:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        def put(self, *args, **kwargs):
            return Response()

    mocker.patch.object(http.aiohttp, "ClientSession", Session)

    await send("dataset-id", "resource-id", UdataPayload({"check:id": 1}))

    assert "udata extras PUT returned 404" in caplog.text
