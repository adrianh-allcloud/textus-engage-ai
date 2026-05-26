# How to use the TextUs Greenhouse integration

Source: https://docs.textus.com/en/articles/9613576-how-to-use-the-textus-greenhouse-integration

---

The TextUs integration for Greenhouse includes the following features:

* Send and receive two-way text messages and campaigns to candidates in Greenhouse using the TextUs Chrome extension.
* Automatic import of candidate records from Greenhouse into TextUs.
* Automatic syncing and display of Greenhouse candidate data such as job ID, candidate status, job stage, and more in TextUs.
* Log your team’s text conversations in TextUs back to Greenhouse candidate records.

# **Automatic contact sync with Greenhouse**

After you have finished [setting up your Greenhouse V3 integration](https://docs.textus.com/en/articles/9574418-how-to-set-up-the-greenhouse-v3-integration), TextUs will automatically initiate a contact sync. This will import all candidate records from your Greenhouse account into your TextUs account. Each candidate will be added as a new contact that includes their name, phone number, email, candidate ID, and application ID. If a candidate already has an existing contact record within TextUs, all Greenhouse information will be added to that existing contact and no new contact will be created.

**Note**: The length of time it will take for TextUs to complete this initial contact sync varies depending on the amount of candidate records in Greenhouse. For best results, we recommend setting up the integration at the end of a workday and beginning use the following day.

After this initial process, TextUs will continuously sync information from Greenhouse and update the relevant contacts if there are any changes to the fields that were previously imported.

# **How to use the TextUs Chrome extension with Greenhouse**

The TextUs Chrome extension allows you to send and receive text messages and campaigns to candidates right from your Greenhouse instance.

To take advantage of these features, you’ll first need to download and install the [TextUs Chrome extension](https://chromewebstore.google.com/detail/textus-chrome-extension/hjnjkiddcmpamechmdjonecfjckboean) in your Chrome web browser. For more information, see [Install the TextUs Chrome extension](https://docs.textus.com/en/articles/8594352-install-the-textus-chrome-extension).

## **Supported Pages**

The TextUs Chrome extension supports Candidate records and Job pages in Greenhouse.

## **Find and message contacts with the Find Numbers feature**

The **Find Numbers** feature extracts any name and phone number information on Greenhouse Candidate pages. To use this feature, open the Candidate record of the contact you'd like to import and make sure the Candidate details tab is open. If this tab is not already open by default, click the **Candidate** icon on the top of the right side menu to open it. Then select the **Find Numbers** icon from the top bar of the TextUs Chrome Extension to import the contact.

After the import is complete, all added contact information is displayed on the **Imported Contacts** page of the extension. From this page, you can use batch actions to send targeted text messages, campaigns, or enroll contacts in a sequence (available with Automation licenses only).

### Find Numbers from a Candidate record

To import an individual Greenhouse candidate, complete the following steps:

1. Login to your Greenhouse account.
2. Click **Candidates** on the top menu bar.
3. Click the name of the candidate you’d like to import to open their Candidate record.
4. Open the TextUs Chrome extension side panel and click the **Find Numbers** icon.

[![](https://downloads.intercomcdn.com/i/o/1155083161/82f757e2cea14077d8b37e19/greenhousefind.png?expires=1779768000&signature=a396c448c8b667ff2e46844766698ae4df3a3ab014a5c29311eacda06e712179&req=dSEiE8l2noBZWPMW1HO4zSTw6TdihSpzIyDPe45X6JN3e6eosaloptf7N%2BOm%0AgScmsbUJv%2BwZqyVxbWs%3D%0A)](https://downloads.intercomcdn.com/i/o/1155083161/82f757e2cea14077d8b37e19/greenhousefind.png?expires=1779768000&signature=a396c448c8b667ff2e46844766698ae4df3a3ab014a5c29311eacda06e712179&req=dSEiE8l2noBZWPMW1HO4zSTw6TdihSpzIyDPe45X6JN3e6eosaloptf7N%2BOm%0AgScmsbUJv%2BwZqyVxbWs%3D%0A)

Note: If Find Numbers isn't working, ensure that the Candidate details tab is expanded as shown in the image above. To expand the tab if it is not shown by default, click the **Candidate** icon on the top of the right side menu.

### Find Numbers from a Job

Note: Find Numbers from a Job is only supported in the new TextUs Chrome extension. Users of the legacy TextUs Next Extension will not be able to access it. To download the latest extension, please see [Install the TextUs Chrome extension](https://docs.textus.com/en/articles/8594352-install-the-textus-chrome-extension).

To import from the candidate pool for a job, complete the following steps:

1. Login to your Greenhouse account.
2. Click **Jobs** on the top menu bar.
3. Click the name of the job you’d like to import candidates from. This will open the Job Dashboard for that position.
4. Open the TextUs Chrome extension and click the **Find Numbers** icon.
5. Confirm which **Job** you would like to import candidates from using the dropdown menu.
6. Select which **Job stages** you would like to import. You can select any number of stages. Only candidates in these stages will be imported.
7. Click **Continue** in order to finish your import.

[![](https://downloads.intercomcdn.com/i/o/1175556046/be7ba724d7d51ac9240600d1/jobimport2.png?expires=1779768000&signature=51728f795246fdf527b84fb8d0319048d19ae7d096f05517c6a48c969a65cd66&req=dSEgE8x7m4FbX%2FMW1HO4zeKFCa45Jwnot%2B0tF5Vp%2Fbh%2F9v7Ie9n6Zu9rKk2M%0Aqw1G8ej%2F9zKJ5jg%2B0v4%3D%0A)](https://downloads.intercomcdn.com/i/o/1175556046/be7ba724d7d51ac9240600d1/jobimport2.png?expires=1779768000&signature=51728f795246fdf527b84fb8d0319048d19ae7d096f05517c6a48c969a65cd66&req=dSEgE8x7m4FbX%2FMW1HO4zeKFCa45Jwnot%2B0tF5Vp%2Fbh%2F9v7Ie9n6Zu9rKk2M%0Aqw1G8ej%2F9zKJ5jg%2B0v4%3D%0A)

# **View Greenhouse candidate details in TextUs**

Your Greenhouse integration automatically brings in key data about your candidate and displays this information inside of TextUs. This makes it easy to track your candidate’s journey through the interview process and view key data like their status, email, and application details as you communicate with them.

To view a candidate’s Greenhouse information within TextUs, complete the following steps:

1. Login to <https://next.textus.com>.
2. Click the **Contacts** tab.
3. Find the contact you’d like to view details for. Contacts that are linked to Greenhouse will have a blue **Linked to** ![](https://downloads.intercomcdn.com/i/o/1114617555/11e749bda63981362c5c8dce/icon.png?expires=1779894000&signature=59b48c93d52413ffe0d03e64166d13da38ccc25c2b3dd6a70f22ef22199f6cd0&req=dSEmEs9%2FmoRaXPMW3Hu4gUFZATBLB%2BXaGKyNv8Eivl7x9m%2F7U9qu9BNZNe4K%0ACQ%3D%3D%0A) icon to the right of the contact name.
4. Click on contact’s name or phone number to open the **Contact details** side panel.
5. Click the **Integration** tab.

In the **Greenhouse** section, you’ll be able to view a candidate’s Candidate ID, Application ID, Candidate status, Job, Job stage, and email address.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/2057542662/14a654f24ea307dbadaedd5131fe/integrationdetails.png?expires=1779768000&signature=b87b40f06a1253c50a9a6ce23744b657036de01163f3826d5d8f0bf32104214e&req=diAiEcx6n4dZW%2FMW1HO4zYcOIci83DanZkHnWjtLyC6YSosLtpJYv9a6%2FY2T%0ANcrUFX4VaGVI7Wvo68M%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/2057542662/14a654f24ea307dbadaedd5131fe/integrationdetails.png?expires=1779768000&signature=b87b40f06a1253c50a9a6ce23744b657036de01163f3826d5d8f0bf32104214e&req=diAiEcx6n4dZW%2FMW1HO4zYcOIci83DanZkHnWjtLyC6YSosLtpJYv9a6%2FY2T%0ANcrUFX4VaGVI7Wvo68M%3D%0A)

## **Update or remove Greenhouse information from TextUs contacts**

If you want to update a contact’s informationmanually or unlink them from the Greenhouse integration entirely, you can do so from the **Edit** **Contact** screen as described below.

### **Updating Candidate ID or Application ID**

To update a contact’s **Candidate ID** or **Application ID**, complete the following steps:

1. Click the **Contacts** tab.
2. Find the contact that you want to edit and click on their name or phone number to open the **Contact Details** popup.
3. Click the pencil icon to the right of their name to open the **Edit Contact** view.
4. Expand the **Greenhouse Details** section.
5. Expand the **Candidate ID** or **Application ID** dropdowns to see a list of all possible IDs for this contact.
6. Select the new Candidate ID or Application ID from the list.
7. Click **Save**.

**Note**: If there is an issue with our connection to Greenhouse, you’ll see “No IDs found, try again later.” If there are no other IDs for that candidate, you’ll see “No Duplicate IDs Found.”

### **Unlinking a Contact**

To unlink a contact so that they will no longer sync with Greenhouse, complete the following steps. Please note that this action is permanent and cannot be undone.

1. Click the **Contacts** tab.
2. Find the contact that you want to edit and click on their name or phone number to open the **Contact Details** popup.
3. Click the pencil icon to the right of their name to open the **Edit Contact** view.
4. Expand the **Greenhouse Details** section.
5. Click **Unlink**. You will see a confirmation screen asking you to confirm this action.
6. Click **Unlink** again to confirm. Remember, this action cannot be undone.

# **View conversation history in Greenhouse**

Your Greenhouse integration automatically logs all text conversations back to the corresponding Candidate records. This allows your team to keep track of TextUs conversations alongside all other actions that have occurred for each individual candidate.

You can view these logged messages on the **Activity Feed** tab of a Candidate record. Each note includes the message direction (inbound or outbound), message details, user details, and timestamps.

[![](https://downloads.intercomcdn.com/i/o/1114617396/57036df54b71298b204ba497/notelogging.png?expires=1779768000&signature=b31fcf0efc44ba09e72a7aa4e5777ee540c795cfac97a4bd21677a0147e971a7&req=dSEmEs9%2FmoJWX%2FMW1HO4zWAaXRMYaeSrKcbg9LEZqQc%2BUUmr8Pof3GVqJ3EO%0AXHW9czE8XNs%2FXETNZoM%3D%0A)](https://downloads.intercomcdn.com/i/o/1114617396/57036df54b71298b204ba497/notelogging.png?expires=1779768000&signature=b31fcf0efc44ba09e72a7aa4e5777ee540c795cfac97a4bd21677a0147e971a7&req=dSEmEs9%2FmoJWX%2FMW1HO4zWAaXRMYaeSrKcbg9LEZqQc%2BUUmr8Pof3GVqJ3EO%0AXHW9czE8XNs%2FXETNZoM%3D%0A)

If you have any questions or run into issues, don’t hesitate to reach out to our support team.

---

Related Articles

[Overview of the TextUs Chrome extension](https://docs.textus.com/en/articles/8594333-overview-of-the-textus-chrome-extension)[How to use the TextUs JobAdder integration](https://docs.textus.com/en/articles/8729041-how-to-use-the-textus-jobadder-integration)[How to use the TextUs Workday integration](https://docs.textus.com/en/articles/8729051-how-to-use-the-textus-workday-integration)[How to use the TextUs Erecruit integration](https://docs.textus.com/en/articles/8729079-how-to-use-the-textus-erecruit-integration)[How to use the TextUs LaborEdge integration](https://docs.textus.com/en/articles/8864029-how-to-use-the-textus-laboredge-integration)
