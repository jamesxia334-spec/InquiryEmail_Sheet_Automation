/**
 * Smart Triage Workflow for XXX
 * 1. Search for emails from the last 2 minutes without the 'Readed_by_AI' label.
 * 2. Send to GCP for AI analysis.
 * 3. If it's a valid inquiry: Mark as READED and add 'Processed_by_AI' label.
 * 4. Always add 'Readed_by_AI' to prevent duplicate processing.
 */
function autoSmartTriage() {
  // === CONFIGURATION ===
  // IMPORTANT: Replace this with your actual GCP Cloud Function URL
  var cloudFunctionUrl = ""; 
  var SYSTEM_LABEL = "Readed_by_AI";
  var BUSINESS_LABEL = "Processed_by_AI";

  // Gate 1 (Gmail API Search): 
  // Find emails in the inbox, received within the last day, that do NOT have the system label.
  // (Using newer_than:1d reduces the initial query load before the precise minute check).
  var searchQuery = "label:inbox newer_than:1d -label:" + SYSTEM_LABEL;
  var threads = GmailApp.search(searchQuery);

  if (threads.length === 0) {
    Logger.log("No new emails match the base criteria.");
    return;
  }

  // Retrieve or create the necessary labels
  var readedLabel = GmailApp.getUserLabelByName(SYSTEM_LABEL) || GmailApp.createLabel(SYSTEM_LABEL);
  var processedLabel = GmailApp.getUserLabelByName(BUSINESS_LABEL) || GmailApp.createLabel(BUSINESS_LABEL);

  // Get current timestamp and define the 2-minute threshold in milliseconds
  var currentTime = new Date().getTime();
  var twoMinutesInMs = 2 * 60 * 1000;

  for (var i = 0; i < threads.length; i++) {
    var messages = threads[i].getMessages();
    var lastMessage = messages[messages.length - 1]; 
    
    // Gate 2 (JavaScript Time Validation):
    var messageTime = lastMessage.getDate().getTime();
    var ageInMs = currentTime - messageTime;
    
    // [Core AND Logic]: If the email is older than 2 minutes...
    if (ageInMs > twoMinutesInMs) {
      // ...ignore it entirely. Do not read the body, do not call the API, do not add labels.
      Logger.log("Skipped: Email is older than 2 minutes.");
      continue; 
    }

    // ==========================================
    // Only emails that are BOTH [Unlabeled] AND [< 2 Minutes Old] reach this point
    // ==========================================
    Logger.log("Processing fresh email: " + lastMessage.getSubject());
    
    var payload = {
      'text': lastMessage.getPlainBody()
    };

    var options = {
      'method' : 'post',
      'contentType': 'application/json',
      'payload' : JSON.stringify(payload),
      'muteHttpExceptions': true
    };
    
    try {
      // Dispatch payload to GCP for AI classification
      var response = UrlFetchApp.fetch(cloudFunctionUrl, options);
      var result = JSON.parse(response.getContentText());

      // Execute business logic based on AI response
      if (result.is_inquiry === true) {
        threads[i].markRead(); 
        threads[i].addLabel(processedLabel); 
      } 
      
      // Ensure idempotency: Always apply the system label to prevent reprocessing
      threads[i].addLabel(readedLabel);

    } catch(e) {
      Logger.log("Error processing thread: " + e);
    }
  }
}