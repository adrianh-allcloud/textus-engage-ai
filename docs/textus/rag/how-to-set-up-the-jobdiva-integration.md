# How to set up the JobDiva integration

Source: https://docs.textus.com/en/articles/8594166-how-to-set-up-the-jobdiva-integration

---

The TextUs integration for JobDiva connects your TextUs accounts with your JobDiva instance so that you can do the following:

* Import phone numbers from JobDiva into TextUs using the TextUs Chrome extension.
* Send and receive text messages with candidates in your JobDiva account using the TextUs web app, Chrome extension, or mobile app.
* Log your team’s text conversations back to JobDiva candidate records.

# Getting started with your JobDiva integration

**Note**: Your JobDiva admin should complete the steps in this guide to ensure your integration has the correct account settings and permissions. This process should only need to be completed one time.

To integrate TextUs with your JobDiva instance and synchronize data between the two platforms, complete the following steps:

* [Step 1: Generate an API key in TextUs](#h_aa5e656e0b)
* [Step 2: Add your API key to JobDiva](#h_61abd8a188)
* [Step 3: Enable your JobDiva integration in TextUs](#h_ea089c6b79)

## Step 1: Generate an API key in TextUs

Your TextUs integration for JobDiva requires each TextUs user to generate their own unique API key and then link it to their JobDiva account by completing the following steps:

1. Log in to [next.textus.com](https://next.textus.com/).
2. Click on your user icon and go to **Profile > API Tokens**.
3. Enter a description for the API key, then click **Create Token**.
4. Copy the generated API key. You will not be able to access this information again later.

## Step 2: Add your API key to JobDiva

1. Log in to JobDiva as an administrator.
2. On the sidebar menu, click My Account > Profile.
3. Under the **Configure Calendar, Email, Text and Browser Tool Options** dropdown menu, click **Update Text Message Settings**.
4. Enter the following information in the pop up:

   * **Your TextUs User Name**: Your TextUs login email address.
   * **Your TextUs API Key**: The API key copied from the TextUs web app.
   * **From Number**: The phone number associated with your TextUs account.
5. Copy the URL listed in the **Webhooks** section. You will need this information to complete your integration in the TextUs web app.
6. Click **Save**.

## Step 3: Enable your JobDiva integration in TextUs

To integrate TextUs with your JobDiva instance, complete the following steps:

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. Click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View.**

4. Click the **Settings** tab, then click **Account Settings > Integrations**.
5. Under **Available** integrations, find the JobDiva box and click **Connect**.
6. Enter your JobDiva webhook address in the **Webhook URL** field.
7. Click **Authorize**.
8. The integration process is complete. On the **Integrations** page, JobDiva will now be shown under **Connected** integrations.
