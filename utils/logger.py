"""Centralised logging setup."""
import logging, os

def get_logger(name: str, log_file: str = None, level=logging.INFO):
    fmt  = logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
    log  = logging.getLogger(name)
    log.setLevel(level)
    ch   = logging.StreamHandler()
    ch.setFormatter(fmt)
    log.addHandler(ch)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        fh = logging.FileHandler(log_file)
        fh.setFormatter(fmt)
        log.addHandler(fh)
    return log
