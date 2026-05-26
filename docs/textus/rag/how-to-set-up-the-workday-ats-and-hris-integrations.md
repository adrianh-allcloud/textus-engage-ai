# How to set up the Workday ATS and HRIS integrations

Source: https://docs.textus.com/en/articles/8594264-how-to-set-up-the-workday-ats-and-hris-integrations

---

The TextUs integration for Workday ATS and HRIS connects your TextUs accounts with your Workday instance so that you can do the following:

* Import phone numbers from Workday into TextUs using the TextUs Chrome extension.
* Send and receive text messages with candidates and employees in your Workday account using the TextUs web app, Chrome extension, or mobile app.
* Log your team’s text conversations back to Workday candidate records (not supported for Employee records).

# Getting started with your Workday integration

**Note**: Your Workday admin should complete the steps in this guide to ensure your integration has the correct account settings and permissions. This process should only need to be completed one time.

Before you authenticate the integration within TextUs, you will need to gather the following information from your Workday account:

* ISU Username
* ISU Password
* Web Services Endpoint URL

We recommend that you write each of these down as we guide you through where to find them so that when you enable your integration within TextUs you can easily copy over each required credential.

## Step 1: Set up your integration system user (ISU)

Complete the steps in the sections below to set up your integration system user (ISU).

1. Log in to your Workday account as an administrator.
2. In the search box, enter **Create Integration System User**.
3. Select the **Create Integration System User** task.

1. In the **Account Information** section, enter a username, and enter and confirm a password. This is your **ISU username** and **ISU password**. Save these credentials in a place you can access later, as you’ll need them to authenticate your integration.

   * Important note: The characters "&", "<", and ">" cannot be included in the password.

1. Click **OK**.
2. To prevent this password from expiring, you should then add your new ISU to the list of System Users. To do this, use the search box to look for the **Maintain Password Rules** task and select it.

Add your new ISU to the **System Users exempt from password expiration** field and click **OK**.

## Step 2: Create an integration system security group

Next, create an integration security group and assign your new ISU to the group:

1. In the search box, enter **Create Security Group** and select the **Create Security Group** task.
2. On the Create Security Group page, click the Type of Tenant Security Group dropdown and select **Integration System Security Group (Unconstrained)**.

1. In the Name field, enter a name for the group. For example, ISSG\_TEXTUS\_UNCONSTRAINED.
2. Click **OK**.
3. On the Edit Integration System Security Group (Unconstrained) page, go to the **Integration Systems User** field and input the ISU username you created in the previous section.
4. Click **OK**.

## Step 3: Configure domain security policy permissions

Complete the following steps below to grant domain security policy permissions:

1. In the search box, enter **Maintain Permissions for Security Group** and select the **Maintain Permissions for Security Group** task.
2. Set **Operation** to **Maintain**, and enter the name of the security group that you created in the previous section in the **Source Security Group** field.

1. Click **OK**.
2. On the next screen, click the + button underneath **Domain Security Policy Permissions** to add the following permissions:

[Workday ATS permissions](https://docs.textus.com/en/articles/11138774-required-permissions-for-workday-ats-integration)

[Workday HRIS permissions](https://docs.textus.com/en/articles/11138790-required-permissions-for-workday-hris-integration)

## Step 4: Activate security policy changes

To activate your security policy changes, complete the following steps:

1. In the search box, enter **Activate Pending Security Policy Changes** and select the **Activate Pending Security Policy Changes** task.
2. On the Activate Pending Security Policy Changes menu, enter **ISSG Creation** in the Comment field.
3. Click **OK**.
4. On the next page, select the checkbox for **Confirm**.
5. Click **OK** to save your settings.

## Step 5: Validate the authentication policy

To validate your authentication policy, complete the following steps:

1. In the search box, enter **Manage Authentication Policies** and select the **Manage Authentication Policies** task.
2. Click **Edit** on the Authentication policy row.
3. Under **Authentication Allowlist** andthen **Authentication Ruleset**, click the + button to create a new Authentication Rule.
4. Enter the following information:

   * **Authentication Rule Name**: can be anything
   * **Security Group**: The name of the security group you created in Step 2
   * Authentication Condition Name: can be anything
   * **Authentication Conditions**: **Any**
   * **Allowed Authentication Types**: either **Specific: User Name Password** or **Any**.
5. To activate the changes you just made, go to the search box and enter **Activate All Pending Authentication Policy Changes**. Select the Activate All Pending Authentication Policy Changes task.
6. Proceed to the next screen and **confirm** your changes.

**Note**: You don't have to create a new Authentication Rule if you already have an existing one with Allowed Authenticated Types set to Specific: User Name Password or Any. You can add the security group you created to that rule instead. ​

You will need to create a new rule if SAML is the only Authentication Rule you see for "Allowed Authentication Types."

## Step 6: Fetch the Web Services Endpoint URL

Next you will need to fetch the Web Services Endpoint URL from your web service. You will need this information to complete the integration process in the TextUs web app.

1. In the search box, enter **Public Web Services** and select the **Public Web Services** report.
2. Click the three dots next to **Recruiting**.
3. Select **Web Service** > **View WSDL**.
4. On the page that loads (it may take a few moments to appear), search for “soapbind:address”. It should appear under **RecruitingService** for ATS, and **Human\_ResourcesService** for HRIS.
5. Copy the full URL on the “soapbind:address” line. It should have a similar format to *<https://wd2-impl-services1.workday.com/ccx/service/acme/Human_Resources/v43.0>*. This is your Web Services Endpoint URL. Save this alongside your other credentials (ISU username and password) to use in the next section.

## Step 7: Enable the Workday integration in TextUs

Now that you have completed the configuration process in your Workday account, complete the following steps to enable your Workday integration in TextUs:

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. Click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View**.

4. Go to **Settings** > **Organization settings** > **Integrations**.
5. Under **Available integrations**, find the **Workday: ATS** or **Workday: HRIS** box and click **Connect**.
6. Enter the following information:

   * **Username**: Your ISU username.
   * **Password**: Your ISU password.
   * **Web Services Endpoint URL**: The endpoint address copied from the WSDL.
7. Click **Authorize**.
8. The integration process is complete. Workday ATS or HRIS will now display under **Connected** on the Integrations page.

# Switching to Workday: ATS from Workday (Legacy)

If you are currently using the previous version of the TextUs Workday integration, we ask that you switch to the Workday: ATS integration by **June 23rd 2025**.

To set up the Workday: ATS integration, you can use the same authentication details that you used to set up the previous version of the integration. We suggest that you review the steps above and check to ensure that your ISU and security group have all the required permissions, particularly those listed in [Step 3](#h_a80875cd56).
