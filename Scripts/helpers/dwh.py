from helpers.data_utils import get_conn_cursor, close_conn_cursor, create_schema, create_table, get_video_ids
from helpers.data_loading import load_data
from helpers.data_modification import insert_rows, update_rows, delete_rows
from helpers.data_transformation import transform_data

import logging 

logger = logging.getLogger(__name__)
table = 'yt_api'

def staging_table():
    schema = 'staging'

    conn, cur = None, None

    try:
        conn, cur = get_conn_cursor()

        YT_data = load_data()

        create_schema(schema)
        create_table(table)

        table_ids = get_video_ids(cur, schema)

        for row in YT_data:

            if len(table_ids) == 0:
                insert_rows(cur, conn, schema, row)

            else:
                if row['video_id'] in table_ids:
                    update_rows(cur, conn, schema, row)

        ids_in_json = {row['video_id'] for row in YT_data}

        ids_to_delete = set(table_ids) - ids_in_json

        if ids_to_delete:
             delete_rows(cur, conn, schema, ids_to_delete)
        
        logger.info(f"{schema} table updated completed")


    except Exception as e:
        logger.error(f'An error occured during the update of {schema} table: {e}')
        raise e
    
    finally:
        if conn and cur:
            close_conn_cursor(conn, cur)

def core_table():

    schema = 'core'
    conn, cur = None, None

    try:
        conn, cur = get_conn_cursor()

        create_schema(schema)
        create_table(table)

        table_ids = get_video_ids(cur, schema)
        
        current_video_ids = set()

        cur.execute(f"select * from stagging.{table}")

        rows = cur.fetchall()

        for row in rows:

            current_video_ids.add(row['Video_ID'])

            if len(table_ids) == 0:
                transform_row = transform_data(row)
                insert_rows(cur, conn, schema, transform_row)

            else:
                transform_row = transform_data(row)

                if transform_row['Video_ID'] in table_ids:
                    update_rows(cur, conn, schema, transform_row)
                else:
                    insert_rows(cur, conn, schema, transform_row)

        ids_to_delete = set(table_ids) - current_video_ids
        if ids_to_delete:
             delete_rows(cur, conn, schema, ids_to_delete)
        
        logger.info(f"{schema} table updated completed")


    except Exception as e:
        logger.error(f'An error occured during the update of {schema} table: {e}')
        raise e
    
    finally:
        if conn and cur:
            close_conn_cursor(conn, cur)