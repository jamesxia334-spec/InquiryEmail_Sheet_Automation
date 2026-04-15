import functions_framework
import google.generativeai as genai
import gspread
from google.oauth2.service_account import Credentials
import json
import traceback
from datetime import datetime

# =====================================================
# CONFIGURATION
# =====================================================

# 1. Gemini API Key
GEMINI_API_KEY = ""

# 2. Google Sheet URL
SHEET_URL = ""

# 3. Service Account JSON Credentials
SERVICE_ACCOUNT_CREDENTIALS = {

}


@functions_framework.http
def handle_inquiry(request):
    """
    HTTP Cloud Function to process incoming emails, classify them using AI,
    and log business inquiries to Google Sheets.
    """
    
    # 1. Handle CORS (Cross-Origin Resource Sharing)
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Max-Age': '3600'
        }
        return ('', 204, headers)

    headers = {'Access-Control-Allow-Origin': '*'}
    request_json = request.get_json(silent=True)
    
    # Extract email text from the incoming payload
    email_body = request_json.get('text', "") if request_json else ""

    if not email_body:
        return (json.dumps({"error": "No email body provided."}), 400, headers)

    try:
        # --- PHASE 1: AI Intent Analysis & Data Extraction ---
        genai.configure(api_key=GEMINI_API_KEY)
        
        # Initialize the model (using Flash for speed and cost-efficiency)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Core logic: Instruct the AI to act as a pre-sales filter
        prompt = f"""
        Analyze the following email for XXX.
        
        Task 1: Determine if this is a business inquiry (e.g., asking for a quote or custom case).
        Task 2: If NO (it is a personal email or spam), return EXACTLY this JSON: 
        {{"is_inquiry": false}}
        
        Task 3: If YES, extract the details and determine the "action_required" status.
        - If key information like dimensions or specific product details are missing, set action_required to: "Follow-up Needed: Missing [specify what is missing]"
        - If all essential information is clear, set action_required to: "Ready to Quote"
        
        Return the extracted data EXACTLY in this JSON format:
        {{
            "is_inquiry": true,
            "customer_name": "Extract sender name or output 'Unknown'",
            "product": "What product/case do they need?",
            "dimensions": "Extract size. If not mentioned, output 'MISSING'",
            "use_case": "What is the case used for?",
            "requirements": "Any special requests (waterproof, wheels, etc.)?",
            "action_required": "Evaluate status based on rules above"
        }}
        
        Email Text: {email_body}
        """
        
        # Generate the response from Gemini
        response = model.generate_content(prompt)
        
        # Clean the response to ensure valid JSON parsing
        json_str = response.text.replace('```json', '').replace('```', '').strip()
        data = json.loads(json_str)

        # --- PHASE 2: Logic Branching & Database Logging ---
        if data.get('is_inquiry') is True:
            # Setup Google Sheets authorization
            scopes = ["https://www.googleapis.com/auth/spreadsheets"]
            creds = Credentials.from_service_account_info(SERVICE_ACCOUNT_CREDENTIALS, scopes=scopes)
            client = gspread.authorize(creds)
            
            # Open the first sheet of the target Google Sheet
            sheet = client.open_by_url(SHEET_URL).sheet1
            
            # Generate the current timestamp
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")
            
            # Append data strictly matching the 7 columns in your Sheet: 
            # Date | Name | Product | Dimensions | Use Case | Requirements | Action Required
            sheet.append_row([
                current_date,
                data.get('customer_name', 'Not Specified'),
                data.get('product', 'Not Specified'),
                data.get('dimensions', 'MISSING'),
                data.get('use_case', 'Not Specified'),
                data.get('requirements', 'Not Specified'),
                data.get('action_required', 'Review Needed')
            ])
            
            # Return True to Apps Script to trigger the "Mark Read" and "Processed" label
            return (json.dumps({"is_inquiry": True, "status": "Logged to Sheet"}), 200, headers)
            
        else:
            # Not an inquiry (Personal or Spam)
            # Return False to Apps Script so it keeps the email UNREAD but tags it as Readed_by_AI
            return (json.dumps({"is_inquiry": False, "status": "Ignored"}), 200, headers)

    except Exception as error:
        # Capture and return any execution errors for debugging
        error_details = traceback.format_exc()
        return (json.dumps({"error": str(error_details)}), 500, headers)