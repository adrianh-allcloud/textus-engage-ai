# How to set up the Microsoft Dynamics integration

Source: https://docs.textus.com/en/articles/8590078-how-to-set-up-the-microsoft-dynamics-integration

---

The TextUs integration for Microsoft Dynamics 365 (MS Dynamics) connects your TextUs accounts with your MS Dynamics instance so that you can do the following:

* Import phone numbers from MS Dynamics CRM into TextUs using the TextUs Chrome extension.
* Send and receive text messages with contacts and leads in your MS Dynamics CRM account using the TextUs web app, Chrome extension, or mobile app.
* Log your team’s TextUs conversations with contacts, leads, and accounts in your MS Dynamics records, then view and edit that record.

# Getting started with your Microsoft Dynamics integration

**Note**: Your MS Dynamics admin should complete the steps in this guide to ensure your integration has the correct account settings and permissions. This process should only need to be completed one time.

To integrate TextUs with your MS Dynamics instance and synchronize data between the two platforms, complete the following steps:

* [Step 1: Find your Microsoft 365 tenant ID](#h_dda1428f35)
* [Step 2: Register the TextUs application](#h_4e31a71794)
* [Step 3: Add a client secret](#h_dda0fe5562)
* [Step 4: Add API permissions](#h_ce74b8c2ce)
* [Step 5: Create an application user](#h_0c860f374c)
* [Step 6: Update the TextUs User Icon](#h_82175dbf46)
* [Step 7: Enable your Microsoft Dynamics integration in TextUs](#h_f9c772ffef)

## Step 1: Find your Microsoft 365 tenant ID

Your Microsoft 365 tenant ID is a globally unique identifier (GUID) that you will need to configure OneDrive policies. To find your Microsoft 365 tenant ID, complete the following steps:

1. Log in to the [Microsoft Entra admin center](https://entra.microsoft.com/#home).
2. On the left sidebar, click **Overview**.
3. In the **Basic information** section, your tenant ID is listed in the **Tenant ID** field.

## Step 2: Register the TextUs application

Next, you will need to register the TextUs application in the Microsoft Entra admin center portal by completing the following steps:

1. On the left sidebar, click **Applications > App registrations**.
2. Click **New registration**.
3. In the **Name** field, enter **TextUs**.
4. Under **Supported account types**, click the option for **Accounts in this organizational directory only (TextUs only - Single tenant)**.
5. Click **Register**.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984526/d023b9b4d1985f5ad336185d/8Uh0wT6LlCW857FQVvzWKZrwaVhmn1QDsxMFpKfXc-ybTWdh-vXjvKOvj9zULp14LsQfR9ukg6m8rrtOn2Q7ORCo7dmzdObpj9d--B8rWLYadYvo1ufF7NlXwcBTOSmEYSnwiy_yaI_7iMboEDHx4No?expires=1779768000&signature=7106da72c13b2a60d9906c1358f811b02dba7823b1588c32cdef8d1c142ececf&req=fCgkH8F6mINZFb4f3HP0gD9dOVAL%2B%2BZgmR7PrUCVumBCafoBH%2FPeHqRqhb71%0A%2FNQF0j%2BY%2FZNWjRhp2Q%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984526/d023b9b4d1985f5ad336185d/8Uh0wT6LlCW857FQVvzWKZrwaVhmn1QDsxMFpKfXc-ybTWdh-vXjvKOvj9zULp14LsQfR9ukg6m8rrtOn2Q7ORCo7dmzdObpj9d--B8rWLYadYvo1ufF7NlXwcBTOSmEYSnwiy_yaI_7iMboEDHx4No?expires=1779768000&signature=7106da72c13b2a60d9906c1358f811b02dba7823b1588c32cdef8d1c142ececf&req=fCgkH8F6mINZFb4f3HP0gD9dOVAL%2B%2BZgmR7PrUCVumBCafoBH%2FPeHqRqhb71%0A%2FNQF0j%2BY%2FZNWjRhp2Q%3D%3D%0A)

When the registration is complete, the Entra portal displays the **App registrations > Overview** page. Copy the **Application (client) ID** listed for TextUs.

## Step 3: Add a client secret

A client secret is a string value an app can use to identify itself. To add client secrets to your TextUs app registration in the Microsoft Entra admin center portal, complete the following steps:

1. On the left sidebar, click **Applications > App registrations > All applications > TextUs**.
2. Click **Certificates & secrets > Client secrets > New client secret**.
3. In the **Descriptions** field, enter **Production**.
4. On the **Expires** dropdown menu, select **730 days (24 months)**.
5. Click **Add**.
6. After the client secret is created, copy the secret’s **Value** to your clipboard (not the Secret ID). Note that after you leave this page, the secret value is **never** displayed again and you will not be able to access this information later.

## Step 4: Add API permissions

For the steps in this section, you will need to add two API permissions in the Microsoft Entra admin center portal: one for Microsoft Dynamics 365 CRM and one for Microsoft Graph. The Microsoft Dynamics 365 CRM permission is needed to log messages as an authenticated user, and the Microsoft Graph permission is needed to authenticate application permissions through SSO.

1. On the left sidebar, click **Applications > App registrations > All applications > TextUs**.
2. Click **API permissions > Add a permission**.
3. Click **Dynamics CRM**, then click **Delegated permissions**.
4. In the **Select permissions** search field, enter **user\_impersonation**.
5. Click the checkbox next to the **user\_impersonation** permission, then click **Add permission**.
6. On the **API permission** menu, click **Add a permission**.
7. Click **Microsoft Graph**, then click **Delegated permissions**.
8. In the **Select permissions** search field, enter **User.Read**.
9. Click the checkbox next to the **User.Read** permission, then click **Add permission**.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984536/7f4644e346914870254e7472/Ld8GM4wsOswnBfsbrr76lJu8YxRwOhJrmYTZb9vnWE1wbqTuldgAPP_k3lxcOJlw1TBBCy_VVNtDhOWhNsUQ6yqrmvUeSnbvUHCAC1sDnf_x3iR3EYrC2h-FoYdcQBRx40GnX9Tv25fkBBGoJYpuSBs?expires=1779768000&signature=94a06debc29dd65b3332ff8accb90e76cae2bc269773266b6c31385693ba1cd4&req=fCgkH8F6mIJZFb4f3HP0gKWVW%2BFq8c5AnaTtPxf4EhGrH3JIYveOWQ5PM%2FsB%0Av2mhklPBLM1XSzJkuQ%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984536/7f4644e346914870254e7472/Ld8GM4wsOswnBfsbrr76lJu8YxRwOhJrmYTZb9vnWE1wbqTuldgAPP_k3lxcOJlw1TBBCy_VVNtDhOWhNsUQ6yqrmvUeSnbvUHCAC1sDnf_x3iR3EYrC2h-FoYdcQBRx40GnX9Tv25fkBBGoJYpuSBs?expires=1779768000&signature=94a06debc29dd65b3332ff8accb90e76cae2bc269773266b6c31385693ba1cd4&req=fCgkH8F6mIJZFb4f3HP0gKWVW%2BFq8c5AnaTtPxf4EhGrH3JIYveOWQ5PM%2FsB%0Av2mhklPBLM1XSzJkuQ%3D%3D%0A)

## Step 5: Create an application user

Adding the TextUs web app as an application user to your MS Dynamics account allows your integration to securely log your team’s TextUs conversation in your MS Dynamics contact record activity fields.

**Note**: The following roles are required to further customize the TextUs application user:

* Sales system access is required to query a user when logging messages as notes.
* The system customizer role is required to create custom activity

1. Log in to the [Power Platform admin center](https://admin.powerplatform.microsoft.com/home) as a System Administrator.
2. On the left sidebar, click **Environments**, then select the environment that contains your MS Dynamics instance.
3. Click **Settings > Users + permissions > Application users**.
4. Click **New app user**, then configure the following details:

   * App: Select **TextUs**
   * Business unit: Select **org54f3edae**
   * Security Roles: Add the following security roles:

     + Activity Feeds
     + App Profile User
     + Basic User
     + Bot Author
     + Customer service app access
     + Sales system access
     + System Customizer

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984542/ddc19af17d075cc042e98fd9/3bmeZMyxGvGFY0f912v-kzmzJtoY7MOaPXDiAfgw9uGhp26naPHPu6Y6wz4xQqyS_gHf70TksCUTqZ1Ey3oCVpI1I9orLRAkGcncabcE4lGAljONX1-Qivmho2YNq54VuRqkR-reSQKnqZR5DDGEs80?expires=1779768000&signature=448ba52098ec0f47322d465214266a0ffc7080e0ceb8632f70d79c4ac1a8a448&req=fCgkH8F6mIVdFb4f3HP0gI6eIMloZC1TeGXp%2BBKLXfOQfBdvL1mNLc4R8xSr%0AE2rZr7dDymSkASxqqA%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984542/ddc19af17d075cc042e98fd9/3bmeZMyxGvGFY0f912v-kzmzJtoY7MOaPXDiAfgw9uGhp26naPHPu6Y6wz4xQqyS_gHf70TksCUTqZ1Ey3oCVpI1I9orLRAkGcncabcE4lGAljONX1-Qivmho2YNq54VuRqkR-reSQKnqZR5DDGEs80?expires=1779768000&signature=448ba52098ec0f47322d465214266a0ffc7080e0ceb8632f70d79c4ac1a8a448&req=fCgkH8F6mIVdFb4f3HP0gI6eIMloZC1TeGXp%2BBKLXfOQfBdvL1mNLc4R8xSr%0AE2rZr7dDymSkASxqqA%3D%3D%0A)

## Step 6: Update the TextUs User Icon

1. In your Dynamics Environment, click the gear icon and select **Advanced Settings**.
2. On the **Business Management** page, click the **Settings** dropdown menu and select **Security > Users**.
3. On the **Enabled Users** page, search for **# TextUs** in the **Search for records field**.
4. On the **# TextUs** user profile, click the user image and update the user profile image using the following image file:

   * [TextUsAppIcon.png](https://drive.google.com/file/d/13IQ0HHNyBsreBvwmjlZUsVk83pw0bCnC/view?usp=sharing)

[![image1.png](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984548/adcf51d85104afe5cf1a2c99/OwNnMKcFPTcZEVUAe1Wtv__U5-dCrLLPxaYpeZJ84q1zE1vM924D3n47Bks2PZT-xot1AYZSuMWMUjatf05dU7jNksamu3B8kBLoH4Ih-okyzpq3K3HWtnlaMv1LzepWm7rFBtfNrRrW8YH1K3Ofi-Y?expires=1779768000&signature=fd5ee3d523bb28af5187db9101e578ecab2eb6308d90a3c35058650aad6ec3ef&req=fCgkH8F6mIVXFb4f3HP0gLtW1GpacHLd6ANeTXD71zWUouRbrCFUHwqs20Zm%0AGd%2BHOAoF3PPWAAtn5w%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/883984548/adcf51d85104afe5cf1a2c99/OwNnMKcFPTcZEVUAe1Wtv__U5-dCrLLPxaYpeZJ84q1zE1vM924D3n47Bks2PZT-xot1AYZSuMWMUjatf05dU7jNksamu3B8kBLoH4Ih-okyzpq3K3HWtnlaMv1LzepWm7rFBtfNrRrW8YH1K3Ofi-Y?expires=1779768000&signature=fd5ee3d523bb28af5187db9101e578ecab2eb6308d90a3c35058650aad6ec3ef&req=fCgkH8F6mIVXFb4f3HP0gLtW1GpacHLd6ANeTXD71zWUouRbrCFUHwqs20Zm%0AGd%2BHOAoF3PPWAAtn5w%3D%3D%0A)

## Step 7: Enable your Microsoft Dynamics integration in TextUs

After you have completed the TextUs integration process in MS Dynamics, follow the steps below to enable your integration in the TextUs web app.

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. Click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View.**

   [![](https://downloads.intercomcdn.com/i/o/964562651/e6722ae89006e4012d13b721/image.png?expires=1779768000&signature=f3c413eea0990184c9d8e26e755b809fa3d6bdb48ba4521642085981c5040a21&req=fSYjE898m4ReFb4f3HP0gA98huaECf%2Fca%2FUoRRr37PT2aEgW4TYu5yIAwC85%0AfpA%3D%0A)](https://downloads.intercomcdn.com/i/o/964562651/e6722ae89006e4012d13b721/image.png?expires=1779768000&signature=f3c413eea0990184c9d8e26e755b809fa3d6bdb48ba4521642085981c5040a21&req=fSYjE898m4ReFb4f3HP0gA98huaECf%2Fca%2FUoRRr37PT2aEgW4TYu5yIAwC85%0AfpA%3D%0A)
4. Click the **Settings** tab, then click **Account Settings > Integrations**.
5. Under **Available** integrations, find the MS Dynamics box and click **Connect**.
6. Enter the following information from the MS Dynamics setup instructions in the previous sections:

   * Client ID
   * Client Secret
   * Tenant ID
   * Organization URL
7. Click **Authorize**. The integration process is complete. MS Dynamics will now be displayed underneath **Connected** on the **Integrations** page.

## Update your conversation logging settings (optional)

By default, your TextUs account logs individual messages back to the matching contact records in MS Dynamics. If you want to have your TextUs account’s message logged in batches, complete the following steps:

1. In the TextUs web app, log in to your Org Admin account.
2. Click the **Settings** tab, then click **Account Settings > Integrations**.
3. Find the MS Dynamics box and click **Manage**.
4. On the Message Logging tab, toggle on **Use batch message logging**.
5. Under **Conversation duration**, select how often to log your account’s conversations to a single note in a contact record.
6. Under **Batch frequency,** select the frequency for logging new messages to Microsoft Dynamics.
7. Click **Save** to update your settings.

---

Related Articles

[How to set up the Erecruit integration](https://docs.textus.com/en/articles/8594074-how-to-set-up-the-erecruit-integration)[How to set up SSO in TextUs with Okta](https://docs.textus.com/en/articles/8672725-how-to-set-up-sso-in-textus-with-okta)[How to use the TextUs Microsoft Dynamics integration](https://docs.textus.com/en/articles/8729059-how-to-use-the-textus-microsoft-dynamics-integration)[How to set up the Greenhouse integration](https://docs.textus.com/en/articles/9574418-how-to-set-up-the-greenhouse-integration)
