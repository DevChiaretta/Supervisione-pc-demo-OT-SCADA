from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html

from app.api.routes import api_router
from app.core.config import settings
from app.core.logging_config import setup_logging
from app.services.fake_plc_service import FakePlcService


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.log_level)

    plc_service = FakePlcService(
        poll_ms=settings.poll_ms,
        error_every_n=settings.error_every_n,
    )
    plc_service.start()
    app.state.plc_service = plc_service

    try:
        yield
    finally:
        plc_service.stop()


def create_app() -> FastAPI:
    # Disable default docs so we can serve a themed one
    app = FastAPI(
        title="Supervisione PC – Demo (OT/SCADA)",
        version="1.0.0",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
    )

    # API routes
    app.include_router(api_router)

    # UI
    ui_dir = Path(__file__).parent / "ui"
    app.mount("/ui", StaticFiles(directory=str(ui_dir), html=True), name="ui")

    # Static assets (Swagger theme, etc.)
    static_dir = Path(__file__).parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    # Themed Swagger UI at /docs
    @app.get("/docs", include_in_schema=False)
    def custom_swagger_ui() -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - Docs",
            swagger_favicon_url="/ui/favicon.ico" if (ui_dir / "favicon.ico").exists() else None,
            swagger_ui_parameters={
                "defaultModelsExpandDepth": -1,
                "displayRequestDuration": True,
                "docExpansion": "none",
                "filter": True,
            },
            swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js",
            swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css",
            # extra assets (our theme)
            oauth2_redirect_url=None,
        )

    # Inject our extra CSS/JS via small HTML override:
    # FastAPI's helper doesn't directly accept "extra head tags", so we add a middleware-like trick:
    # We'll override the OpenAPI docs HTML by wrapping response on the fly.
    original_docs = custom_swagger_ui

    @app.get("/docs", include_in_schema=False)
    def custom_swagger_ui_with_theme() -> HTMLResponse:
        resp = original_docs()
        html = resp.body.decode("utf-8")
        inject = """
<link rel="stylesheet" href="/static/swagger-dark.css">
<script defer src="/static/swagger-dark.js"></script>
"""
        html = html.replace("</head>", f"{inject}\n</head>")
        return HTMLResponse(html)

    return app


app = create_app()
