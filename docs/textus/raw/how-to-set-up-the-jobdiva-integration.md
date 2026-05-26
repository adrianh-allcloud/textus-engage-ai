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

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/884883883/29ffa81cb93da6d07e927945/2ZyDHCis_5Raaf23oQuBsOzfI_Q0CwK0zoZ5n02hsCl2fFz-CcCexu5aryiYDFtmRbZuuF2-Q8xqqyiqujG2qbOxqB0akbNm2oj23WSQZr55GtnCuufrYbqjnXW5VDV-3sZSOMh5VZVgAYqrxY4Dr2s?expires=1779768000&signature=189d880c69726c22712e71d7ca9f377f0a0a5ffe706650cc7db3b77c86e46c08&req=fCgjHsF9lYlcFb4f3HP0gBRR%2FVW2NCqhuv4tbxa3lkY5p27Tv95MN%2FtV2Pkz%0AVy1WYUDeubhNLE16og%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/884883883/29ffa81cb93da6d07e927945/2ZyDHCis_5Raaf23oQuBsOzfI_Q0CwK0zoZ5n02hsCl2fFz-CcCexu5aryiYDFtmRbZuuF2-Q8xqqyiqujG2qbOxqB0akbNm2oj23WSQZr55GtnCuufrYbqjnXW5VDV-3sZSOMh5VZVgAYqrxY4Dr2s?expires=1779768000&signature=189d880c69726c22712e71d7ca9f377f0a0a5ffe706650cc7db3b77c86e46c08&req=fCgjHsF9lYlcFb4f3HP0gBRR%2FVW2NCqhuv4tbxa3lkY5p27Tv95MN%2FtV2Pkz%0AVy1WYUDeubhNLE16og%3D%3D%0A)

## Step 3: Enable your JobDiva integration in TextUs

To integrate TextUs with your JobDiva instance, complete the following steps:

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. Click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View.**

   [![](https://downloads.intercomcdn.com/i/o/964562651/e6722ae89006e4012d13b721/image.png?expires=1779768000&signature=f3c413eea0990184c9d8e26e755b809fa3d6bdb48ba4521642085981c5040a21&req=fSYjE898m4ReFb4f3HP0gA98huaECf%2Fca%2FUoRRr37PT2aEgW4TYu5yIAwC85%0AfpA%3D%0A)](https://downloads.intercomcdn.com/i/o/964562651/e6722ae89006e4012d13b721/image.png?expires=1779768000&signature=f3c413eea0990184c9d8e26e755b809fa3d6bdb48ba4521642085981c5040a21&req=fSYjE898m4ReFb4f3HP0gA98huaECf%2Fca%2FUoRRr37PT2aEgW4TYu5yIAwC85%0AfpA%3D%0A)
4. Click the **Settings** tab, then click **Account Settings > Integrations**.
5. Under **Available** integrations, find the JobDiva box and click **Connect**.
6. Enter your JobDiva webhook address in the **Webhook URL** field.
7. Click **Authorize**.
8. The integration process is complete. On the **Integrations** page, JobDiva will now be shown under **Connected** integrations.

---

Related Articles

[How to set up the Microsoft Dynamics integration](https://docs.textus.com/en/articles/8590078-how-to-set-up-the-microsoft-dynamics-integration)[How to set up the BlueSky integration](https://docs.textus.com/en/articles/8590087-how-to-set-up-the-bluesky-integration)[How to set up the LaborEdge integration](https://docs.textus.com/en/articles/8594292-how-to-set-up-the-laboredge-integration)[How to set up the Symplr CTM integration](https://docs.textus.com/en/articles/8594302-how-to-set-up-the-symplr-ctm-integration)[How to set up the Greenhouse integration](https://docs.textus.com/en/articles/9574418-how-to-set-up-the-greenhouse-integration)
