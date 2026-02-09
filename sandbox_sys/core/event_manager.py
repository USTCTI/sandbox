import logging
import time
import pandas as pd
from datetime import datetime
import os
from sandbox_sys.config import LOG_DIR

class EventManager:
    def __init__(self):
        self.events = []
        self.stats = {
            'attacks_simulated': 0,
            'attacks_detected': 0,
            'attacks_blocked': 0,
            'start_time': time.time(),
            'end_time': None
        }
        
        # Setup Logging
        log_file = os.path.join(LOG_DIR, f'sandbox_{int(time.time())}.log')
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('SandboxSystem')
        
        # Console Handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(message)s')
        ch.setFormatter(formatter)
        self.logger.addHandler(ch)

    def log_event(self, event_type, source, description, severity='INFO', success=True):
        """
        Log an event to the internal list and file.
        """
        timestamp = datetime.now()
        event = {
            'timestamp': timestamp,
            'type': event_type, # ATTACK, DEFENSE, SYSTEM
            'source': source,   # Attacker, Defender, Monitor
            'description': description,
            'severity': severity,
            'success': success
        }
        self.events.append(event)
        
        log_msg = f"[{event_type}] [{source}] {description}"
        if severity == 'ERROR':
            self.logger.error(log_msg)
        elif severity == 'WARNING':
            self.logger.warning(log_msg)
        else:
            self.logger.info(log_msg)

    def record_stat(self, key, increment=1):
        if key in self.stats:
            self.stats[key] += increment

    def get_dataframe(self):
        return pd.DataFrame(self.events)

    def get_stats(self):
        self.stats['duration'] = time.time() - self.stats['start_time']
        return self.stats
