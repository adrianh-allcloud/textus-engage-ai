# June Updates: Salesforce Integration Version 4.0

Source: https://docs.textus.com/en/articles/11517991-june-updates-salesforce-integration-version-4-0

---

# Salesforce Integration Version 4.0

We are thrilled to introduce the newest version of our Salesforce integration, designed to streamline and automate the way your team connects with leads and customers. With new features like contact sync, embedded messenger, SMS-enabled automated workflows, and batch note logging, you can drive personalized engagement directly from Salesforce like never before.

What’s new in Salesforce Version 4.0:

* **Embedded messenger within Salesforce:** You can now send and receive text messages from TextUs Messenger component within Salesforce, allowing you to engage with prospects and customers without leaving your CRM.
* **Automatically sync contacts and leads:** Contact syncing automatically imports Contacts and Leads from Salesforce into TextUs, so you can view the most up-to-date contact information to personalize your messages with confidence.
* **Add SMS to Salesforce automated workflows:** Drive engagement with personalized messaging by building SMS into your Salesforce automated workflows with Flow Builder.
* **Log conversations in batches:** Consolidate conversation records with batch note logging for more cohesive notes that are easier to review.

To learn more about how to set up and use these new features, see our [Salesforce](https://docs.textus.com/en/collections/6974998-salesforce) documentation.

**Note**: If you’re already using a previous version of our Salesforce integration, to switch to Version 4.0 you must do the following:

1. Download [TextUs for Salesforce Version 4.0 on Salesforce AppExchange](https://appexchange.salesforce.com/appxListingDetail?listingId=21a4b1d4-ae56-4a18-a2d7-9de051f13576).
2. In your settings, make sure your API key and account slug are added and up-to-date.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1557819710/14a24fd77164f2cac7e34c99c279/SF.gif?expires=1779768000&signature=eb0a79c8b13c525114a640959178603f1d3bdd3eb1e0611fd7adc034dcc5d9f4&req=dSUiEcF%2FlIZeWfMW1HO4zUbRR%2FDFrIxfMdQuXg5cKmkQy5hpnMplD91FQ5QL%0AhllTg7abPCX0c9u9Efo%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1557819710/14a24fd77164f2cac7e34c99c279/SF.gif?expires=1779768000&signature=eb0a79c8b13c525114a640959178603f1d3bdd3eb1e0611fd7adc034dcc5d9f4&req=dSUiEcF%2FlIZeWfMW1HO4zUbRR%2FDFrIxfMdQuXg5cKmkQy5hpnMplD91FQ5QL%0AhllTg7abPCX0c9u9Efo%3D%0A)

# Export user and account information

Organization admins can now export user and account information directly from your TextUs Team Management settings. Just click export and we’ll send a CSV file to you by email. This feature also allows you to schedule regularly occurring exports in order to stay up-to-date on the users and accounts within your organization.

To learn more about how to export a list of all users on an account, please see [Export user information](https://docs.textus.com/en/articles/11541775-export-user-information). For how to export a list of all accounts within an organization, see [Export account information](https://docs.textus.com/en/articles/11541789-export-account-information).

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1564399881/3cf89847144148fe1854f91ef2c2/export.gif?expires=1779768000&signature=0e8fb800afd4ce238341d35de6f221bdb5ec4627a7af8102dfc4123437d396be&req=dSUhEsp3lIlXWPMW1HO4zZZzQolXZzZBoVnwVokj%2B5xYNBZBTWlP463r1Lo%2B%0AjlMeMVNxJfmFlbLvys0%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1564399881/3cf89847144148fe1854f91ef2c2/export.gif?expires=1779768000&signature=0e8fb800afd4ce238341d35de6f221bdb5ec4627a7af8102dfc4123437d396be&req=dSUhEsp3lIlXWPMW1HO4zZZzQolXZzZBoVnwVokj%2B5xYNBZBTWlP463r1Lo%2B%0AjlMeMVNxJfmFlbLvys0%3D%0A)

# Duplicate contact management during import

We’ve updated our contact import process in order to prevent the creation of duplicate contact records, keeping your contact data clean and consistent. If a duplicate phone number is found while importing via CSV upload or Find Numbers, we will now do the following:

* Notify the user that a duplicate contact has been found in the import list.
* Update the existing contact record with any new information from the duplicate record. Imported data will update current fields. If there is no new information in a given field, the existing information in that field will be preserved.
* Add any new tags from the duplicate record to the tags already on the existing record. No existing tags will be overwritten or removed.
* Provide a list of all contacts that have been updated once the import is complete. This list is separate from the list of all newly created contacts.

**Note**: This change does not affect duplicate contacts that have already been created from previous imports. We are working to expand our duplicate contact management options for existing contacts, but this feature currently only prevents new duplicate contacts from being created.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1566693726/91982bc81ef5b5f0d739fc3a1a80/AD_4nXeiuomGUe_6xb3id46dySmuD-akGtguIQWvEmHliQ2pxwfO_hHzB4OalQ15M5N_KWm5oHvuRz17ibqusLkhAwKjTCFVGCy_PN85ZfqfuIh7fZ7scU5oiFNsE3z7ONPbXNEVzcgIZw?expires=1779768000&signature=9e99dd391d7482941095c53fd8f76db4195d16fbcc8970ba79d37a8989fd03cf&req=dSUhEM93noZdX%2FMW1HO4zdlYr7EQS22V2CfWD3NcmUcmORgOwWKFuVgu1BHE%0AMFIwuKJppz%2F4sVAKvGs%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1566693726/91982bc81ef5b5f0d739fc3a1a80/AD_4nXeiuomGUe_6xb3id46dySmuD-akGtguIQWvEmHliQ2pxwfO_hHzB4OalQ15M5N_KWm5oHvuRz17ibqusLkhAwKjTCFVGCy_PN85ZfqfuIh7fZ7scU5oiFNsE3z7ONPbXNEVzcgIZw?expires=1779768000&signature=9e99dd391d7482941095c53fd8f76db4195d16fbcc8970ba79d37a8989fd03cf&req=dSUhEM93noZdX%2FMW1HO4zdlYr7EQS22V2CfWD3NcmUcmORgOwWKFuVgu1BHE%0AMFIwuKJppz%2F4sVAKvGs%3D%0A)

---

Related Articles

[How to set up the Salesforce integration](https://docs.textus.com/en/articles/8594078-how-to-set-up-the-salesforce-integration)[How to use custom metadata included in your Salesforce integration](https://docs.textus.com/en/articles/8594131-how-to-use-custom-metadata-included-in-your-salesforce-integration)[Troubleshoot note logging in Salesforce](https://docs.textus.com/en/articles/8681197-troubleshoot-note-logging-in-salesforce)[How to use the TextUs Salesforce integration](https://docs.textus.com/en/articles/8729112-how-to-use-the-textus-salesforce-integration)[How to add the TextUs embedded window in Salesforce](https://docs.textus.com/en/articles/11511091-how-to-add-the-textus-embedded-window-in-salesforce)
