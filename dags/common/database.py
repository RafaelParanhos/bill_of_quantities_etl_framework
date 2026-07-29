from airflow.sdk.bases.hook import BaseHook
import os
import duckdb
from datetime import datetime

def get_db_connection(read_only=False):
    """ Auxiliary function for connecting to DB """
    conn_id = "duckdb_default"
    hook = BaseHook.get_connection(conn_id)

    base_path = hook.host
    db_name = "pv_projects.duckdb"
    db_path = os.path.join(base_path, db_name)
    return duckdb.connect(db_path, read_only=read_only)

def close_db_connection(conn):
    """ Auxiliary function for closing DB """
    if conn:
        conn.close()



def load_to_duckdb(data, project_name, rewrite=True):
    """ Loads PV project into main database """
    conn = get_db_connection()
    try:
        import pandas as pd
        df = pd.DataFrame(data)

        df['project_name'] = project_name
        df['ingestion_timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        all_columns = [
            'project_name', 'type', 'layer', 'handle', 'name',
            'start_x', 'start_y', 'end_x', 'end_y', 'length',
            'center_x', 'center_y', 'radius', 'major_radius',
            'X', 'Y', 'rotation',
            'PRK', 'UFV', 'PST', 'INV', 'EFX', 'STR', 'GRP',
            'QBT', 'DSJ', 'PVM',
            'ingestion_timestamp',
            'color'
        ]

        for col in all_columns:
            if col not in df.columns:
                df[col] = None

        if 'ITS' in df.columns and 'PST' in df.columns:
            # Fill PST with ITS values where PST is null/empty
            df['PST'] = df['PST'].fillna(df['ITS'])

        df = df[all_columns]

        conn.register("df_temp", df)
        conn.execute("""
                    CREATE TABLE IF NOT EXISTS cad_entities (
                        project_name VARCHAR,
                        type VARCHAR,
                        layer VARCHAR,
                        handle VARCHAR,
                        name VARCHAR,
                        start_x FLOAT,
                        start_y FLOAT,
                        end_x FLOAT,
                        end_y FLOAT,
                        length FLOAT,
                        center_x FLOAT,
                        center_y FLOAT,
                        radius FLOAT,
                        major_radius FLOAT,
                        X FLOAT,
                        Y FLOAT,
                        rotation FLOAT,
                        PRK VARCHAR,
                        UFV VARCHAR,
                        PST VARCHAR,
                        INV VARCHAR,
                        EFX VARCHAR,
                        STR VARCHAR,
                        GRP VARCHAR,
                        QBT VARCHAR,
                        DSJ VARCHAR,
                        PVM VARCHAR,
                        ingestion_timestamp TIMESTAMP,
                        color VARCHAR
                    )
                     """)

        conn.execute("BEGIN TRANSACTION")

        try:
            existing = conn.execute("SELECT COUNT(DISTINCT project_name) FROM cad_entities WHERE project_name = ?",
                                    [project_name]).fetchone()[0]
            if existing > 0 and rewrite:
                print(f"Project {project_name} already exists")
                conn.execute("DELETE FROM cad_entities WHERE project_name = ?", [project_name])
                print(f"Removed existing data for project: {project_name}")
            elif existing > 0 and not rewrite:
                print(f"Project {project_name} already exists")
                print(f"Inserting more data for project: {project_name}")

            conn.execute("INSERT INTO cad_entities SELECT * FROM df_temp")

            conn.execute("COMMIT")
            print("Successfully loaded project")
            exit_code = 0

        except Exception as e:
            conn.execute("ROLLBACK")
            print(f"Failed to load project: {project_name}: {e}")
            raise

        print(f"Loaded {len(df)} entities for project: {project_name}")
        print("Don't forget to close connection.")
    finally:
        close_db_connection(conn)

    return exit_code