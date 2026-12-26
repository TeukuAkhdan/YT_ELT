from airflow import DAG
import pendulum
from datetime import datetime, timedelta
from api.video_stats import extract_video_data, get_playlist_id, get_video_ids, save_to_json

# Define the local timezone for the DAG
local_tz = pendulum.timezone("Asia/Jakarta")


default_args = {
    "owner": "akhdan",
    "depends_on_past": False,
    "email_on_failure": True,
    "email_on_retry": False,
    "email": ["akkhdansyah@outlook.com"],
    # "retries": 1,
    # "retry_delay": timedelta(minutes=5),
    "start_date": datetime(2025, 1, 1, tzinfo=local_tz),
    # "end_date": datetime(2030, 12, 31, tzinfo=local_tz),
}

with DAG(
    dag_id="produce_json",
    default_args=default_args,
    description='DAG to produce JSON file with raw data from YouTube API',
    max_active_runs=1,
    dagrun_timeout=timedelta(hours=1),
    schedule="0 14 * * *",  # Run daily at 14:00 UTC (21:00 WIB)
    catchup=False,
) as dag:
    # Define task
    playlist_id = get_playlist_id()
    video_ids = get_video_ids(playlist_id)
    extract_data = extract_video_data(video_ids)
    save_to_json_task = save_to_json(extract_data)

    # Define dependencies
    playlist_id >> video_ids >> extract_data >> save_to_json_task
