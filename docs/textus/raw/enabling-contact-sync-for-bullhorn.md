# Enabling contact sync for Bullhorn

Source: https://docs.textus.com/en/articles/8891819-enabling-contact-sync-for-bullhorn

---

Contact sync for Bullhorn is an additional integration feature that allows you to import and sync your Bullhorn contacts with your TextUs account. After you complete the one-time integration process, you'll be able to do the following:

* Search for and view a Bullhorn contact's details in the TextUs Chrome extension including their Bullhorn ID
* Keep Bullhorn contacts up to date in your TextUs account including SMS opt-out status

**Note**: Your Bullhorn admin should complete the steps in this section to ensure your integration has the correct account settings and permissions.

# How to enable contact sync for Bullhorn

Before contact sync for Bullhorn can be enabled, you’ll need to follow the steps below to update the required items in your Bullhorn ATS. Once the steps are completed, you'll contact the TextUs Support team and provide screenshots to verify the updated settings so they can enable Bullhorn contact sync for your organization.

* [Step 1: Audit your Bullhorn opt-out information](#h_b60b4b633f)
* [Step 2: Add the ‘Opted In - SMS Messages’ column to your List view](#h_af62316a23)
* [Step 3: Update ‘smsOPTin**’** field mapping](#h_3227e73891)
* [Step 4: Update the ‘defaultSMSOptIn**’** value](#h_2dbf1dfbb4)
* [Step 5: Submit proof of the updated settings to TextUs Support](#h_7e5b639620)

**Important Note:** Contact sync for Bullhorn can only be enabled by the TextUs Support team. Following the steps below is required for the TextUs Support team to enable contact sync for your Bullhorn integration.

## Step 1: Audit your Bullhorn opt-out information

First, you must audit your Bullhorn ATS Candidates, Contacts, and Leads to verify that any records that share the same phone number also have the same opt-out status. This ensures compliance with regulations and prevents your text messaging from being affected by incorrect opt-out data.

For more information, see [Opt-in and Consent Management](https://kb.bullhorn.com/ats/Content/BHATS/Topics/optInConsentManagement.htm) and reach out to the Bullhorn support team if you need assistance with your audit.

## Step 2: Add the ‘Opted In - SMS Messages’ column to your List view

Since SMS opt-in status does not display within Bullhorn list views by default, you'll need to ensure you add the 'Opted In - SMS Messages' column into your list views to more easily view and manage them.

**Reminder:** Grab a screenshot of your updatedContacts, Candidates, and Leadslist viewsthat include the **Opted In - SMS Message** column.

1. Log in to Bullhorn and go to **Menu > Contacts**.
2. Click the **Columns** dropdown menu.
3. Search for "Opted In - SMS Messages" in the search field and select it from the list.
4. Click **Save**.   
   ​

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/949561084/8d87f8cd81d5146d818a2b6f/XOIF8fi7XhlePSiH3gBR1ts8acs8d3DXv5xG_fP_-ls8bUA7IIIZ4QBpT2KAvepDBPLpI-IVswLWG61AJ1xDE-Wb4VE5p1e1TPb54iedIZ2JTVV95RTp4x1ba3LLpkG7XKqVdOo5CqJjVWwZhkrn2yA?expires=1779768000&signature=5e5e884056d0a645d721ca74bff3be61e2d1950406983a4cfae3d809c03df485&req=fSQuE89%2FnYlbFb4f3HP0gAO9eIY%2BTnzl3odbHlP3cufNw%2B26%2FcxpRiYQnAXH%0AoEc%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/949561084/8d87f8cd81d5146d818a2b6f/XOIF8fi7XhlePSiH3gBR1ts8acs8d3DXv5xG_fP_-ls8bUA7IIIZ4QBpT2KAvepDBPLpI-IVswLWG61AJ1xDE-Wb4VE5p1e1TPb54iedIZ2JTVV95RTp4x1ba3LLpkG7XKqVdOo5CqJjVWwZhkrn2yA?expires=1779768000&signature=5e5e884056d0a645d721ca74bff3be61e2d1950406983a4cfae3d809c03df485&req=fSQuE89%2FnYlbFb4f3HP0gAO9eIY%2BTnzl3odbHlP3cufNw%2B26%2FcxpRiYQnAXH%0AoEc%3D%0A)
5. Go to **Menu > Candidates** and repeat steps 2 - 5 above for the **Candidates** View.
6. Go to **Menu > Leads** and repeat steps 2 - 5 above for the **Leads** View.

## Step 3: Update ‘smsOPTin**’** field mapping

The **smsOPTin** field mapping settings allow your integration to accurately record and sync any opt-in and out-out status updates between your TextUs and Bullhorn accounts.

**Reminder:** Grab a screenshot of your field mapping for **smsOPTin** that includes the updated **Default Value** for the Contacts, Candidates, and Leads views.

1. Go to **Menu > Admin > Field Mappings**.
2. Click the **Contact** dropdown menu.
3. Search for “smsOPTin” in the **Field** search field.
4. Click the **smsOPTin** dropdown menu and change **Default Value** from **0** to **1**.   
   ​

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/949561092/1b99ef04672b8c2289dc7707/C5R-fTiUyxz8Mog0S31NKyL2_JqnZYufNaj63lhhzCbbgMYJ2r_j8tAQKMbUbZJ5UqdlLzPFMrWXGp3WpUPuw2weYsF1a-Hl4FX2XjtcXiuF9glgx9tIIabs8hXAy0e0fYX8Gi07bYtiF2a3J_BXzlU?expires=1779768000&signature=dc8a9796d3750828534906d484f9f914fff480601a0078e5a875eeb5ace210f6&req=fSQuE89%2FnYhdFb4f3HP0gD6Jz7RRtBN%2FZcXX7kk8I8HrXlTh7RXbM2lugWy6%0ApJM%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/949561092/1b99ef04672b8c2289dc7707/C5R-fTiUyxz8Mog0S31NKyL2_JqnZYufNaj63lhhzCbbgMYJ2r_j8tAQKMbUbZJ5UqdlLzPFMrWXGp3WpUPuw2weYsF1a-Hl4FX2XjtcXiuF9glgx9tIIabs8hXAy0e0fYX8Gi07bYtiF2a3J_BXzlU?expires=1779768000&signature=dc8a9796d3750828534906d484f9f914fff480601a0078e5a875eeb5ace210f6&req=fSQuE89%2FnYhdFb4f3HP0gD6Jz7RRtBN%2FZcXX7kk8I8HrXlTh7RXbM2lugWy6%0ApJM%3D%0A)
5. Click **Save**.
6. Go to **Menu > Admin > Field Mappings** and repeat steps 2 - 6 above for the **Candidates** View.
7. Go to **Menu > Admin > Field Mappings** and repeat steps 2 - 6 above for the **Lead** View.

## Step 4: Update the ‘defaultSMSOptIn’ value

The **defaultSMSOptIn** field mapping settings allow you to set the default SMS opt-in status for every new contact, candidate, or lead created. We recommend setting the default opt-in status value to ‘true’ so that contacts are opted into SMS by default. However, this may vary based on how your organization handles gathering SMS opt-in consent.

**Reminder:** Grab a screenshot of your **defaultSMSOptIn** settings that include the updated information in the **Value** field.

1. Go to **Menu > Admin > Field System Settings**.
2. Enter "defaultSMSOptIn" in the search field and click **Filter**.
3. Click the **defaultSMSOptIn** dropdown menu and enter the following information in the **Value** field:

   * **{ Lead: True, Candidate: True, ClientContact: True }**
4. Click **Save Changes**.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/949561096/c092b8f323344737ef4cf3e9/oo0uCsYpf52-SqM1YFkg87Vf3uE5KSJOofpXbXYDl7O9y7mhtqvSHl955CFaOY-dUjEui1fa2ZsBUb78X79ehdttTGI3K7axVCZGT8WJtuubqxcXXxVLecMUu6dicCGa7bzGpPj8w_EmGGWx7mx8JN0?expires=1779768000&signature=b2e4a4909a1b2f0f29fb63c21bd1b63fd112c1dd27208f2bc169064fc3936937&req=fSQuE89%2FnYhZFb4f3HP0gGbvkdJhULnm0QSCav5PgWM11DLZcS1dVb7GW0Hp%0AJE0LS4NDBFSE8DCpuA%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/949561096/c092b8f323344737ef4cf3e9/oo0uCsYpf52-SqM1YFkg87Vf3uE5KSJOofpXbXYDl7O9y7mhtqvSHl955CFaOY-dUjEui1fa2ZsBUb78X79ehdttTGI3K7axVCZGT8WJtuubqxcXXxVLecMUu6dicCGa7bzGpPj8w_EmGGWx7mx8JN0?expires=1779768000&signature=b2e4a4909a1b2f0f29fb63c21bd1b63fd112c1dd27208f2bc169064fc3936937&req=fSQuE89%2FnYhZFb4f3HP0gGbvkdJhULnm0QSCav5PgWM11DLZcS1dVb7GW0Hp%0AJE0LS4NDBFSE8DCpuA%3D%3D%0A)

## Step 5: Verify your account's Contact, Candidate, and Lead opt-in status

To make sure your account's settings are configured correctly for contact sync, we recommend you go back to your Contact, Candidate, and Lead records and use the **Opted in - SMS Messages** filter to view how many records have an **Opted In - SMS Status** set to **No**.

The number of records returned that have an **Opted In - SMS Status** set to **No** will be the number of opt-outs brought over from Bullhorn to Bullhorn Messaging after Contact Sync is enabled.

**Note**: If you have any issues with your opt-in record data, contact Bullhorn Support before enabling Contact Sync.

## Step 6: Submit proof of the updated settings to TextUs Support

After you have completed the steps in the sections above, [submit a ticket](https://help.textus.com/s/contactsupport) and attach screenshots of your updated Bullhorn settings. We will enable contact sync for Bullhorn for your organization and send a confirmation via email once the process is complete.

---

Related Articles

[Update your Bullhorn integration settings](https://docs.textus.com/en/articles/8705908-update-your-bullhorn-integration-settings)[Create custom objects for note logging in Bullhorn](https://docs.textus.com/en/articles/8706021-create-custom-objects-for-note-logging-in-bullhorn)[Troubleshooting the Find Numbers feature in Bullhorn](https://docs.textus.com/en/articles/8712438-troubleshooting-the-find-numbers-feature-in-bullhorn)[How to use the Bullhorn integration](https://docs.textus.com/en/articles/9015014-how-to-use-the-bullhorn-integration)
