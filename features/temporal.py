import pandas as pd
import numpy as np

class TemporalFeatures:
    """Time characteristics"""
    
    @staticmethod
    def add_basic_time_features(df, time_col):
        """Basic time characteristics"""
        df = df.copy()
        df['trans_hour'] = df[time_col].dt.hour
        df['trans_dow'] = df[time_col].dt.dayofweek
        df['is_night'] = df['trans_hour'].between(23, 5, inclusive='both').astype(int)
        return df
    
    @classmethod
    def add_cyclical_features(cls, df):
        """Periodic encoding features"""
        df['hour_sin'] = np.sin(2 * np.pi * df['trans_hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['trans_hour'] / 24)
        df['dow_sin'] = np.sin(2 * np.pi * df['trans_dow'] / 7)
        df['dow_cos'] = np.cos(2 * np.pi * df['trans_dow'] / 7)
        return df
    
    @staticmethod
    def add_velocity_features(df, user_col, time_col):
        """User behavior speed characteristics (finally correctly implemented)"""
        df = df.sort_values([user_col, time_col]) # Sort by user and time
        df['_temp_count'] = 1 # Adding auxiliary count columns
        
        # Using transform to avoid grouped object problems
        df['trans_count_1h'] = df.groupby(
            user_col, group_keys=False
        ).apply(
            lambda x: x.rolling('1h', on=time_col, closed='left')['_temp_count'].count()
        ).values

        df = df.drop(columns=['_temp_count']) # Deleting helper columns
        df['time_since_last'] = df.groupby(user_col)[time_col].diff().dt.total_seconds().fillna(1e6) # Calculate the time interval between the last transaction
        
        return df