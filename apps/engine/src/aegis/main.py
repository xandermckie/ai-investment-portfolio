from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aegis.api.routes import bind_desk, router
from aegis.config import get_settings
from aegis.db import make_session_factory
from aegis.services import ResearchDesk

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("aegis")


def create_app() -> FastAPI:
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    factory = make_session_factory(settings)
    desk = ResearchDesk(settings, factory)
    scheduler = BackgroundScheduler(timezone="UTC")

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        bind_desk(desk)
        stream = None
        if settings.has_alpaca:
            from aegis.ingest.live_quotes import IexQuoteStream

            stream = IexQuoteStream(settings.alpaca_api_key, settings.alpaca_secret_key)
            stream.start()
            logger.info("Alpaca IEX quote stream started")
        else:
            logger.info("Alpaca keys missing — quotes stay EOD")
        scheduler.add_job(desk.ingest, "cron", hour=21, minute=15, id="ingest", replace_existing=True)
        scheduler.start()
        logger.info("Aegis engine online (paper only, live_trading=false)")
        yield
        if stream is not None:
            stream.stop()
        scheduler.shutdown(wait=False)

    app = FastAPI(
        title="Aegis Research Engine",
        version="0.1.0",
        lifespan=lifespan,
        description="Systematic paper-trading research desk. Not financial advice.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list or ["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()
