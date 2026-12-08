from common.database import close_db_connection, get_db_connection

def boq_transformations_cables(project_name):
    """ Gets cable data from the main database and returns a dictionary with the quantity in meters for each type of cable, the 10 longest DC cables and the number of ducts for each type. """
    conn = get_db_connection(read_only=True)
    try:
        cable_data = conn.sql(
            "SELECT layer, start_x, start_y, end_x, end_y, length FROM cad_entities WHERE project_name= ? AND (layer ILIKE '%vala%' OR layer ILIKE '%cabo%' OR layer ILIKE '%eletroduto%' OR layer ILIKE '%ductbank%')",
            params=[project_name],
        )

        cable_filters = [
            ("AC Cables", "layer LIKE 'EMF_bt_vala_btca_%xC'"),
            ("DC Cables", "layer = 'EMF_cabo_solar_negativo' OR layer = 'EMF_cabo_solar_positivo'"),
            ("DC Ducts", "layer LIKE 'EMF_bt_eletroduto_%S'"),
            ("DC Trenches", "layer LIKE 'EMF_vala%' OR layer LIKE 'EMF_DC_vala%'"),
            ("AC Crossings", "layer LIKE 'EMF_bt_%ductbank%'")
        ]

        subsets = {}
        processed_cable_data = {}
        for sheet_name, layer_filter in cable_filters:
            subset = cable_data.filter(layer_filter)
            subsets[sheet_name] = subset
            grouped = subset.aggregate("layer, SUM(length) AS total_length", "layer").order("layer")
            processed_cable_data[sheet_name] = grouped.fetchdf().to_dict(orient='records')

        processed_cable_data['Longest DC Cables'] = subsets['DC Cables'].order("length DESC").limit(
            10).fetchdf().to_dict(orient='records')
        processed_cable_data['Qtd. DC Ducts'] = subsets['DC Ducts'].aggregate("layer, COUNT(layer) AS count",
                                                                              "layer").order(
            "count DESC").fetchdf().to_dict(orient='records')

    finally:
        close_db_connection(conn)

    return processed_cable_data