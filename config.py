import re

BANK_CONFIG = {
    "Scotia":{
        "line_regex" : re.compile(r"^\d{3}\s+([A-Za-z]{3}\s?\d{1,2})\s+([A-Za-z]{3}\s?\d{1,2})\s+(.*?)\s+(\d+\.\d{2}\-?)$"),#^startswith 3 digits
        "columns" : ["Transaction Date", "Posted Date", "Details", "Amount" ]
        
    },
    "Cibc":{
        "line_regex" : re.compile(r"^([A-Za-z]{3}\s?\d{1,2})\s+([A-Za-z]{3}\s?\d{1,2})\s+(.*?)\s+(\d+\.\d{2}\-?)$"), #^startswith 3 letters
        "columns" : ["Transaction Date", "Posted Date", "Details", "Amount" ]
        
    },
    
}