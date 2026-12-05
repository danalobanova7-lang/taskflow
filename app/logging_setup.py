import logging
import os
import traceback


class SafeFormatter(logging.Formatter):
    def formatException(self, exc_info):
        # Driver messages may contain SQL parameters. Keep only the stack and type.
        return (
            "".join(traceback.format_list(traceback.extract_tb(exc_info[2])))
            + exc_info[0].__name__
        )


def configure_logging():
    logger = logging.getLogger("app")
    logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(SafeFormatter("%(levelname)s %(name)s %(message)s"))
        logger.addHandler(handler)
    return logger


if __name__ == "__main__":
    logger = configure_logging()
    for level in (
        logging.DEBUG,
        logging.INFO,
        logging.WARNING,
        logging.ERROR,
        logging.CRITICAL,
    ):
        logger.log(level, "Учебная демонстрация уровня %s", logging.getLevelName(level))
