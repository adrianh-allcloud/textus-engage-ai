# Create and activate a sequence

Source: https://docs.textus.com/en/articles/8635560-create-and-activate-a-sequence

---

# Create a new sequence

1. Log in to your TextUs account.
2. Click the **Automation** tab, then click **Sequences** in the left sidebar.
3. Click **Create New**, then select the **New** option to create a new sequence.
4. On the **New sequence details** menu, enter the following new sequence details:

   1. **Sequence name**: Enter a name for the sequence.
   2. **Sequence type**: Select one of the following delivery options:

      1. **Steps by ongoing days and time**: Delay the delivery of your sequence messages using a specific number of days, hours, or minutes.
      2. **Steps by scheduled date and time**: Schedule the delivery of your sequence messages on specific times and dates.
   3. **If contact replies to sequence message**: Select one of the following next step options:

      1. **Mark finished**: When the contact replies to the message, your sequence marks the conversation as finished and will not proceed to the next step.
      2. **Continue to next step**: When the contact replies to the message, your sequence proceeds to the next step.
5. Click **Create** to save your sequence.

## Add steps to your sequence

Each step in your sequence sends a single SMS text message that you can customize by adding attachments, emoji, or other personalized information. After you have created the message content, you can configure when the message will be sent by using the **Message Delay** settings.

To add a step to your workflow, complete the following steps:

1. Click the **Automation** tab, then click **Sequences** in the left sidebar.
2. Click the **+ Step** button.
3. Enter a message for the step and use the formatting toolbar to add any customization you’d like.
4. Use the **Message Delay** settings to schedule when your message will be delivered.

   * Depending on the settings you defined in the **Create a New Sequence** section above, your message can be scheduled based on the time elapsed since the last message was sent, or by setting a specific time and date.
   * For example, you can set the first step of your sequence to send a message 1 day after the contact is enrolled in the sequence.
5. Click **Save** to update the step.
6. Repeat steps 1 - 4 to add additional steps to your sequence.

[![](https://downloads.intercomcdn.com/i/o/925104767/87fec47dc3cfc628b9a32ba8/add-steps-sequence.png?expires=1779768000&signature=ef158dd1a18122c13a8ad76fa6b46fe44872a44d2e98d80e36b3b01e8f847735&req=fSIiF8l6modYFb4f3HP0gDoQMgW7JIk1j6fBFZ4EWnBXuCQcOaEA8N1WXn4O%0AAatVTQ%2BuqM%2BhLvdcUQ%3D%3D%0A)](https://downloads.intercomcdn.com/i/o/925104767/87fec47dc3cfc628b9a32ba8/add-steps-sequence.png?expires=1779768000&signature=ef158dd1a18122c13a8ad76fa6b46fe44872a44d2e98d80e36b3b01e8f847735&req=fSIiF8l6modYFb4f3HP0gDoQMgW7JIk1j6fBFZ4EWnBXuCQcOaEA8N1WXn4O%0AAatVTQ%2BuqM%2BhLvdcUQ%3D%3D%0A)

## Set a delivery window for your sequence (ongoing sequences only)

On the **Sequences** **>** **Settings** tab, the **Delivery Window** options allow you to set a specific time period for sending your ongoing sequence steps. This will ensure your messages reach your contacts at the best possible time, such as during business hours, and avoid sending messages too early or too late in the day.

**Note**: You can only set a delivery window for the ‘Steps by ongoing days and time’ sequence type. Delivery windows are configured individually for each sequence and are not copied if the sequence is duplicated.

There are two different **Delivery Window** settings:

* **Send messages on any day and time (default)**: Enrolled contacts can receive a sequence step message at any time of the day, according to the **Message Delay** settings.

* **Send messages only during these days and times:** Enrolled contacts can only receive a sequence step message within the configured delivery window. If the message delay for the sequence step causes the message to be sent outside the delivery window, that message will not be sent until the delivery window resumes. You can set the exact day and time range of the delivery window using the dropdown menus.  
  ​  
  For example, a sequence has a delivery window of Monday to Friday, 9 AM to 5 PM, and step 1 of the sequence has a 15 minute message delay. If a contact is enrolled in the sequence at 4:50 PM on Tuesday, the message for step 1 will not be sent until 9:00 AM the following Wednesday morning.

[![](https://downloads.intercomcdn.com/i/o/925106206/3eb77c61e47b3bf24ead6209/sequence-delivery-window.png?expires=1779768000&signature=7d992b8731249bff2c99fb5c47cd81b8f3799f73439d6ea6ac5437ca95282616&req=fSIiF8l4n4FZFb4f3HP0gNKXayNdlVMgi3SVnrquGxXbtG2R8B6nfTH5lgIk%0A1jq0SjsJ%2FhVmkOM%2Bgw%3D%3D%0A)](https://downloads.intercomcdn.com/i/o/925106206/3eb77c61e47b3bf24ead6209/sequence-delivery-window.png?expires=1779768000&signature=7d992b8731249bff2c99fb5c47cd81b8f3799f73439d6ea6ac5437ca95282616&req=fSIiF8l4n4FZFb4f3HP0gNKXayNdlVMgi3SVnrquGxXbtG2R8B6nfTH5lgIk%0A1jq0SjsJ%2FhVmkOM%2Bgw%3D%3D%0A)

# Activate your sequence

Now that you have created your sequence, you will need to activate your sequence before you can begin adding contacts. To set your sequence to Active, complete the following steps:

1. On the **Automation** page, click **Sequences** in the left sidebar.
2. Use the toggle switch next to the sequence name to toggle your sequence to Active (blue) or Inactive (gray).

Now that you have created and activated your sequence, you can start enrolling contacts in your sequence workflow. For more information, see [Enroll Contacts in Your Sequence](https://docs.textus.com/en/articles/8635575-enroll-contacts-in-your-sequence)**.**

# Duplicate an existing sequence

In situations where you have successfully created a sequence and you are satisfied with the results, or you want to improve upon an existing sequence, you can create a duplicate of a sequence by completing the following steps:

1. On the **Automation** page, click **Sequences** in the left sidebar, then click **Create New.**
2. Click **Duplicate**, select the existing sequence from the list, and click **Confirm**.
3. To update the sequence, select the duplicated sequence on the **Sequences** page and modify the steps in the workflow.

**Note**: You can also duplicate a sequence by clicking the vertical ellipsis next to the sequence and selecting **Duplicate sequence.**

---

Related Articles

[Sequences overview](https://docs.textus.com/en/articles/8635557-sequences-overview)[How to interpret your sequence metrics](https://docs.textus.com/en/articles/8635715-how-to-interpret-your-sequence-metrics)[Manage contacts in your sequence](https://docs.textus.com/en/articles/8635721-manage-contacts-in-your-sequence)[Create a sequence using blueprints](https://docs.textus.com/en/articles/8659768-create-a-sequence-using-blueprints)
