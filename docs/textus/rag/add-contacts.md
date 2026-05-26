# Add contacts

Source: https://docs.textus.com/en/articles/8609810-add-contacts

---

Contacts in TextUs allow you to save user information so that you can easily compose and send targeted messages. You can add an individual contact by entering and saving their information, or your can import multiple contacts via a CSV file.

# Add an individual contact

To add a contact to a messaging account, complete the following steps:

1. Click the **Contacts** tab, then click **Add Contact** on the left sidebar.
2. Enter the following contact information:

   * **Name**: The contact’s name.
   * **Business name**: The contact’s business or company information.
   * **Number(s)**: The contact’s phone number.
   * **Type**: The type of phone number for the contact (for example, mobile or landline).
   * **Add or Create Tags**: Enter a tag for the contact to group multiple contacts together under a specific label.

**Note:** If contacts are shared across your organization, adding a contact to your messaging account will make that contact available to other messaging accounts in your organization.

# Import contacts via CSV file

You can import your contacts to TextUs in bulk by uploading a file that contains your contact’s information. Before uploading your account’s contacts, you will need to format your contacts in a CSV file to ensure a smooth import process into TextUs.

**Note**: During contact imports via CSV or [Find Numbers](https://docs.textus.com/en/articles/8872400-using-find-numbers-in-the-textus-chrome-extension), if a contact with a matching primary phone number already exists, imported data will replace existing information for that contact. Empty imported fields will preserve existing information. Any imported tags will be added to existing ones.

## Step 1: Prepare your CSV file

The contacts CSV file must meet the requirements below. Note that this file may have been provided as an export from your previous system or texting provider.

* The maximum file size is 2 MB.
* The file must include at least a **Name** and a **Phone Number** column. Other columns are optional, as outlined below.

### CSV columns and formatting

|  |  |  |
| --- | --- | --- |
| **Column** | **Description** | **Required** |
| Name | The contact’s full name. You can also include separate columns for **First Name** and **Last Name** if the **Name** column is not provided. | Required |
| Phone Number | The contact’s mobile phone number. Hyphens and parentheses are optional.  * **Domestic numbers**: Include the phone number in 10 digit format (3 digit area code followed by the 7 digit local number). Country codes are optional for domestic numbers. To add a country code to a domestic number, your account country on the **Account Details** menu must match the country code of the mobile number. * **International numbers**: Include a plus symbol (+), followed by the country code and the mobile phone number.  When adding multiple phone numbers to a single contact, enter all phone numbers in the same cell and separate each phone number with a comma (,). | Required |
| Business | The contact’s business name. Only one business can be associated with a contact. | Optional |
| Tags | A special identifier that groups contacts together by label. For example, ‘Denver’ or ‘leads’. | Optional |

#### Example Contacts CSV file:

|  |  |  |  |
| --- | --- | --- | --- |
| **Name** | **Phone Number** | **Business** | **Tags** |
| Alex Ross | 7195556785, 6855554567 | Tailored Clothing Example Enterprise | clothing, new york, smb |
| Sasha Johnson | 8185550175, 9755557896 | Example Tech Startup | tech, boston |
| Taylor Danvers | 5125550815 | Consulting Example Organization | channel, tech, northeast |
| Dani Kim | 8185550985 | Acme Sales | sales, tampa, partner |

## Step 2: Upload your contact import file

To upload your contact import file, complete the following steps:

1. From the messaging account you want the conversation history to live on, go to the **Contacts** page.
2. Click the arrow next to **Add contact** to open the dropdown menu and select **Import contacts**.

3. Drag and drop the contact CSV file to the **Upload Contacts** section, or click **Select File** to add the CSV file you want to import.
4. Review the contact upload information that displays. Use the column dropdown menus to ensure that the column data is mapped to the correct fields.
5. Check the box to certify that you or your organization have consent to message all the numbers you are importing.
6. When you’re done reviewing the upload information, click **Import**. Your contacts may take a few minutes to upload. You will receive a confirmation email when the process is complete.
