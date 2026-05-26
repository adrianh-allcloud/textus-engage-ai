# Add automated text messages to your Salesforce flows

Source: https://docs.textus.com/en/articles/8594090-add-automated-text-messages-to-your-salesforce-flows

---

The TextUs integration for Salesforce allows Admins to build a custom record-triggered flow that automatically sends SMS text messages when a record in your Salesforce account is created, updated, or deleted using specific criteria.

**Note**: If you have Salesforce **Marketing Cloud Growth Edition**, you can use a Campaign Flow for this process instead of a record-triggered flow.

You will still need to create a message template and add elements to your flow in order to retrieve that template as well as the desired contacts. The subflow element and activation process will be the same as is described below.

# What’s a record-triggered flow?

Record-triggered flows are used to automatically perform actions in Salesforce behind the scenes when a record is changed in a specific way. Record-triggered flows consist of a **trigger**, at least one **criterion**, and at least one **action**. Simply put, the job of a record-triggered flow is, “If something happens, then do something else.” For more information on record-triggered flows, see the [Salesforce knowledge base](https://trailhead.salesforce.com/content/learn/modules/record-triggered-flows/build-a-record-triggered-flow).

# Build your record-triggered flow

**Note**: This process can only be done by an **Admin** within Salesforce.

## Create a message template

Before you create your flow, you'll first need to create a template for the message that you will send. This template will include the content of the message as well as the phone number that it will be sent from (called the "Sender Code" in Salesforce). To create this template record, complete the following steps.

1. Using the **App Launcher** in the top left corner, navigate to the **TextUs** App.
2. Click the **TextUs Message Template** tabat the top of the page. Click ‘**New.**’
3. In the **Sender Code** field, add the phone number your contacts or leads will receive the message from.
4. In the **Body** field, add the message you want your customers to receive.
5. If the message contains a link, you may want to check the **Shorten Links** box.
6. If desired, you can add an internal description in order to clarify what this template is for. This will not be sent to recipients of the template.
7. Click **Save**.
8. After saving, make note of the template's **Record Number**. You will need this when you build your flow.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1556450612/928b616ee1d4a3506426837659fa/template.png?expires=1779768000&signature=4c8a1686fd2922732d3762b2044b0e4dc7e0a6593530907aade27e804d35377c&req=dSUiEM17nYdeW%2FMW1HO4zWBI5g1mFvNYKQGSYmnSOvHRSocliADJ5shhUQcd%0AkkFumUzdITE0mVWC9Z4%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1556450612/928b616ee1d4a3506426837659fa/template.png?expires=1779768000&signature=4c8a1686fd2922732d3762b2044b0e4dc7e0a6593530907aade27e804d35377c&req=dSUiEM17nYdeW%2FMW1HO4zWBI5g1mFvNYKQGSYmnSOvHRSocliADJ5shhUQcd%0AkkFumUzdITE0mVWC9Z4%3D%0A)

## Create a new flow

Now that you've created your message template record, you're ready to create your flow. To do so, complete the following steps:

1. On the **Setup** page, enter **Flows** in the **Quick Find** search box, then select **Flows**.
2. Click **New Flow**.
3. Select **Start From Scratch** and then select **Record-Triggered Flow**.
4. Click **Create**.
5. Configure the start trigger of your flow depending on your use case. Use filter criteria to target the correct records.
6. **Get Contacts/Leads**: Click the plus icon to add an Element to your flow. In the search bar, type and select **Get Records** as your element type. This element will select the contacts or leads that you want to send your message to. Like you did for the start trigger, use filter criteria to target the desired records.
7. **Get message template**: Click the plus icon again to add another Element. Set the element type to **Get Records** again. This element will retrieve the message template that we created a few minutes ago in the section above. Use the **Record Number** of the template in order to retrieve it by adding an **AND** condition and **Name Equals [Record Number]**.
8. **Add Subflow element**:Click the plus icon again to add another Element. Under **Interaction**, click **Subflow**. From the list of available flows, select **TextUs Send Message**. Toggle on and configure the following required parameters:

   1. **Context\_ID:** When you click into the field, you should see the label of the Get Record you created in step 6 under **Get Records**. Click **Contact/Lead from [your element label]** (the name of this option will appear as a variation of this format depending on the kind of records you're retrieving and what label you chose). Then select **Contact ID**.
   2. **Message\_Template:** Similarly to the above, once you click into the field you should see **TextUs Message Template from [your element label from step 7]**. Select this option to use your message template.
   3. **Phone\_Number:** Click **Contact/Lead from [your element label]** like in step A, then select **Business Phone** (or another phone number field, if desired). This is the number your message will be sent to.

      [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1556488839/ccf6bf4fb1b13019a01572e5254f/getcontacts.png?expires=1779768000&signature=3405febbb1d5c745affbc17c475a38b24b5248473bcc6826d0c013f4a980fe15&req=dSUiEM12lYlcUPMW1HO4zV7k0x82JKdyA6ay%2Fn%2FdjsLneP5wekGiy5NliBya%0AIBDV%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1556488839/ccf6bf4fb1b13019a01572e5254f/getcontacts.png?expires=1779768000&signature=3405febbb1d5c745affbc17c475a38b24b5248473bcc6826d0c013f4a980fe15&req=dSUiEM12lYlcUPMW1HO4zV7k0x82JKdyA6ay%2Fn%2FdjsLneP5wekGiy5NliBya%0AIBDV%0A)
9. After you finish creating your record-triggered flow, it’s best practice to debug the flow immediately by clicking the **Debug** button at the top of the **Flow Build** page. Testing your flow before activating it lets you try different scenarios without impacting your data.
10. When you are ready to make your record-triggered flow live, click the **Activate** button.

---

Related Articles

[How to set up the Salesforce integration](https://docs.textus.com/en/articles/8594078-how-to-set-up-the-salesforce-integration)[How to create predefined subjects for tasks in your Salesforce integration](https://docs.textus.com/en/articles/8609460-how-to-create-predefined-subjects-for-tasks-in-your-salesforce-integration)[Troubleshoot note logging in Salesforce](https://docs.textus.com/en/articles/8681197-troubleshoot-note-logging-in-salesforce)[How to use the TextUs Salesforce integration](https://docs.textus.com/en/articles/8729112-how-to-use-the-textus-salesforce-integration)[How to add the TextUs embedded window in Salesforce](https://docs.textus.com/en/articles/11511091-how-to-add-the-textus-embedded-window-in-salesforce)
