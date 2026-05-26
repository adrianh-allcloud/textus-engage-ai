# How to use SMS in your HubSpot automated workflows

Source: https://docs.textus.com/en/articles/8589997-how-to-use-sms-in-your-hubspot-automated-workflows

---

Your TextUs integration in HubSpot allows you to build automated workflows for your business processes using inbound or outbound TextUs SMS text messages as triggers. You can use these workflows to help you manage your business’s marketing, sales, or customer service activities.

This guide provides you a basic overview of the message logging feature included in your TextUs integration, as well as instructions on how to build and implement the following basic workflows in HubSpot:

* [How to add SMS as an outbound action within a HubSpot workflow](#h_08634f95dc)
* [How to enroll contacts in a workflow using logged messages](#h_1cea9573a8)

For more information on automated SMS workflows, see the [HubSpot knowledge base](https://knowledge.hubspot.com/).

# Adding SMS to your HubSpot workflows

**Note**: Before you can build the workflows below, you need to complete your TextUs integration in HubSpot. For more information, see the [How to Set Up Your HubSpot Integration](https://docs.textus.com/en/articles/8589886-how-to-set-up-the-hubspot-integration).

## Requirements

To use outbound SMS from TextUs in your workflows in HubSpot, you’ll need to ensure the following requirements are met:

* **Set a Contact Owner for enrolled HubSpot contacts**: To successfully send an SMS text message to a contact from a HubSpot workflow, every HubSpot contact enrolled in the workflow must have a Contact Owner in HubSpot that matches a TextUs user in your organization’s account.

  + The Contact Owner workflow for the HubSpot integration is only updated at 7:00 am UTC each day. To assign a Contact Owner sooner, add an additional **Set property value** action to the workflow to set the Contact Owner property *before* the SMS action in the workflow. [See How to enroll contacts in a workflow using logged messages](#h_1cea9573a8) for more information.   
    ​
* **Set a default account in TextUs**: A default messaging account must be set in TextUs for any Contact Owner with access to more than one TextUs messaging account. This will allow your integration to determine which TextUs account to use for sending the text message.   
  ​  
  To configure a default account in the TextUs web app, click your profile picture on the top right of the screen, then click **Profile.** On the **Basic Profile** page, use the **Default Account** dropdown to select a default account, then click **Save**.

## Other considerations

* **Text-enabled phone numbe**r: The contact’s phone number must be valid and capable of sending and receiving text messages.
* **International numbers**: If your contacts have international phone numbers, logic should be included in the workflow to handle those contacts separately or exit them from the workflow. For the SMS action to be sent successfully, the Contact Owner must have a TextUs phone number that can send traffic to the contact’s phone number using the same country code.

## How to add SMS as an outbound action within a HubSpot workflow

To add an outbound text message to an existing workflow, complete the following steps:

1. In HubSpot, click the **Workflows** tab on the top navigation menu.
2. Edit or clone an existing workflow by hovering over the workflow and clicking **Clone** or **Edit**.
3. Click the plus icon to add a new section to the workflow.
4. In the **Choose an action** slide out, search for **TextUs SMS** action and select it from the results.
5. In the **Body** field, add the text you want to send in the outbound message. You can also add **contact tokens** such as **First name** to the message to personalize it to the contact.
6. Click **Save**.
7. When the workflow is executed it will trigger the automated outbound text message.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883977651/d03557b7959ac65adc686ce6/fkKBzjenAMLIvHJ61y1lxcXVevhitRL0bZL3LBP1o88cFWKPVZfdD_LmnS4oiFZoKXyfnxh3Mmo9Ys9uwZ39kA6yA4YntHC5VC0aR7yGf-7i_WBacHHK5VtXMINg1Fn7xfzjctrzCs6RW0rRM0y-tR4?expires=1779768000&signature=9c17d7c2f34fe9dc42510a21db2761f3b771aabf44629c996c2b3c1420d0adb5&req=fCgkH855m4ReFb4f3HP0gFfB%2FhqYTeSNsYb%2BvOMFI2LY6Pzi0upTOKsXl429%0AzQ74QUF1ivevpSyQfg%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883977651/d03557b7959ac65adc686ce6/fkKBzjenAMLIvHJ61y1lxcXVevhitRL0bZL3LBP1o88cFWKPVZfdD_LmnS4oiFZoKXyfnxh3Mmo9Ys9uwZ39kA6yA4YntHC5VC0aR7yGf-7i_WBacHHK5VtXMINg1Fn7xfzjctrzCs6RW0rRM0y-tR4?expires=1779768000&signature=9c17d7c2f34fe9dc42510a21db2761f3b771aabf44629c996c2b3c1420d0adb5&req=fCgkH855m4ReFb4f3HP0gFfB%2FhqYTeSNsYb%2BvOMFI2LY6Pzi0upTOKsXl429%0AzQ74QUF1ivevpSyQfg%3D%3D%0A)

## How to enroll contacts in a workflow using logged messages

Your TextUs integration in HubSpot includes a message logging feature that allows you to track and record SMS text message communication between your HubSpot account users and their TextUs contacts.

During the integration process, your administrator chose to log messages on a contact’s profile as either Tasks or SMS Activities. As a HubSpot user, you will see messages logged as Tasks or as SMS Activities on a contact’s profile in HubSpot. Both types of logged messages include the direction, date, time, and messaging content on their record.

You can use your logged messages as either Task or SMS Activities in your HubSpot account to trigger a workflow. In the following example, we use a keyword or phrase in a contact’s logged message to trigger their enrollment in an automated workflow.

### How message logging works in your TextUs integration

* For users logging messages as SMS activities, use the following example criteria:

  + **Activity type** is any of **SMS**
  + AND **Communication body** doesn’t contain any of **outbound**
  + AND **Communication body** contains any of<enter your keyword or phrase>

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883977659/37862fa215b103062996c854/beR8Ubb25KBmZ6lUdngukjA1hg3mqwagHhIXWhA_ZFe28X_LtvDG0Puv3g6rGuKTOBfCTJ1fG0x3w1o1higo_GkdtbiILp4vyuUNdSq7lnXXW-D6NXb3kXqI_F1tBkA_m3ChnTHXiwOmT191Ff7xNUM?expires=1779768000&signature=4c11a3038897723b66423c610c7c775914721b5bd682b63486f899e4accfb2c1&req=fCgkH855m4RWFb4f3HP0gFmlvg8OMH%2BQKqhztVy2kjI%2FFNq0%2BeQw7yIaptsl%0AN7SXkwNyLKFV%2Bi99FQ%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883977659/37862fa215b103062996c854/beR8Ubb25KBmZ6lUdngukjA1hg3mqwagHhIXWhA_ZFe28X_LtvDG0Puv3g6rGuKTOBfCTJ1fG0x3w1o1higo_GkdtbiILp4vyuUNdSq7lnXXW-D6NXb3kXqI_F1tBkA_m3ChnTHXiwOmT191Ff7xNUM?expires=1779768000&signature=4c11a3038897723b66423c610c7c775914721b5bd682b63486f899e4accfb2c1&req=fCgkH855m4RWFb4f3HP0gFmlvg8OMH%2BQKqhztVy2kjI%2FFNq0%2BeQw7yIaptsl%0AN7SXkwNyLKFV%2Bi99FQ%3D%3D%0A)

* For users logging messages as Tasks, use the following example criteria:

  + **Activity type** is any of **Task**
  + **Task title** is equal to any of **Inbound Message**
  + **Notes** contains any of <enter your keyword or phrase>

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883977665/78f28c15e5656b2ebe2f2695/eHqe7Yrx9ah1ToP6_aN4bCccNnjUrdm3blxn85SPBFYTZeOW5c_fViV2hYZSJ0kfE6kIkqdJIMmhzOtQQArAx7cCwi1YCCw563JzNho6D9n1aymOa-3qnw4x2JV6wfbNms_5Nwg8OfawHcxKn3tW2iI?expires=1779768000&signature=cdeb7005fbe9a780872b461606cc12d30ac8ec3c2ad7f7087180fb88f4056fcf&req=fCgkH855m4daFb4f3HP0gKaIZVgbAQ6FSF5HttXWp4B1JVvTng6ORhUay1pj%0AMo1tX%2F8AneKJKQwcOw%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883977665/78f28c15e5656b2ebe2f2695/eHqe7Yrx9ah1ToP6_aN4bCccNnjUrdm3blxn85SPBFYTZeOW5c_fViV2hYZSJ0kfE6kIkqdJIMmhzOtQQArAx7cCwi1YCCw563JzNho6D9n1aymOa-3qnw4x2JV6wfbNms_5Nwg8OfawHcxKn3tW2iI?expires=1779768000&signature=cdeb7005fbe9a780872b461606cc12d30ac8ec3c2ad7f7087180fb88f4056fcf&req=fCgkH855m4daFb4f3HP0gKaIZVgbAQ6FSF5HttXWp4B1JVvTng6ORhUay1pj%0AMo1tX%2F8AneKJKQwcOw%3D%3D%0A)

If you want to see additional properties you can use to set as criteria for your enrollment triggers:

1. Go to a contact’s profile in HubSpot.
2. Click the **Activity** tab, then click to expand a Logged SMS or Task.
3. Click **Action** > **History**.
4. On the **History** view, you can see all the data logged to each field under **Property**.

**Important Note:** Even after a contact sends an inbound text that meets your defined criteria, it may take a few minutes for the contact to be enrolled in the workflow.

---

Related Articles

[How to set up the HubSpot integration](https://docs.textus.com/en/articles/8589886-how-to-set-up-the-hubspot-integration)[How to use the TextUs Embedded Messenger in HubSpot](https://docs.textus.com/en/articles/8589889-how-to-use-the-textus-embedded-messenger-in-hubspot)[How to use the TextUs BlueSky integration](https://docs.textus.com/en/articles/8863889-how-to-use-the-textus-bluesky-integration)[How to use the TextUs LaborEdge integration](https://docs.textus.com/en/articles/8864029-how-to-use-the-textus-laboredge-integration)
