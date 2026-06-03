import pdfplumber
import pandas as pd
import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials


from config import BANK_CONFIG
SCOPES = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
SHARED_USERS = ['steffimic16@gmail.com','rohanfrancis2k@gmail.com']
PRIMARY_OWNER = 'steffimic16@gmail.com'
SPREADSHEET_ID = "1etjSj8NIGbwb_h_tNLpHA3IPAjc3TMiEyFV871JJg8g"

class StatementParser:
    def __init__(self, config_name):
        config = BANK_CONFIG.get(config_name)
        if not config:
            raise ValueError(f"Statement of '{config_name}' not found")
        self.regex = config["line_regex"]
        self.columns = config["columns"]

    def parse(self, pdf_path):
        transactions = []

        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                
                if not text:
                    continue
                print(f"Text is {text}")
                for line in text.split("\n"):
                    clean_line = line.strip()

                    match = self.regex.match(clean_line)
                    #print(f"Matches are \n {match}")
                    if match:
                        groups = match.groups()
                        record = dict(zip(self.columns,groups))
                        transactions.append(record)
            
        df = pd.DataFrame(transactions)

        # if not df.empty and"Amount" in df.columns:
        #     df["Am"]

        return df


def process_statement(statement_path, transaction_config):

    parser = StatementParser(config_name=transaction_config['bank_selection'])
    
    df = parser.parse(statement_path)
    
    df.insert(0, "Statement Period", transaction_config["period"])
    df.insert(0, "Account Owner", transaction_config["user_name"])
    df.insert(0, "Bank Name", transaction_config["bank_selection"])
    creds = ServiceAccountCredentials.from_json_keyfile_name("creds-google-json.json",SCOPES)
    client = gspread.authorize(creds)

    
    # spreadsheet_name = "Family-Finance-Ledger"

    # try:
    #     spreadsheet = client.open(spreadsheet_name
    #                     )
    # except gspread.exceptions.SpreadsheetNotFound:
    #     print(f" {spreadsheet_name} not found")
    #     spreadsheet = client.create(spreadsheet_name)

    #     try:
    #         spreadsheet.share(PRIMARY_OWNER, perm_type='user', role='owner', transfer_ownership=True)
    #         print(f"Success! Ownership transferred to {PRIMARY_OWNER}")
    #     except Exception as owner_error:
    #         # Fallback to editor if your Google Workspace domain blocks outbound transfers
    #         spreadsheet.share(PRIMARY_OWNER, perm_type='user', role='editor')
    #         print(f"Direct transfer failed due to account type restrictions. Set as Editor instead. Error: {owner_error}")
    #     for email in SHARED_USERS:
    #         try:
    #             spreadsheet.share(email, perm_type='user',role='editor')
    #             print('shared successfully')
    #         except Exception as e:
    #             print(f"Could not share with {email}. Error {e}")
    

    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    
    target_tab_name= transaction_config["period"]
    try:
        worksheet = spreadsheet.worksheet(target_tab_name)
    except gspread.exceptions.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title = target_tab_name, rows =1000, cols=10)
        worksheet.append_row(df.columns.tolist())

        # Auto-remove the default empty 'Sheet1'
        try:
            default_sheet = spreadsheet.worksheet("Sheet1")
            spreadsheet.del_worksheet(default_sheet)
        except Exception:
            pass

    transaction_matrix = df.values.tolist()
    print(f"Transaction matrix \n {transaction_matrix}")
    worksheet.append_rows(transaction_matrix, value_input_option="USER_ENTERED")
    return df


# if __name__ == "__main__":
#     print("In init")
#     process_statement("Cibc-statement-may-2026.pdf","Cibc")
