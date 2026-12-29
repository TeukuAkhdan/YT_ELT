import os

from airflow import DAG
import pendulum
from datetime import datetime, timedelta
from Scripts.video_stats import extract_video_data, get_playlist_id, get_video_ids, save_to_json
from airflow.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from docker.types import Mount
from Scripts.helpers.dwh import staging_table, core_table

# Define the local timezone for the DAG
local_tz = pendulum.timezone("Asia/Jakarta")


default_args = {
    "owner": "akhdan",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "email": ["akkhdansyah@outlook.com"],
    "retries": 3,
    "retry_delay": timedelta(minutes=1),
    "start_date": datetime(2025, 1, 1, tzinfo=local_tz),
    # "end_date": datetime(2030, 12, 31, tzinfo=local_tz),
}

with DAG(
    dag_id="produce_json",
    default_args=default_args,
    description='Extract Youtube Data using DockerOperator',
    max_active_runs=1,
    dagrun_timeout=timedelta(hours=1),
    schedule="0 14 * * *",  # Run daily at 14:00 UTC (21:00 WIB)
    catchup=False,
) as dag:
    # Define task
    
    ## Ini dijalankan ketika Script disetiap function menggunakan @task decorator, sehingga tidak perlu menggunakan PythonOperator lagi
    # playlist_id = get_playlist_id()
    # video_ids = get_video_ids(playlist_id)
    # extract_data = extract_video_data(video_ids)
    # save_to_json_task = save_to_json(extract_data)

    # # ini menjalankan PythonOperator untuk setiap function yang ada di video_stats.py
    # playlist_id = PythonOperator(
    #     task_id="get_playlist_id",
    #     python_callable=get_playlist_id,
    # )

    # video_ids = PythonOperator(
    #     task_id="get_video_ids",
    #     python_callable=get_video_ids,
    #     op_args=[playlist_id.output],  # Pass the output of get_playlist_id to get_video_ids
    # )
    # extract_data = PythonOperator(
    #     task_id="extract_video_data",
    #     python_callable=extract_video_data,
    #     op_args=[video_ids.output],  # Pass the output of get_video_ids to extract_video_data
    # )
    # save_to_json_task = PythonOperator(
    #     task_id="save_to_json",
    #     python_callable=save_to_json,
    #     op_args=[extract_data.output],  # Pass the output of extract_video_data to save_to_json
    # )

    # # Docker Operator
    extract_youtube_data = DockerOperator(
        task_id="extract_youtube_data",
        image="yt-extractor:1.0.0",
        command="python Scripts/video_stats.py",
        docker_url="unix://var/run/docker.sock",

        private_environment={
            "API_KEY": os.environ["API_KEY"],
            "CHANNEL_HANDLE": os.environ["CHANNEL_HANDLE"],
        },

        mounts=[
            Mount(
                source=os.environ["YT_DATA_HOST_PATH"],
                target="/app/data",
                type="bind",
            )
        ],

        mount_tmp_dir=False,
        force_pull=False,
        do_xcom_push=False,
    )
    
    trigger_update_db = TriggerDagRunOperator(
        task_id="trigger_update_db",
        trigger_dag_id="update_db",
        wait_for_completion=False,
    )

    # Task dependencies
    extract_youtube_data >> trigger_update_db

    # # Define dependencies
    # extract_youtube_data

# =====================================================
# DAG 2: DATA WAREHOUSE PIPELINE
# =====================================================

with DAG(
    dag_id="update_db",
    default_args=default_args,
    description="Load and transform data into staging and core schemas",
    max_active_runs=1,
    dagrun_timeout=timedelta(hours=1),
    schedule=None,
    catchup=False,
) as update_db_dag:

    load_staging = PythonOperator(
        task_id="load_staging",
        python_callable=staging_table,
    )

    load_core = PythonOperator(
        task_id="load_core",
        python_callable=core_table,
    )

    # Task dependencies
    load_staging >> load_core