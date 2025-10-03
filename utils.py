from functools import wraps
from logging.handlers import TimedRotatingFileHandler
import inspect
import logging
import os
import time

def get_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    formatter.converter = time.gmtime  # Ensure UTC timestamps
    log_path = os.getenv('LOG_PATH', f'./logs/logfiles/') + f'{name}/'
    os.makedirs(log_path, exist_ok=True)
    file_handler = TimedRotatingFileHandler(
        log_path + f'{name}.log',
        when='midnight',
        interval=1,
        backupCount=7,
        encoding='utf-8',
        utc=True
    )
    file_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    return logger

def log_exceptions(logger):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                func_name = func.__name__
                params = inspect.signature(func).bind(*args, **kwargs)
                params.apply_defaults()
                logger.error(
                    f"Exception in {func_name} with args: {params.arguments}. Exception: {e}",
                    exc_info=True
                )
                raise
        return wrapper
    return decorator

def log_exceptions_suppress(logger):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                func_name = func.__name__
                params = inspect.signature(func).bind(*args, **kwargs)
                params.apply_defaults()
                logger.error(
                    f"Exception in {func_name} with args: {params.arguments}. Exception: {e}",
                    exc_info=True
                )
                # Suppress the exception
                return None
        return wrapper
    return decorator
