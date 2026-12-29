from airflow.providers.postgres.hooks.postgres import PostgresHook
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv()

table = 'yt_api'


def get_conn_cursor():

    hook = PostgresHook(
        postgres_conn_id='postgres_db_yt_elt',
        database=os.getenv('ELT_DATABASE_NAME')
    )

    conn = hook.get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    return conn, cur

def close_conn_cursor(conn, cur):
    cur.close()
    conn.close()


def create_schema(schema):
    conn, cur = get_conn_cursor()

    schema_sql = f"CREATE SCHEMA IF NOT EXISTS {schema};"
    
    cur.execute(schema_sql)
    
    conn.commit()

    close_conn_cursor(conn, cur)


def create_table(schema):

    conn, cur = get_conn_cursor()

    if schema == 'staging':
        table_sql = f"""
        CREATE TABLE IF NOT EXISTS {schema}.{table} ( 
            "Video_ID" VARCHAR(11) PRIMARY KEY NOT NULL,
            "Video_Title" TEXT NOT NULL,
            "Upload_Date" TIMESTAMP NOT NULL,
            "Duration" VARCHAR(20) NOT NULL,
            "Video_Views" INT,
            "Likes_Count" INT,
            "Comments_Count" INT
            );
        """
    else:
         table_sql = f"""
                CREATE TABLE IF NOT EXISTS {schema}.{table} ( 
                    "Video_ID" VARCHAR(11) PRIMARY KEY NOT NULL,
                    "Video_Title" TEXT NOT NULL,
                    "Upload_Date" TIMESTAMP NOT NULL,
                    "Duration" VARCHAR(20) NOT NULL,
                    "Video_Views" INT,
                    "Likes_Count" INT,
                    "Comments_Count" INT
                    );
                """
    cur.execute(table_sql)
        
    conn.commit()

    close_conn_cursor(conn, cur)

def get_video_ids(cur, schema):

    cur.execute(f"""Select "Video_ID" from {schema}.{table}""")
    ids = cur.fetchall()

    video_ids = [row['Video_ID'] for row in ids]

    return video_ids


if __name__ == "__main__":
    from getpass import getpass

    os.environ["DWH_LOCAL"] = "1"
    os.environ["PGPASSWORD"] = getpass("PostgreSQL password: ")

    # Test schema dan table
    for schema in ["staging", "core"]:

        create_schema(schema)
        print(f"[SUCCESS] Schema {schema} created")

        create_table(schema)
        print(f"[SUCCESS] Table {schema}.yt_api created")

        conn, cur = get_conn_cursor()

        video_ids = get_video_ids(cur, schema)
        print(f"[SUCCESS] Video IDs: {video_ids}")

        close_conn_cursor(conn, cur)