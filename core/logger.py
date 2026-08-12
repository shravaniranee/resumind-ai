import logging
import os
import sys

def get_logger(name: str) -> logging.Logger:
    """
    Returns a configured logger instance.
    Logs are written to both standard output and a centralized log file (`logs/resumind.log`).
    """
    logger = logging.getLogger(name)
    
    # Only configure if the logger doesn't already have handlers to avoid duplication
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Ensure the logs directory exists
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "resumind.log")
        
        # Formatter
        formatter = logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # File Handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.INFO)
        
        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.setLevel(logging.INFO)
        
        # Add Handlers
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        # Prevent logs from propagating to the root logger to avoid double logging
        logger.propagate = False
        
    return logger
