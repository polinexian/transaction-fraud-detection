import pandas as pd
import numpy as np
import ipaddress
import maxminddb
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
import logging

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

class GeoFeatureGenerator:
    """IP geographic feature processing"""
    
    def __init__(self, mmdb_path):
        try:
            self.reader = maxminddb.open_database(mmdb_path)
            logger.info("GeoIP database loaded successfully")
        except Exception as e:
            logger.error(f"Database loading failed: {str(e)}")
            raise

        self.private_networks = (
            ipaddress.ip_network('10.0.0.0/8'),
            ipaddress.ip_network('172.16.0.0/12'),
            ipaddress.ip_network('192.168.0.0/16')
        )
    
    @lru_cache(maxsize=100000)
    def _parse_single_ip(self, ip):
        if pd.isna(ip) or not isinstance(ip, str):
            return self._default_record()
        
        try:
            ip_obj = ipaddress.ip_address(ip)
            # Check private address
            if any(ip_obj in net for net in self.private_networks):
                return {'lat': 0.0, 'lon': 0.0, 'is_proxy': 0, 'ip_type': 'private'}
            
            # Query geographic information
            geo = self.reader.get(ip)
            if not geo:
                return self._default_record()
            
            return {
                'lat': geo.get('location', {}).get('latitude', 0.0),
                'lon': geo.get('location', {}).get('longitude', 0.0),
                'is_proxy': int(geo.get('traits', {}).get('is_anonymous_proxy', 0)),
                'ip_type': 'public'
            }
        except ValueError:
            return self._default_record()
        except Exception as e:
            logger.warning(f"IP resolution abnormality {ip}: {str(e)}")
            return self._default_record()
    
    def _default_record(self):
        return {'lat': 0.0, 'lon': 0.0, 'is_proxy': 0, 'ip_type': 'invalid'}
    
    def generate_features(self, ip_series):
        """Batch feature generation with NaN handling"""
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = {
                executor.submit(self._parse_single_ip, ip): idx
                for idx, ip in enumerate(ip_series)
            }
            
            results = [self._default_record()] * len(ip_series)
            for future in as_completed(futures):
                idx = futures[future]
                try:
                    results[idx] = future.result()
                except Exception as e:
                    logger.error(f"Handling failure: {str(e)}")
        
        df = pd.DataFrame(results, index=ip_series.index)
        return df.fillna({
            'lat': 0.0,
            'lon': 0.0,
            'is_proxy': 0
        })