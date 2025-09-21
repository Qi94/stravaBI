import requests
import pandas as pd
from datetime import datetime, timedelta
import time

class StravaActivityFetcher:
    def __init__(self, access_token):
        self.access_token = access_token
        self.base_url = "https://www.strava.com/api/v3"
        self.headers = {'Authorization': f'Bearer {access_token}'}

    def get_activities(self, days_back=365*5):
        """
        Fetch activities from Strava for the specified number of days back
        """
        # Calculate timestamps
        end_time = int(time.time())
        start_time = end_time - (days_back * 24 * 60 * 60)

        all_activities = []
        page = 1
        per_page = 50

        while True:
            endpoint = f"{self.base_url}/athlete/activities"
            params = {
                'before': end_time,
                'after': start_time,
                'page': page,
                'per_page': per_page
            }

            response = requests.get(endpoint, headers=self.headers, params=params)
            
            if response.status_code != 200:
                print(f"Error fetching data: {response.status_code}")
                print(response.text)
                break

            activities = response.json()
            
            if not activities:
                break

            all_activities.extend(activities)
            page += 1

        return all_activities

    def process_activities(self, activities):
        """
        Process the raw activities data into a pandas DataFrame
        """
        processed_data = []
        
        for activity in activities:
            processed_activity = {
                'id': activity.get('id'),
                'name': activity.get('name'),
                'type': activity.get('type'),
                'sport_type': activity.get('sport_type'),
                'workout_type': activity.get('workout_type'),
                'distance': round(activity.get('distance') / 1000, 2),  # Convert to km
                'moving_time': activity.get('moving_time'),
                'elapsed_time': activity.get('elapsed_time'),
                'total_elevation_gain': activity.get('total_elevation_gain'),
                'start_date': activity.get('start_date'),
                'start_date_local': activity.get('start_date_local'),
                'timezone': activity.get('timezone'),
                'utc_offset': activity.get('utc_offset'),
                'location_city': activity.get('location_city'),
                'location_state': activity.get('location_state'),
                'location_country': activity.get('location_country'),
                'achievement_count': activity.get('achievement_count'),
                'kudos_count': activity.get('kudos_count'),
                'comment_count': activity.get('comment_count'),
                'athlete_count': activity.get('athlete_count'),
                'photo_count': activity.get('photo_count'),
                'trainer': activity.get('trainer'),
                'commute': activity.get('commute'),
                'manual': activity.get('manual'),
                'private': activity.get('private'),
                'visibility': activity.get('visibility'),
                'flagged': activity.get('flagged'),
                'gear_id': activity.get('gear_id'),
                'start_latlng': activity.get('start_latlng'),
                'end_latlng': activity.get('end_latlng'),
                'average_speed': round(activity.get('average_speed') * 3.6, 2),  # Convert to km/h
                'max_speed': round(activity.get('max_speed') * 3.6, 2),  # Convert to km/h
                'average_cadence': activity.get('average_cadence'),
                'average_temp': activity.get('average_temp'),
                'average_watts': activity.get('average_watts'),
                'max_watts': activity.get('max_watts'),
                'weighted_average_watts': activity.get('weighted_average_watts'),
                'kilojoules': activity.get('kilojoules'),
                'device_watts': activity.get('device_watts'),
                'has_heartrate': activity.get('has_heartrate'),
                'average_heartrate': activity.get('average_heartrate'),
                'max_heartrate': activity.get('max_heartrate'),
                'heartrate_opt_out': activity.get('heartrate_opt_out'),
                'display_hide_heartrate_option': activity.get('display_hide_heartrate_option'),
                'elev_high': activity.get('elev_high'),
                'elev_low': activity.get('elev_low'),
                'upload_id': activity.get('upload_id'),
                'external_id': activity.get('external_id'),
                'from_accepted_tag': activity.get('from_accepted_tag'),
                'pr_count': activity.get('pr_count'),
                'total_photo_count': activity.get('total_photo_count'),
                'has_kudoed': activity.get('has_kudoed'),
                'suffer_score': activity.get('suffer_score')
            }
            
            # Add map data if available
            if activity.get('map'):
                processed_activity.update({
                    'map_id': activity['map'].get('id'),
                    'map_summary_polyline': activity['map'].get('summary_polyline'),
                    'map_resource_state': activity['map'].get('resource_state')
                })
            
            processed_data.append(processed_activity)
            
        return pd.DataFrame(processed_data)

def main():
    # Replace with your access token
    access_token = ""
    
    fetcher = StravaActivityFetcher(access_token)
    
    print("Fetching activities...")
    activities = fetcher.get_activities()
    
    if activities:
        df = fetcher.process_activities(activities)
        
        # Basic statistics
        print("\nActivity Summary:")
        print(f"Total activities: {len(df)}")
        print("\nActivities by type:")
        print(df['type'].value_counts())
        
        print("\nTotal distance by activity type (km):")
        print(df.groupby('type')['distance'].sum().round(2))
        
        # Save to CSV
        output_file = f"strava_activities_{datetime.now().strftime('%Y%m%d')}.csv"
        df.to_csv(output_file, index=False)
        print(f"\nData saved to {output_file}")
        
        # Display most recent activities
        recent_cols = ['name', 'type', 'distance', 'moving_time', 'average_speed', 
                      'average_heartrate', 'start_date_local']
        print("\nMost recent activities:")
        print(df[recent_cols].head())

if __name__ == "__main__":
    main()
