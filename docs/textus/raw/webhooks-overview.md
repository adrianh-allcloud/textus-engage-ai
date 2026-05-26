# Webhooks overview

Source: https://docs.textus.com/en/articles/8663264-webhooks-overview

---

Webhooks allow your application to receive real-time notifications from TextUs as soon as a specific event occurs. Details about the event are sent via an HTTPS POST request to an endpoint URL that you specify.

# **How are webhooks different from APIs?**

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/898507652/8cca01f2fe36ed6068731d94/5qDEws7_2JPhjoFkotJ9hrZNPCLtCfS8BBaA-aopXuWMktCn_bKUKugX1-kUm0lrengcglxRNiIy_NjNTIo4R_Sy8R-0jRyphL9NbqRmCh6rj4cHmLEJv4tT_cEfFtPC4Ea3eqKf2_g_EMj1VQHjWKk?expires=1779768000&signature=eb550176e9f5ddd3960e9f3fa857734cee480d51ac3b84a3e89ca312bd5e47d6&req=fCkvE8l5m4RdFb4f3HP0gA0bSPJqR3ExV%2FJSL%2BYMe%2B9tUqvb0W5yt4Cm5C%2Fc%0AsdYeI%2B0%2BA43lejWeBw%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/898507652/8cca01f2fe36ed6068731d94/5qDEws7_2JPhjoFkotJ9hrZNPCLtCfS8BBaA-aopXuWMktCn_bKUKugX1-kUm0lrengcglxRNiIy_NjNTIo4R_Sy8R-0jRyphL9NbqRmCh6rj4cHmLEJv4tT_cEfFtPC4Ea3eqKf2_g_EMj1VQHjWKk?expires=1779768000&signature=eb550176e9f5ddd3960e9f3fa857734cee480d51ac3b84a3e89ca312bd5e47d6&req=fCkvE8l5m4RdFb4f3HP0gA0bSPJqR3ExV%2FJSL%2BYMe%2B9tUqvb0W5yt4Cm5C%2Fc%0AsdYeI%2B0%2BA43lejWeBw%3D%3D%0A)

While webhooks and APIs are similar in what they can do for you, they serve different purposes and operate in different ways. Both are designed to send data between an application and a server; however, the way in which they operate differs in the following ways:

* **Webhooks are event-driven**, which means that webhooks automatically send one-way data from one application to another as soon as an event occurs. In this way, webhooks act as a messenger that “listens” for specific system events, and then transfers the data in real-time to a designated endpoint.

* **APIs, on the other hand, rely on manual requests** to retrieve or modify data and allow for two-way communication between software applications. As a result, APIs can update a server or application periodically when a request is made, but they don’t receive real-time data as soon as an immediate change occurs.

# **Should I use a webhook or an API when integrating my application with TextUs?**

Ultimately, webhooks and APIs serve similar functions, but the better choice between the two depends on your specific needs. In some cases, you may find it beneficial to use both methods to transfer data between two systems: a webhook to receive real-time updates from TextUs, and an API call to push the data to your system.

The section below provides more information on some of the most common use cases for using TextUs webhooks and APIs in an integration.

## **When to use a webhook**

If you want to receive real-time updates or notifications about events that happen in your TextUs messaging account, webhooks might be the simplest option. Here are a few examples of when you may want to use webhooks in your TextUs integration:

* **Receive real-time notifications** in your application when a message in TextUs is sent to a contact and successfully delivered, or when you receive a message from a contact.
* **Sync and update opt out records** in your application as soon as a contact opts out of receiving text messages from your organization in TextUs.
* **Send a contact record** toyour application every time a new contact is added to your TextUs account.

## **When to use an API**

If your integration with TextUs requires on-demand access to data, or you plan to modify the data rather than simply push notifications, an API call is probably the better choice. Here are some examples of when you might want to use the TextUs APIs in your integration:

* **Retrieve data** from your TextUs messaging account, such as a list of all your contacts, then add the data to your application.
* **Update or create new data** in your TextUs account, such as a contact’s information, without manually entering data via the TextUs apps.

---

Related Articles

[How to set up the JobDiva integration](https://docs.textus.com/en/articles/8594166-how-to-set-up-the-jobdiva-integration)[Overview of the TextUs Chrome extension](https://docs.textus.com/en/articles/8594333-overview-of-the-textus-chrome-extension)[Webhooks use cases](https://docs.textus.com/en/articles/8663304-webhooks-use-cases)[How to set up the Greenhouse integration](https://docs.textus.com/en/articles/9574418-how-to-set-up-the-greenhouse-integration)[How to connect TextUs to Zapier](https://docs.textus.com/en/articles/12109888-how-to-connect-textus-to-zapier)
