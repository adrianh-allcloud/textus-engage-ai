# How to set up the Salesforce integration

Source: https://docs.textus.com/en/articles/8594078-how-to-set-up-the-salesforce-integration

---

The TextUs integration for Salesforce connects your TextUs accounts with your Salesforce instance so that you can do the following:

* Import phone numbers from Salesforce into TextUs using the TextUs Chrome extension.
* Send and receive text messages with contacts and leads in your Salesforce account using the TextUs web app, Chrome extension, or mobile app.
* Log your team’s text conversations back to Salesforce contact and lead records.

Advanced users can also customize their integration to send automated two-way text messages that are triggered by specific events, such as sending a follow-up text message after a lead has been contacted in Salesforce. For more information on advanced customization settings, see [Add automated text messages to your Salesforce flows](https://docs.textus.com/en/articles/8594090-add-automated-text-messages-to-your-salesforce-flows).

Once the integration is installed, users can add the TextUs conversation window as a custom component in order to send and receive messages directly from individual contact or lead records. For information on how to set up the TextUs embedded messenger window, please see How to add the [TextUs embedded window in Salesforce](https://docs.textus.com/en/articles/11511091-how-to-add-the-textus-embedded-window-in-salesforce).

**Supported Salesforce versions**

* Lightning Experience
* Classic view for Salesforce

# Getting started with your Salesforce integration

**Note**: Your Salesforce admin should complete the steps in this guide to ensure your integration has the correct account settings and permissions. This process should only need to be completed one time.

To integrate TextUs with your Salesforce instance and synchronize data between the two platforms, complete the following steps:

* [Step 1: Install the TextUs for Salesforce App](#h_b02ab7573b)
* [Step 2: Configure the TextUs for Salesforce App settings](#h_02cb34b047)
* [Step 3: Update task record fields](#h_51d7129167)
* [Step 4: Run TextUs batches](#h_47e7273b5f)
* [Step 5: Enable the Salesforce integration in TextUs](#h_c4e63a0539)

## Step 1: Install the TextUs for Salesforce App

To install the TextUs for Salesforce App in your Salesforce account, complete the following steps:

1. Go to the [TextUs for Salesforce page in the AppExchange](https://appexchange.salesforce.com/appxListingDetail?listingId=21a4b1d4-ae56-4a18-a2d7-9de051f13576) and click **Get It Now**.
2. Click **Log in to the AppExchange** and log in with your Salesforce credentials.
3. Enter your connected Salesforce account login and click **Install in Production**.
4. Read and accept the terms and conditions, then click **Confirm and Install**.
5. Click **Install for Admins Only**, then click **Install.**

Note: This installation may take several minutes to complete. After receiving your installation confirmation email from Salesforce, we recommend waiting about 5 additional minutes before proceeding to the next step.

## Step 2: Configure the TextUs for Salesforce App settings

Next, you need to configure the TextUs for Salesforce App settings in your Salesforce account:

1. On the **Setup** page, enter **Custom Settings** in the **Quick Find** search box.
2. On the **Custom Settings** page, locate the **TextUs Settings** label and click **Manage**. *If the resulting page does not display a list of settings as described in the next step, please see the note at the bottom of this section for how to proceed*.
3. Click **Edit** and update the following items:

   1. Update the **Activities Service Class** field to **ActivitiesServiceNext.**
   2. Add the **Account Slug.**
   3. Update both **Text Task Subject** fields to say **Sent Text**.
   4. Click the checkboxes for **Generate Outbound Activities for Users** and **Generate Inbound Activities for Users**.
   5. Update the **TextUs Contact Connect Class** field to **SOSLContactConnectNext.**
   6. Click the checkboxes for **Use Trigger for Text Activities** and **TextUs Next**.
   7. Update the **TextUs API endpoint** field to <https://next.textus.com/>
4. Click **Save**.

**Note**: If you do not see the above list of settings after completing Step 2, click the **New** button that sits above the line near the top of the page. This will be one of two **New** buttons on the screen — do not click the lower one (below the line) as it will result in incorrect organization permissions. Once the list displays, configure the settings as described in Steps 3 and 4 above.

## Step 3: Update task record fields

In some cases, user profiles in Salesforce may not have access to the **Type** field in task records. To verify that the **Type** field is visible for all profiles, complete the following steps:

1. Go to the **Setup > Object Manager** page and enter **Task** in the **Quick Find** search box.
2. Click **Task > Field & Relationships**.
3. Click the **Type** field label.
4. Click **Set Field-Level Security**.
5. Check that the **Visible** checkbox is selected for all profiles.
6. Make sure **Sent Text** is set to **Active**.
7. Click **Save**.

## Step 4: Run TextUs batches

Complete the steps below to run TextUs batches in Salesforce and sync your user’s text messages with their contact’s pages. If a TextUs contact exists as both a Contact and a Lead in Salesforce, by default they are matched with the Contact. To change this, please select whether to prioritize Contact or Lead records during this step.

1. On your TextUs App in Salesforce, click **TextUs Admin Settings**.
2. Under the **TextUs Batch Jobs** status menu, click **Start TextUs Batches**.
3. Select whether you'd like to prioritize Contacts or Lead record types while matching contacts.

## Step 5: Enable the Salesforce integration in TextUs

After you have completed the TextUs integration process in Salesforce, follow the steps below to enable your integration in the TextUs web app.

**Note**: Your Salesforce administrator should complete the steps in this section to ensure your integration has correct account settings and permissions. For Bullhorn Messaging customers, you can enable your Salesforce integration in the TextUs web app by logging into [next.textus.com](http://next.textus.com).

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. Click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View.**

4. Go to **Settings** > **Account Settings > Integrations**
5. Under **Available** integrations, find the Salesforce box and click **Connect**.
6. Click **Authorize**.

   * To test your integration in the sandbox environment before deploying it to production, click the **Connect to Sandbox Account** toggle.
7. Go to Salesforce and log in with your admin credentials.
8. On the **Allow Access** pop up window in Salesforce, click **Allow**.
9. The integration process is complete. Salesforce will now display under **Connected** on the **Integrations** page.

## Optional next steps

Your Salesforce integration with TextUs includes Apex components which you can use to send automated text messages through Process Builder. For more information, see the following articles:

* [Add automated text messages to your Salesforce flows](https://docs.textus.com/en/articles/8594090-add-automated-text-messages-to-your-salesforce-flows)
* [How to use custom metadata included in your Salesforce integration](https://docs.textus.com/en/articles/8594131-how-to-use-custom-metadata-included-in-your-salesforce-integration)
