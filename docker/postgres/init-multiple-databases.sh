#!/bin/bash

set -e
set -u

function create_user_and_database() {
    local database="$1"
    local username="$2"
    local password="$3"

    echo "Creating user '$username' and database '$database'"

    psql -v ON_ERROR_STOP=1 \
        --username "$POSTGRES_USER" \
        --dbname postgres \
        -v db_name="$database" \
        -v db_user="$username" \
        -v db_password="$password" <<-EOSQL

        CREATE USER :"db_user" WITH PASSWORD :'db_password';
        CREATE DATABASE :"db_name" OWNER :"db_user";

EOSQL

    echo "User '$username' and database '$database' created successfully"
}

# Airflow Metadata Database
create_user_and_database \
    "$METADATA_DATABASE_NAME" \
    "$METADATA_DATABASE_USERNAME" \
    "$METADATA_DATABASE_PASSWORD"

# ELT Database
create_user_and_database \
    "$ELT_DATABASE_NAME" \
    "$ELT_DATABASE_USERNAME" \
    "$ELT_DATABASE_PASSWORD"

echo "All databases and users created successfully"