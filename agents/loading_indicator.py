"""
Loading indicator with animated dots for content generation.
"""

import sys
import time
import threading
from typing import Optional


class LoadingIndicator:
    """Animated loading indicator with dots."""
    
    def __init__(self, message: str = "Generazione contenuto"):
        self.message = message
        self.is_running = False
        self.thread: Optional[threading.Thread] = None
        self.dots = 0
        self.max_dots = 3
    
    def _animate(self):
        """Animation loop for the loading indicator."""
        while self.is_running:
            # Clear the line and show the message with dots
            dots_str = "." * (self.dots + 1)
            spaces = " " * (self.max_dots - self.dots)
            sys.stdout.write(f"\r{self.message}{dots_str}{spaces}")
            sys.stdout.flush()
            
            # Update dots counter
            self.dots = (self.dots + 1) % (self.max_dots + 1)
            
            # Wait before next frame (faster animation)
            time.sleep(0.3)
    
    def start(self):
        """Start the loading indicator."""
        if not self.is_running:
            self.is_running = True
            self.thread = threading.Thread(target=self._animate, daemon=True)
            self.thread.start()
    
    def stop(self):
        """Stop the loading indicator."""
        if self.is_running:
            self.is_running = False
            if self.thread:
                self.thread.join(timeout=1)
            # Clear the line
            sys.stdout.write("\r" + " " * (len(self.message) + self.max_dots + 2) + "\r")
            sys.stdout.flush()
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()


def show_loading(message: str = "Generazione contenuto"):
    """Context manager for showing loading indicator."""
    return LoadingIndicator(message)
