def transform_data(df):
    # Example: 7-day rolling average per city per pollutant
    df = df.sort_values(['city', 'parameter', 'date_utc'])
    df['rolling_7day'] = df.groupby(['city', 'parameter'])['value'].transform(lambda x: x.rolling(7, min_periods=1).mean())
    
    # Detect spikes (value > 2x 7-day rolling average)
    df['spike'] = df['value'] > 2 * df['rolling_7day']
    
    return df
