# How to use the TextUs Salesforce integration

Source: https://docs.textus.com/en/articles/8729112-how-to-use-the-textus-salesforce-integration

---

The TextUs integration for Salesforce supports the following features:

* Send and receive two-way text messages with contacts and leads in your Salesforce account using the TextUs Chrome extension.
* Increase engagement with rich texting features such as message templates, rich media, short links, and more.
* Import phone numbers from Salesforce into TextUs using the TextUs Chrome extension.
* Log your team’s text conversations in TextUs back to Salesforce Contact and Lead records.

# Install the TextUs Chrome extension

Before you start using the TextUs for Salesforce integration, you'll need to download and install the [TextUs Chrome extension](https://chromewebstore.google.com/detail/textus-chrome-extension/hjnjkiddcmpamechmdjonecfjckboean) in your Chrome web browser. For more information, see [Install the TextUs Chrome extension](https://docs.textus.com/en/articles/8594352-install-the-textus-chrome-extension).

**Note:** For note logging support, please ensure your organization admin has [configured the Salesforce integration](https://docs.textus.com/en/articles/8594078-how-to-set-up-the-salesforce-integration) in your TextUs organization settings.

## Supported Pages

The TextUs Chrome extension supports the following Salesforce record types and list views:

* Contacts
* Leads

**Tip:** A list view is a page in Salesforce that displays multiple contacts or leads in a table or list. You can use list views to bulk-import contacts, or when you want to send the same message or campaign to multiple contacts at a time.

# How to use the TextUs Chrome extension with Salesforce

See the sections below for more information about how to use the TextUs Chrome extension with Salesforce.

## Import and message contacts with the Find Numbers feature

The **Find Numbers** feature extracts any name and phone number information on a supported Salesforce list view or page view, then displays the information on the **Imported Contacts** menu.

You can then use batch actions to send targeted text messages, campaigns, or enroll contacts in a sequence (available with Automation licenses only).

[![](https://downloads.intercomcdn.com/i/o/1118340746/665f187636cd5893a1223ff0/salesforce-1.png?expires=1779768000&signature=289fcfbec4c2c08397e6699f73c8de2fd5ffad8db707c1854f66d53ebf6171b7&req=dSEmHsp6nYZbX%2FMW1HO4zcZG%2FZ8X3IpP7Owaqxd6ZEmGfXcYhl8ghpnChQb2%0AGuAwsjqPDm%2FBe%2FjUP8I%3D%0A)](https://downloads.intercomcdn.com/i/o/1118340746/665f187636cd5893a1223ff0/salesforce-1.png?expires=1779768000&signature=289fcfbec4c2c08397e6699f73c8de2fd5ffad8db707c1854f66d53ebf6171b7&req=dSEmHsp6nYZbX%2FMW1HO4zcZG%2FZ8X3IpP7Owaqxd6ZEmGfXcYhl8ghpnChQb2%0AGuAwsjqPDm%2FBe%2FjUP8I%3D%0A)

## Message contacts with Click-to-Text

The Click-to-Text feature allows you to click the phone number link of any Salesforce contact or lead with a TextUs logo next to it, then create a text message conversation in the TextUs Chrome extension with the recipient’s contact information prefilled.

[![](https://downloads.intercomcdn.com/i/o/1118341117/f40b1d438fc865ec2e02b006/salesforce-2.png?expires=1779768000&signature=17b7fbb01a8564e63e928b205c85996aac34dd7772980c8144bb15ff6db15949&req=dSEmHsp6nIBeXvMW1HO4zWKg44kuba%2BlqfzyNnJ2mdtTfiur6Rkz2qmVRMjN%0AsxZAYjDsIS37EZF46Mw%3D%0A)](https://downloads.intercomcdn.com/i/o/1118341117/f40b1d438fc865ec2e02b006/salesforce-2.png?expires=1779768000&signature=17b7fbb01a8564e63e928b205c85996aac34dd7772980c8144bb15ff6db15949&req=dSEmHsp6nIBeXvMW1HO4zWKg44kuba%2BlqfzyNnJ2mdtTfiur6Rkz2qmVRMjN%0AsxZAYjDsIS37EZF46Mw%3D%0A)

## Disable Click-to-Text

To disable the Click-to-Text feature, complete the following steps:

1. Click the extensions icon in your Google Chrome browser, then select **Options**.

   [![](https://downloads.intercomcdn.com/i/o/1118341609/86fdcaa4ff8eb94220b880ca/bullhorn-3.png?expires=1779768000&signature=e242a28d126a9908a7a86f45e5ee5c770e472002b36dea25be70ab2d7bf5ec5a&req=dSEmHsp6nIdfUPMW1HO4zZdPkepLMACoXqUOxgk739yGN%2BRzwCE70oA4KBKA%0AIqBF%0A)](https://downloads.intercomcdn.com/i/o/1118341609/86fdcaa4ff8eb94220b880ca/bullhorn-3.png?expires=1779768000&signature=e242a28d126a9908a7a86f45e5ee5c770e472002b36dea25be70ab2d7bf5ec5a&req=dSEmHsp6nIdfUPMW1HO4zZdPkepLMACoXqUOxgk739yGN%2BRzwCE70oA4KBKA%0AIqBF%0A)

1. On the **TexUs Next Extension** pop up, use the toggle to turn **Disable phone number linking** off.
2. Close the T**extUs Next Extension** pop up.
3. On the **My extensions** page, under **Site Access**, select **On all sites** from the dropdown menu.
4. Refresh the webpage in Salesforce. The Click-to-Text feature is now disabled.

# View conversation history in Salesforce

Your Salesforce integration automatically logs all text conversations back to the corresponding Contact and Lead records. This allows your team to keep track of text communications and view previous TextUs conversations in one place.

You can view logged messages under the **Activity** tab on a Contact or Lead’s profile. Each activity includes the message direction (inbound or outbound), message details, user details, and timestamps.

[![](https://downloads.intercomcdn.com/i/o/1118342240/9e4ee1994e8afbc901674c4a/salesforce-3.png?expires=1779768000&signature=16b57a5b2c36fd32e410095c425d90cbd15131a0d320343a505fc8510696d027&req=dSEmHsp6n4NbWfMW1HO4zRaL1eOWwj1VLQ9sKOgo%2B4LRo9Uj3VCh9We%2BjrbC%0A%2FqDrOV%2BjdfILJK%2FO0FA%3D%0A)](https://downloads.intercomcdn.com/i/o/1118342240/9e4ee1994e8afbc901674c4a/salesforce-3.png?expires=1779768000&signature=16b57a5b2c36fd32e410095c425d90cbd15131a0d320343a505fc8510696d027&req=dSEmHsp6n4NbWfMW1HO4zRaL1eOWwj1VLQ9sKOgo%2B4LRo9Uj3VCh9We%2BjrbC%0A%2FqDrOV%2BjdfILJK%2FO0FA%3D%0A)

---

Related Articles

[How to use the TextUs JobAdder integration](https://docs.textus.com/en/articles/8729041-how-to-use-the-textus-jobadder-integration)[How to use the TextUs Microsoft Dynamics integration](https://docs.textus.com/en/articles/8729059-how-to-use-the-textus-microsoft-dynamics-integration)[How to use the TextUs Erecruit integration](https://docs.textus.com/en/articles/8729079-how-to-use-the-textus-erecruit-integration)[How to use the TextUs BlueSky integration](https://docs.textus.com/en/articles/8863889-how-to-use-the-textus-bluesky-integration)[How to use the TextUs LaborEdge integration](https://docs.textus.com/en/articles/8864029-how-to-use-the-textus-laboredge-integration)
