import os
import pandas as pd
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build
from db_tools import *
from config import *
import psycopg2

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/spreadsheets',]
SHEET_ID = os.getenv('SHEET_ID')
RANGE_NAME = os.getenv('RANGE_NAME')

def authenticate_services():
    credentials = service_account.Credentials.from_service_account_file('google_credentials.json',scopes=SCOPES)
    sheets_service = build('sheets', 'v4', credentials=credentials)
    return sheets_service

def create_connection():
    params = game_db_config()
    game_db_conn = psycopg2.connect(**params)
    game_db_cur = game_db_conn.cursor()
    return game_db_conn, game_db_cur

def update_google_sheet(dataframe, spreadsheet_id, sheet_name, sheets_service):
    try:
        sheets_metadata = sheets_service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
        sheet_names = [sheet['properties']['title'] for sheet in sheets_metadata.get('sheets', [])]

        if sheet_name not in sheet_names:
            body = {'requests': [{'addSheet': {'properties': {'title': sheet_name}}}]}
            sheets_service.spreadsheets().batchUpdate(spreadsheetId=spreadsheet_id, body=body).execute()
            print(f"Sheet '{sheet_name}' created.")
        else:
            print(f"Sheet '{sheet_name}' already exists.")
        
        data = [dataframe.columns.values.tolist()] + dataframe.values.tolist()
        range_name = f"{sheet_name}!A1:ZZ"
        sheets_service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='RAW',
            body={'values': data}
        ).execute()
        print("Data successfully updated in Google Sheet.")
    except Exception as e:
        print(f"Error updating Google Sheet: {e}")

def main():
    sheets_service = authenticate_services()
    dbConnection, dbCursor = create_connection()
    df = getAllContactsWithIds(dbCursor)
    dbCursor.close()
    dbConnection.close()
    update_google_sheet(df, SHEET_ID, RANGE_NAME, sheets_service)

if __name__ == '__main__':
    main()