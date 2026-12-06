"""The app: the MCP endpoint behind the gate, a health check, and the install script.

    uvicorn server.main:app --port 8000
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

from . import config, demo_data, mcp_server
from .gate import Gate


def create_app() -> FastAPI:
    mcp = mcp_server.build()
    mcp_app = mcp.streamable_http_app()          # creates mcp.session_manager

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        demo_data.ensure()
        async with mcp.session_manager.run():    # a mounted app's own lifespan does not run
            yield

    app = FastAPI(title="company-brain", lifespan=lifespan)

    @app.get("/health")
    def health() -> dict:
        return {"ok": True}

    @app.get("/init/mac", response_class=PlainTextResponse)
    def install_mac() -> str:
        """The one command people run is `curl -fsSL <server>/init/mac | bash`. This is what it fetches."""
        script = (Path(__file__).resolve().parent.parent / "install" / "setup_mac.sh").read_text()
        return script.replace("__SERVER_URL__", config.PUBLIC_URL)

    app.mount("/mcp", Gate(mcp_app))             # nothing reaches a tool except through the gate
    return app


app = create_app()
