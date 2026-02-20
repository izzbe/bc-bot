from bandcamp_bot.config import PROJECT_ROOT
import logging
import logging.handlers

def setup_logger() -> None:
    log_path = PROJECT_ROOT / 'logs' / 'bc-bot.log'
    handler = logging.handlers.TimedRotatingFileHandler(
        filename=log_path,
        when='midnight',
        backupCount=7
    )
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter(fmt="%(asctime)s - %(name)s - %(funcName)s:%(lineno)d - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    root = logging.getLogger()
    root.addHandler(handler)
    root.setLevel(logging.INFO)

def setup_failure_logger() -> None:
    log_path = PROJECT_ROOT / 'logs' / 'failed_urls.log'
    failures = logging.getLogger("failures")
    handler = logging.handlers.TimedRotatingFileHandler(
        filename=log_path,
        when='midnight',
        backupCount=7
    )
    handler.setLevel(logging.ERROR)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    failures.propagate = False
    failures.addHandler(handler)
    failures.setLevel(logging.DEBUG)

if __name__ == '__main__':
    setup_logger()
    logger = logging.getLogger(__name__)
    logger.info("weah")
