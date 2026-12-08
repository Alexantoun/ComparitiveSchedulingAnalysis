import logging
from contextlib import contextmanager
from pathlib import Path

LOG = logging.getLogger("sim_log")
LOG.setLevel(logging.DEBUG)
LOG.propagate = False #dont echo to console

LOG_DIR = Path(__file__).resolve().parents[2] / "logs"

@contextmanager
def log_to_file(scheduler:str, resource:str, scenario:str):
    """Send everything logged inside the with block to logs/<scheduler>_<resource>_<scenario>.txt"""
    LOG_DIR.mkdir(exist_ok=True)
    handler = logging.FileHandler(LOG_DIR / f"{scheduler}_{resource}_{scenario}.txt", mode="w")
    handler.setFormatter(logging.Formatter("%(levelname)-7s %(message)s"))
    LOG.addHandler(handler)
    try:
        yield
    finally:
        LOG.removeHandler(handler)
        handler.close()
