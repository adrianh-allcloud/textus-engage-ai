# Import conversations into TextUs

Source: https://docs.textus.com/en/articles/8614185-import-conversations-into-textus

---

If your company is switching over to TextUs from a different texting provider, you can upload your previous contacts and conversation history to your account within **Settings > Contact Settings > Conversation Import**.

**Important note:** This import process should be done on the messaging account you want the conversation history to live on.

[![](https://downloads.intercomcdn.com/i/o/924884490/5c91145464b936a43f2aeb43/web-app-conversation-imnport.png?expires=1779768000&signature=0dcb2b48f7bd59f3ecb60d3dd1e10e43e4d4110d8e9be0b8ba35c53f4f717e3f&req=fSIjHsF6mYhfFb4f3HP0gGhKWKqu%2BHtR1K0wzmUqlfkNZtl37F4hMckDZBuj%0AhqeE%2Fz9RX0SLA75MDQ%3D%3D%0A)](https://downloads.intercomcdn.com/i/o/924884490/5c91145464b936a43f2aeb43/web-app-conversation-imnport.png?expires=1779768000&signature=0dcb2b48f7bd59f3ecb60d3dd1e10e43e4d4110d8e9be0b8ba35c53f4f717e3f&req=fSIjHsF6mYhfFb4f3HP0gGhKWKqu%2BHtR1K0wzmUqlfkNZtl37F4hMckDZBuj%0AhqeE%2Fz9RX0SLA75MDQ%3D%3D%0A)

# Step 1: Prepare your CSV files

Before uploading your account’s contacts and conversation history, you will need to prepare two CSV files: one for your contacts, and one for your conversation history. These files may have been provided as an export from your previous system or texting provider. The sections below describe how to format your files to ensure a smooth import process into TextUs.

## Contacts CSV file

The contacts CSV file must meet the following requirements:

* The maximum file size is 2 MB.
* The file must include at least a **Name** and a **Phone Number** column. Other columns are optional, as outlined below.

### CSV columns and formatting

|  |  |  |
| --- | --- | --- |
| **Column** | **Description** | **Required** |
| Name | The contact’s full name. You can also include separate columns for **First Name** and **Last Name** if the **Name** column is not provided. | Required |
| Phone Number | The contact’s mobile phone number. Hyphens and parentheses are optional. See formatting rules below:  * **Domestic numbers**: Include the phone number in 10 digit format (3 digit area code followed by the 7 digit local number). Country codes are optional for domestic numbers. To add a country code to a domestic number, your account country on the **Account Details** menu must match the country code of the mobile number. * **International numbers**: Include a plus symbol (+), followed by the country code and the mobile phone number.  When adding multiple phone numbers to a single contact, enter all phone numbers in the same cell and separate each phone number with a comma (,). | Required |
| Business | The contact’s business name. Only one business can be associated with a contact. | Optional |
| Tags | A special identifier that groups contacts together by label. For example, ‘Denver’ or ‘leads’. | Optional |

#### **Example Contacts CSV file:**

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/889749950/2fe7813cd1f8f11aea23981a/1jjjaPdfkTAlJGxM0NmvepLOY2jt_-vpHL2CYvV7IWd8rFZKOdGG0fUbLcZUMDwaBfBr1x4l-8mt35xA5VjXyin__mw-SaQ6JGN0ojh0aRXlXhOLHPtnKHSRO5hd0MnH4QSacIalhZlM46nkJBKPpvM?expires=1779768000&signature=86a6f7059fc98daf6ce8454527dda9d716880174393debf833cac81eef23a3ad&req=fCguEc13lIRfFb4f3HP0gG0PYfYizB4DeavomMIqMxfaW4OTcyfXt7WGNq6q%0AQ%2F1H0uoeRv8BRV78Yg%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/889749950/2fe7813cd1f8f11aea23981a/1jjjaPdfkTAlJGxM0NmvepLOY2jt_-vpHL2CYvV7IWd8rFZKOdGG0fUbLcZUMDwaBfBr1x4l-8mt35xA5VjXyin__mw-SaQ6JGN0ojh0aRXlXhOLHPtnKHSRO5hd0MnH4QSacIalhZlM46nkJBKPpvM?expires=1779768000&signature=86a6f7059fc98daf6ce8454527dda9d716880174393debf833cac81eef23a3ad&req=fCguEc13lIRfFb4f3HP0gG0PYfYizB4DeavomMIqMxfaW4OTcyfXt7WGNq6q%0AQ%2F1H0uoeRv8BRV78Yg%3D%3D%0A)

## Conversation history CSV file

The CSV file for your conversation history must meet the following requirements:

* The maximum file size is 50 MB.
* The CSV file must be formatted with the following column headers; however, not all columns require values. See the table below for more information.

|  |  |
| --- | --- |
| **Column Name** | **Description** |
| date\_created | Date the message was sent. |
| direction | Indicates if the message was sent or received. Possible values are **inbound** for received messages or **outbound** for sent messages. |
| line | Values are not required for this column. |
| contact\_number | The contact’s phone number. |
| group\_message | Values are not required for this column. |
| has\_attachements | Values are not required for this column. Note that TextUs will not import any conversation attachments. |
| body | The body text of the message or conversation history. |

**Note**: Before you create your conversation history CSV file, make sure it only contains conversations you would like to import into the inbox for this TextUs phone number or messaging account.

#### **Example Conversations CSV file:**

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/889749956/04037388cc0c312705bb5892/3ohQdYdYBRASjdbNyQCFwjLOftrySa4nIbcoNYnT3zjvN672XYNQi2DMtrbo88b4JoxnvBIkNO63jz3qVK5nKJNe2Xt9HXcR1JgeaVnjDVnnQvnSe-pFpeZZT-tPo2C3ZfD0PquCyeBBi7erYnzbTzY?expires=1779768000&signature=e3816c4549c076a8b9f3e65cbf1f969ac8d8593e106898ac3a0da47efdcee3ce&req=fCguEc13lIRZFb4f3HP0gPHB9zpxepnEVbx4MB5LO0AELcQbM0lNi5V7%2B7Cm%0AD3Utlw%2BT9mDNjqbUzA%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/889749956/04037388cc0c312705bb5892/3ohQdYdYBRASjdbNyQCFwjLOftrySa4nIbcoNYnT3zjvN672XYNQi2DMtrbo88b4JoxnvBIkNO63jz3qVK5nKJNe2Xt9HXcR1JgeaVnjDVnnQvnSe-pFpeZZT-tPo2C3ZfD0PquCyeBBi7erYnzbTzY?expires=1779768000&signature=e3816c4549c076a8b9f3e65cbf1f969ac8d8593e106898ac3a0da47efdcee3ce&req=fCguEc13lIRZFb4f3HP0gPHB9zpxepnEVbx4MB5LO0AELcQbM0lNi5V7%2B7Cm%0AD3Utlw%2BT9mDNjqbUzA%3D%3D%0A)

