from dags.common.database import close_db_connection, get_db_connection
import pandas as pd

def boq_transformations_structures(project_name):
    """ Gets structure data (tracker or fixed structure) from the main database and returns the number of structures. """
    conn = get_db_connection(read_only=True)
    try:
        structure_data = conn.sql(
            "SELECT layer, X, Y, FROM cad_entities WHERE project_name= ? AND (name ILIKE '%tracker%' OR name ILIKE '%string%')",
            params=[project_name],
        )
        structure_df = structure_data.fetchdf()
        structure_df['Line'] = round(structure_df['X'], 0)

        structure_df.sort_values(by=['Line', 'Y'], ascending=[True, False], inplace=True, ignore_index=True)

        # Different Lines
        condition1 = structure_df["Line"] != structure_df["Line"].shift()

        # Break in the Structure with no C type on the edges
        condition2 = (abs(structure_df["Y"] - structure_df["Y"].shift()) > 37.5)

        break_condition = condition1 | condition2
        structure_df['Group'] = break_condition.cumsum()

        number_of_structures = pd.DataFrame({'Number of Structures': max(structure_df['Group'])}, index=[0])
    finally:
        close_db_connection(conn)

    return number_of_structures.to_dict(orient='records')