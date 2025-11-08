import os
import pandas as pd
import requests
import time

def extract_data(parameter_id=2, limit=100, max_pages=1, cache_file="data/raw/air_quality_us.csv"):
    """
    Fetch live air quality data from OpenAQ v3.
    parameter_id: 2 = PM2.5, 1 = PM10, 3 = O3, 4 = NO2, 5 = SO2, 6 = CO
    """
    if os.path.exists(cache_file):
        print(f"✅ Loading data from cached file: {cache_file}")
        return pd.read_csv(cache_file)
    
    api_key = os.getenv("OPENAQ_API_KEY")
    if not api_key:
        print("❌ Missing OpenAQ API key. Set OPENAQ_API_KEY in your environment.")
        return pd.DataFrame()

    headers = {"X-API-Key": api_key}
    records = []
    
    # Use the parameters endpoint to get latest PM2.5 data
    url = f"https://api.openaq.org/v3/parameters/{parameter_id}/latest?limit={limit}"
    
    try:
        print(f"Fetching latest PM2.5 measurements (parameter {parameter_id})...")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        results = data.get("results", [])
        
        if not results:
            print("No data returned from API")
            return pd.DataFrame()

        print(f"✅ Fetched {len(results)} latest measurements")

        # Get location details for each measurement
        for result in results:
            location_id = result.get("locationsId")
            sensors_id = result.get("sensorsId")
            
            # Fetch location info
            try:
                loc_url = f"https://api.openaq.org/v3/locations/{location_id}"
                loc_resp = requests.get(loc_url, headers=headers)
                loc_resp.raise_for_status()
                loc_data = loc_resp.json()
                
                location_info = loc_data.get("results", [{}])[0] if loc_data.get("results") else {}
                
                records.append({
                    "location": location_info.get("name", "Unknown"),
                    "city": location_info.get("locality"),
                    "country": location_info.get("country", {}).get("name"),
                    "parameter": "PM2.5",  # We know it's PM2.5 since parameter_id=2
                    "value": result.get("value"),
                    "unit": "µg/m³",
                    "date_utc": result.get("datetime", {}).get("utc"),
                    "location_id": location_id,
                    "sensors_id": sensors_id,
                    "latitude": result.get("coordinates", {}).get("latitude"),
                    "longitude": result.get("coordinates", {}).get("longitude")
                })
                
                time.sleep(0.3)  # Be nice to the API
                
            except Exception as e:
                print(f"⚠️ Could not fetch location {location_id}: {e}")
                # Still add the record with what we have
                records.append({
                    "location": f"Location-{location_id}",
                    "city": None,
                    "country": None,
                    "parameter": "PM2.5",
                    "value": result.get("value"),
                    "unit": "µg/m³",
                    "date_utc": result.get("datetime", {}).get("utc"),
                    "location_id": location_id,
                    "sensors_id": sensors_id,
                    "latitude": result.get("coordinates", {}).get("latitude"),
                    "longitude": result.get("coordinates", {}).get("longitude")
                })

    except requests.HTTPError as e:
        print(f"⚠️ HTTP error: {e}")
        if response:
            print(f"Status: {response.status_code}")
            print(f"URL: {url}")
        return pd.DataFrame()
    except Exception as e:
        print(f"⚠️ Error: {e}")
        return pd.DataFrame()

    df = pd.DataFrame(records)
    if df.empty:
        print("❌ No data fetched from API.")
    else:
        # Filter for US if needed
        if not df.empty and 'country' in df.columns:
            us_df = df[df['country'] == 'United States']
            if not us_df.empty:
                df = us_df
                print(f"✅ Filtered to {len(df)} US measurements")
        
        if not df.empty:
            os.makedirs(os.path.dirname(cache_file), exist_ok=True)
            df.to_csv(cache_file, index=False)
            print(f"✅ Saved to {cache_file}")
            print(f"✅ Countries: {df['country'].unique().tolist()[:5]}")
            print(f"✅ Value range: {df['value'].min():.2f} - {df['value'].max():.2f} µg/m³")

    return df