# Step 2: Upload your CSV files

To upload your contacts and conversation history, complete the following steps from the messaging account you want the conversation history to be stored on.

1. Go to **Settings** > **Contact Settings** > **Conversation Import**.
2. Click **Select File** to select the CSV file you want to import.
3. Review the contact upload information that displays. Use the column dropdowns to ensure that the column data is mapped to the correct fields.
4. When you’re done reviewing, click **Import Contacts**. Your contacts may take a few minutes to upload. You'll receive a confirmation email when the process is complete.
5. Once your contact upload is complete, click **Skip Step 1** to go to the next step.
6. Click **Select File** to select the CSV file you want to import. You'll receive a confirmation email when the process is complete.
7. After your CSV files are uploaded, you'll be able to access your contacts and conversations on your messaging account. Your imported conversations will be listed in the **Closed** folder until you message the contact or reopen the conversation.

---

Related Articles

[Add contacts](https://docs.textus.com/en/articles/8609810-add-contacts)[How to use the TextUs JobAdder integration](https://docs.textus.com/en/articles/8729041-how-to-use-the-textus-jobadder-integration)[How to use the TextUs Salesforce integration](https://docs.textus.com/en/articles/8729112-how-to-use-the-textus-salesforce-integration)[How to use the TextUs BlueSky integration](https://docs.textus.com/en/articles/8863889-how-to-use-the-textus-bluesky-integration)[How to use the TextUs LaborEdge integration](https://docs.textus.com/en/articles/8864029-how-to-use-the-textus-laboredge-integration)
