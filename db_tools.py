import pandas as pd
import sys
sys.path.append('..')
from config import *

def getAllContactsWithIds(cursor):
    table_query = '''
    SELECT 
        cf.contact_id,
        CONCAT(TRIM(cf.first_name), ' ', TRIM(cf.last_name)) AS contact_name
    FROM contacts_fresh cf;
    '''
    cursor.execute(table_query)
    rows = cursor.fetchall()
    column_names = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(rows, columns=column_names)
    return df