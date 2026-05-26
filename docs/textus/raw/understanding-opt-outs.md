# Understanding opt-outs

Source: https://docs.textus.com/en/articles/8676971-understanding-opt-outs

---

Learn about how contacts can opt out of text messages from TextUs. For information on how to manage your organization's opt-outs, see [Managing opt-outs](https://docs.textus.com/en/articles/8614239-managing-opt-outs).

# How opt-outs work

As a business, you must follow certain guidelines to ensure you only send text messages to customers that want to receive them to comply with SMS regulations. Opt-outs allow customers and contacts to opt out of receiving text messages from your organization. Contacts can either opt out by texting in an opt-out keyword, or they can be manually opted out by someone within your organization.

After a contact is opted out, they will no longer be able to receive SMS or MMS from any phone number in your organization. Contacts can only opt back in by texting an opt-in keyword to a number within your organization.

## Opt-out keywords

An opt-out keyword is a specific word sent from a contact that will automatically opt them out of receiving future text messages from your organization’s TextUs account. Any contact can opt-out at any time by texting one of the keywords below to a phone number in your organization. When a valid opt-out keyword is received, TextUs will record that opt-out and all phone numbers in your organization will be prevented from texting that number.

**Note:**

* If you wish to change your organization's opt-outs from being company-wide by default, please reach out to the [TextUs Support Team](https://help.textus.com/s/contactsupport) for assistance.
* Opt-out keywords must be sent as the only word in the inbound message. For example, if a contact replies “Stop” they will be automatically opted out, but a reply of “Stop please” will not automatically opt out the contact.

### **Supported opt-out keywords**

* STOP
* UNSUBSCRIBE
* CANCEL
* STOPALL
* END
* QUIT

When a contact texts in an opt-out keyword, they will also receive the following message:

* Please reply with ‘START’ to opt back into receiving messages from this number.

## Opt-in keywords

TextUs provides a way for contacts to voluntarily opt back into receiving texts from your organization after previously opting out. Contacts can do so by texting either of the words "START" or "UNSTOP" to any phone number in your organization.

### **Supported opt-in keywords**

* START
* UNSTOP

When a contact texts in an opt-in keyword, they will also receive the following message:

* Reply STOP to unsubscribe. Msg & Data Rates May Apply.

**Note:** If you are using a toll-free number, a contact can only opt back in by texting UNSTOP.

## Manually opt out a contact

To manually opt out a contact:

1. Go to your **Inbox** and open the conversation.
2. Click the **Contact Info** icon to view the contact’s details.
3. Click the three dot menu and select **Opt Out Number**.

**Important note:** After a contact has been opted out, they cannot be manually opted back in. The contact can only opt back in voluntarily by texting an opt-in keyword to your phone number.

[![](https://downloads.intercomcdn.com/i/o/924871244/dfdbef51422ec7d4bc319e06/manual-opt-out.png?expires=1779768000&signature=c57063a66164b87008503d9d45d3a01c5b7053e27d7b5585f704b36d0b38f1ec&req=fSIjHs5%2Fn4VbFb4f3HP0gM0PhSPArck8hAx1cgtYAc%2BHpewjgixGcBLj%2FKsf%0AhSAPRvFDxkhNWzgKVA%3D%3D%0A)](https://downloads.intercomcdn.com/i/o/924871244/dfdbef51422ec7d4bc319e06/manual-opt-out.png?expires=1779768000&signature=c57063a66164b87008503d9d45d3a01c5b7053e27d7b5585f704b36d0b38f1ec&req=fSIjHs5%2Fn4VbFb4f3HP0gM0PhSPArck8hAx1cgtYAc%2BHpewjgixGcBLj%2FKsf%0AhSAPRvFDxkhNWzgKVA%3D%3D%0A)

# Opt-out rates

**Opt-out rate** is a critical metric for understanding your SMS performance. Your opt-out rate is defined as the amount of opt-outs you have received divided by your amount of delivered outbound messages. A small amount of opt-outs are expected in SMS messaging, but a high opt-out rate is a sign that you should examine and possibly adjust your messaging strategies.

A healthy opt-out rate is generally considered to be one that is at or below 1.50%. An opt-out rate higher than 1.50% carries a significant amount of risks for your organization, including provider restrictions.

## Risks of a high opt-out rate

If your opt-out rate is higher than 1.50%, you are at risk of having your messaging restricted or even shut down entirely by SMS providers. To these providers, high opt-out rates indicate possible compliance issues or other regulatory problems with your campaign. Restrictions or blocks from providers will severely disrupt your organization’s messaging workflows and will take time to rectify.

Our opt-out alert thresholds feature allows you to receive alerts and even disable messaging when your opt-out rate approaches 1.50% in order to anticipate and avoid these provider restrictions. To learn more about how to configure these thresholds, please see [Managing opt-outs](https://docs.textus.com/en/articles/8614239-managing-opt-outs).

## How to find your opt-out rate

While you can view your opt-outs on the Managing opt-outs page in your Settings, your actual opt-out rate is not displayed there. To access your opt-out rate, please reach out to your Account Manager or to [TextUs Support](https://help.textus.com/s/contactsupport).

**Coming Soon**: Our upcoming Analytics 2.0 release will allow org admins to view their organization’s opt-out rate directly within the self-service Analytics dashboard.

## Decreasing your opt-out rate

If your organization’s opt-out rate is approaching an unhealthy level, there are several steps you can take to bring it back down.

### Ensure opt-in language is clear, visible, and compliant

Sometimes contacts opt-out at higher rates because they didn’t know they were opted in in the first place. If your opt-in language is buried in the fine print of a web form or otherwise obscured, your contacts are highly likely to opt-out because they never intended to sign up for messaging to begin with.

Ensure that your opt-in language is clearly visible and that you’re fully compliant with the [10DLC requirements for opt-in consent](https://docs.textus.com/en/articles/8797053-10dlc-requirements-for-gathering-opt-in-consent). Opting in contacts without their consent may seem like a tempting strategy to increase your audience, but in practice it will cause serious issues for your organization and prevent your messages from reaching anyone at all.

### Ensure opt-in description accuracy

As part of your opt-in language, you must provide a description of the kinds of messages that will be sent and how frequently they will be sent. If you do not adhere to this description, your contacts may opt-out because your messaging program is different from what they signed up for. Make sure that these descriptions are accurate, particularly the frequency, and adjust your messaging practices accordingly if not.

### Decrease your message frequency

Even if your message frequency is as was described in your opt-in method, it is possible that your contacts are bothered by your message frequency. To combat this, consider sending messages less frequently to the extent that it is possible within your use case.

Less frequent messaging is also a good way to prevent a high opt-out rate simply by reducing the amount of opportunities for your contacts to opt-out. Since contacts frequently opt-out in direct response to a message, even temporarily reducing your message output can prevent further opt-outs while you rethink your messaging strategy more broadly.

---

Related Articles

[Managing opt-outs](https://docs.textus.com/en/articles/8614239-managing-opt-outs)[Add and manage contacts in the TextUs mobile app](https://docs.textus.com/en/articles/8635742-add-and-manage-contacts-in-the-textus-mobile-app)[Webhooks use cases](https://docs.textus.com/en/articles/8663304-webhooks-use-cases)[How to register for 10DLC](https://docs.textus.com/en/articles/8854413-how-to-register-for-10dlc)[How to register your short code](https://docs.textus.com/en/articles/10064810-how-to-register-your-short-code)
