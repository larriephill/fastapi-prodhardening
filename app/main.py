import signal
import sys
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

REQUEST_COUNT = Counter(
    "fastapi_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"]
)

REQUEST_LATENCY = Histogram(
    "fastapi_request_duration_seconds",
    "HTTP request latency",
    ["method", "path"]
)

is_shutting_down = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    def handle_sigterm(signum, frame):
        global is_shutting_down
        is_shutting_down = True
        print("SIGTERM received: app entering shutdown mode")
        time.sleep(5)
        sys.exit(0)

    signal.signal(signal.SIGTERM, handle_sigterm)
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def root():
    REQUEST_COUNT.labels("GET", "/", "200").inc()
    return {"message": "FastAPI app is running"}


@app.get("/healthz")
def healthz():
    REQUEST_COUNT.labels("GET", "/healthz", "200").inc()
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    if is_shutting_down:
        REQUEST_COUNT.labels("GET", "/readyz", "503").inc()
        return Response(content='{"status":"shutting_down"}', status_code=503, media_type="application/json")
    REQUEST_COUNT.labels("GET", "/readyz", "200").inc()
    return {"status": "ready"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/work")
def work(seconds: int = 2):
    end = time.time() + seconds
    while time.time() < end:
        pass
    REQUEST_COUNT.labels("GET", "/work", "200").inc()
    return {"status": "done", "seconds": seconds}
