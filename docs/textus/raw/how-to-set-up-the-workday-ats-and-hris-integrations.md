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

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492373342/765021295c9a46e9a3449e9422f7/AD_4nXcXBEGfxJbqP4AP5irzVaSpjh5Lxh6pPw22RiZdHnrAvDDge7Ms_JkF-VAU6MYrTKyl_k9aehYZyXwdr-Z2kuiyUD876FcVNNR8g9_UXrpsn0KWdzT2-vWwgnypqSbMmFtdaz37Ig?expires=1779768000&signature=ffd3f2c5f44030dd370961fbb796692e9dcf88b65809284b88ab7ecb1af6af44&req=dSQuFMp5noJbW%2FMW1HO4zcmJ41L%2B0EdkBdxIKyLTFBc%2FzUHbgrnrG6UHgcXj%0AX1L6iz8tQqg%2FS6UUTSY%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492373342/765021295c9a46e9a3449e9422f7/AD_4nXcXBEGfxJbqP4AP5irzVaSpjh5Lxh6pPw22RiZdHnrAvDDge7Ms_JkF-VAU6MYrTKyl_k9aehYZyXwdr-Z2kuiyUD876FcVNNR8g9_UXrpsn0KWdzT2-vWwgnypqSbMmFtdaz37Ig?expires=1779768000&signature=ffd3f2c5f44030dd370961fbb796692e9dcf88b65809284b88ab7ecb1af6af44&req=dSQuFMp5noJbW%2FMW1HO4zcmJ41L%2B0EdkBdxIKyLTFBc%2FzUHbgrnrG6UHgcXj%0AX1L6iz8tQqg%2FS6UUTSY%3D%0A)

1. In the **Account Information** section, enter a username, and enter and confirm a password. This is your **ISU username** and **ISU password**. Save these credentials in a place you can access later, as you’ll need them to authenticate your integration.

   * Important note: The characters "&", "<", and ">" cannot be included in the password.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492373338/e9213615919c15fe12ae33a83df3/AD_4nXeSYNaBSL0Pqbcg-l6IEKeHifJVtc50xvKlQwJKaV4TFZp5o-CpnYiihQ63Y7EuQLxyArvXllQbOMwxku_u5dPJ_lREOoNkKek3Ms5R5PauVpSovI-LqNcw0UQnAQll8w2_eWynWQ?expires=1779768000&signature=977a7f181818d447142e760c844be9dd33d4d398d0c3f234b680751e7b13f38f&req=dSQuFMp5noJcUfMW1HO4zWukdIOmUWtDuGrrco2hiAM7J6yfeqqMf7%2FhhN%2Fs%0AnnAUWLJlfM%2FLWkFUbF8%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492373338/e9213615919c15fe12ae33a83df3/AD_4nXeSYNaBSL0Pqbcg-l6IEKeHifJVtc50xvKlQwJKaV4TFZp5o-CpnYiihQ63Y7EuQLxyArvXllQbOMwxku_u5dPJ_lREOoNkKek3Ms5R5PauVpSovI-LqNcw0UQnAQll8w2_eWynWQ?expires=1779768000&signature=977a7f181818d447142e760c844be9dd33d4d398d0c3f234b680751e7b13f38f&req=dSQuFMp5noJcUfMW1HO4zWukdIOmUWtDuGrrco2hiAM7J6yfeqqMf7%2FhhN%2Fs%0AnnAUWLJlfM%2FLWkFUbF8%3D%0A)

1. Click **OK**.
2. To prevent this password from expiring, you should then add your new ISU to the list of System Users. To do this, use the search box to look for the **Maintain Password Rules** task and select it.

Add your new ISU to the **System Users exempt from password expiration** field and click **OK**.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492373634/91ed288ed4062a9a23c308b6f2d3/AD_4nXfecybROvMba0fc-SzOIQlsrrTaNbR2-nIw2UWsC3vmZkv_scUJDzujjvY8ZuUxQ11SsYe78OiC1n7VQUUhaXps_QCt9a9DtZkyD1NaibBFdzOyV1U-EcibUCHJ11NrCPCYOVoz9Q?expires=1779768000&signature=da9e445f7a78c69696071a80e69a06969240ee7a465a6f0f93a300590b2b1f97&req=dSQuFMp5nodcXfMW1HO4zXcMZRF7xFfdvxSrZOn%2BvAbZNVkMMZeWTyaPn03L%0AcyhT1ozMAj3LNi%2BHT6g%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492373634/91ed288ed4062a9a23c308b6f2d3/AD_4nXfecybROvMba0fc-SzOIQlsrrTaNbR2-nIw2UWsC3vmZkv_scUJDzujjvY8ZuUxQ11SsYe78OiC1n7VQUUhaXps_QCt9a9DtZkyD1NaibBFdzOyV1U-EcibUCHJ11NrCPCYOVoz9Q?expires=1779768000&signature=da9e445f7a78c69696071a80e69a06969240ee7a465a6f0f93a300590b2b1f97&req=dSQuFMp5nodcXfMW1HO4zXcMZRF7xFfdvxSrZOn%2BvAbZNVkMMZeWTyaPn03L%0AcyhT1ozMAj3LNi%2BHT6g%3D%0A)

## Step 2: Create an integration system security group

Next, create an integration security group and assign your new ISU to the group:

1. In the search box, enter **Create Security Group** and select the **Create Security Group** task.
2. On the Create Security Group page, click the Type of Tenant Security Group dropdown and select **Integration System Security Group (Unconstrained)**.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492374507/08724b0dfd93b4c991d174b6b8bb/AD_4nXcvoKqhqOy5rj55pmtsrlVnAoRSfxMTbm6P4geqiDq15zCDSNwW6F8UWzFzCvALrH6RgKO9ImSKt4OdWBY_QR7_ZRHfx0IMtVdnz1F2qa0UfRQ924Cwot5El1RAAEUFFKDbKyHg8g?expires=1779768000&signature=9015bf77c6a530f482845acf05a66f93306f01859fc748b7fb00014a017377cb&req=dSQuFMp5mYRfXvMW1HO4zd8juc9CgvRWz7pj%2FWfCFDOxhwtvGcayPmKSrRHN%0ArSYoznKY1KllpSwZJSQ%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492374507/08724b0dfd93b4c991d174b6b8bb/AD_4nXcvoKqhqOy5rj55pmtsrlVnAoRSfxMTbm6P4geqiDq15zCDSNwW6F8UWzFzCvALrH6RgKO9ImSKt4OdWBY_QR7_ZRHfx0IMtVdnz1F2qa0UfRQ924Cwot5El1RAAEUFFKDbKyHg8g?expires=1779768000&signature=9015bf77c6a530f482845acf05a66f93306f01859fc748b7fb00014a017377cb&req=dSQuFMp5mYRfXvMW1HO4zd8juc9CgvRWz7pj%2FWfCFDOxhwtvGcayPmKSrRHN%0ArSYoznKY1KllpSwZJSQ%3D%0A)

1. In the Name field, enter a name for the group. For example, ISSG\_TEXTUS\_UNCONSTRAINED.
2. Click **OK**.
3. On the Edit Integration System Security Group (Unconstrained) page, go to the **Integration Systems User** field and input the ISU username you created in the previous section.
4. Click **OK**.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492374508/6a8c9b71ab0c4261db0f60b22e87/AD_4nXc8IK_Dr6F7CVXUKcYnGQhT0THB334zipTPEztXUYFyrZdMnsFtkyMrqjTubVV52f3u0e95JII4nQX7--WVhBNhejCFt3oNYS2xztSNAKS5PoiJQzSRhM2EDi3l7214MYSRSiBAMg?expires=1779768000&signature=b1fac93f93e395f1c726758ca5b590f5b7a858745d7c1038f1d923413517119e&req=dSQuFMp5mYRfUfMW1HO4zQdrPDFxU3gBz6JnZ0BOEUqgW31fSvfMjvywTDaV%0A2UxurRHQB8u8pw6UyRg%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492374508/6a8c9b71ab0c4261db0f60b22e87/AD_4nXc8IK_Dr6F7CVXUKcYnGQhT0THB334zipTPEztXUYFyrZdMnsFtkyMrqjTubVV52f3u0e95JII4nQX7--WVhBNhejCFt3oNYS2xztSNAKS5PoiJQzSRhM2EDi3l7214MYSRSiBAMg?expires=1779768000&signature=b1fac93f93e395f1c726758ca5b590f5b7a858745d7c1038f1d923413517119e&req=dSQuFMp5mYRfUfMW1HO4zQdrPDFxU3gBz6JnZ0BOEUqgW31fSvfMjvywTDaV%0A2UxurRHQB8u8pw6UyRg%3D%0A)

## Step 3: Configure domain security policy permissions

Complete the following steps below to grant domain security policy permissions:

1. In the search box, enter **Maintain Permissions for Security Group** and select the **Maintain Permissions for Security Group** task.
2. Set **Operation** to **Maintain**, and enter the name of the security group that you created in the previous section in the **Source Security Group** field.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492375805/618cfa31ac62a183098033559058/AD_4nXe5A-0mK-PIIT1FwFriHRxS0RewyM52eaXN_wAQW-abfo_cKuK3p30tURQeob6pXOeWuTQXPMM28o_uYoq6Xqi0W9Hw0jAbFB3thNv_gsrnKekL8yFRYWislFNXfGDQDGQ4I7ga?expires=1779768000&signature=f982aa858d670e017439d32827ba591c67e24a6675fbe027f4c4b88ea59ff19c&req=dSQuFMp5mIlfXPMW1HO4zQ5dxpaAvVzu%2FH9JjSAt2Q5pJVD8IgIDkBYS9CbU%0Ah%2BZBHs%2BBDCtvQLHg1Sw%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492375805/618cfa31ac62a183098033559058/AD_4nXe5A-0mK-PIIT1FwFriHRxS0RewyM52eaXN_wAQW-abfo_cKuK3p30tURQeob6pXOeWuTQXPMM28o_uYoq6Xqi0W9Hw0jAbFB3thNv_gsrnKekL8yFRYWislFNXfGDQDGQ4I7ga?expires=1779768000&signature=f982aa858d670e017439d32827ba591c67e24a6675fbe027f4c4b88ea59ff19c&req=dSQuFMp5mIlfXPMW1HO4zQ5dxpaAvVzu%2FH9JjSAt2Q5pJVD8IgIDkBYS9CbU%0Ah%2BZBHs%2BBDCtvQLHg1Sw%3D%0A)

1. Click **OK**.
2. On the next screen, click the + button underneath **Domain Security Policy Permissions** to add the following permissions:

[Workday ATS permissions](https://docs.textus.com/en/articles/11138774-required-permissions-for-workday-ats-integration)

[Workday HRIS permissions](https://docs.textus.com/en/articles/11138790-required-permissions-for-workday-hris-integration)

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492376143/a8413a19040577e197100cdc59c7/AD_4nXeUnIrwxd3x3kO2h5rurlY1IinQXSaEANZW3dG-cl9kJeoGPvJqEHzw73Gv2W1W0YRBnG_8iBd5FkC0OMGcb6i8qpjDm5lal0KOi7PGRbkzZ9ReEt7cf99O8qrhg2dkbEkfWQjQPQ?expires=1779768000&signature=39ea19ab7d55fd1779faa3eecd8d6e0430fa358378d49c5581c6d2ec8d9c4607&req=dSQuFMp5m4BbWvMW1HO4zZxt38MkcciT8TI%2B2vvvxf4fR6jdmfNqFyvE2kfC%0AwyttA2lJzDHLvgw1LI0%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492376143/a8413a19040577e197100cdc59c7/AD_4nXeUnIrwxd3x3kO2h5rurlY1IinQXSaEANZW3dG-cl9kJeoGPvJqEHzw73Gv2W1W0YRBnG_8iBd5FkC0OMGcb6i8qpjDm5lal0KOi7PGRbkzZ9ReEt7cf99O8qrhg2dkbEkfWQjQPQ?expires=1779768000&signature=39ea19ab7d55fd1779faa3eecd8d6e0430fa358378d49c5581c6d2ec8d9c4607&req=dSQuFMp5m4BbWvMW1HO4zZxt38MkcciT8TI%2B2vvvxf4fR6jdmfNqFyvE2kfC%0AwyttA2lJzDHLvgw1LI0%3D%0A)

## Step 4: Activate security policy changes

To activate your security policy changes, complete the following steps:

1. In the search box, enter **Activate Pending Security Policy Changes** and select the **Activate Pending Security Policy Changes** task.
2. On the Activate Pending Security Policy Changes menu, enter **ISSG Creation** in the Comment field.
3. Click **OK**.
4. On the next page, select the checkbox for **Confirm**.
5. Click **OK** to save your settings.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492376682/6c3466642cf3e8891781340868bf/AD_4nXeCx9GE4B93-DcS3HLIVD9whFbow813s5sjcKth4kQn6Y0Q4p0dSHLxGUerzfa2IbCdSNdj-nEbkXwQOqZgIj3wrzB5LnmCFw1NykL7JcPpCuGFcOdoGMe56fL5u4u_jGTgM2B6EA?expires=1779768000&signature=b053d20c3878bcf8b6c8b244ec57cb27475218f7e61a24bff37452f724802848&req=dSQuFMp5m4dXW%2FMW1HO4zWQziT3v%2BQ0yw3ccySQ6W7aztRiWbEYdesgmmsHI%0AKzPI89GtRxT%2BgBW8H%2Bc%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492376682/6c3466642cf3e8891781340868bf/AD_4nXeCx9GE4B93-DcS3HLIVD9whFbow813s5sjcKth4kQn6Y0Q4p0dSHLxGUerzfa2IbCdSNdj-nEbkXwQOqZgIj3wrzB5LnmCFw1NykL7JcPpCuGFcOdoGMe56fL5u4u_jGTgM2B6EA?expires=1779768000&signature=b053d20c3878bcf8b6c8b244ec57cb27475218f7e61a24bff37452f724802848&req=dSQuFMp5m4dXW%2FMW1HO4zWQziT3v%2BQ0yw3ccySQ6W7aztRiWbEYdesgmmsHI%0AKzPI89GtRxT%2BgBW8H%2Bc%3D%0A)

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

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492385116/1a29daf3617549d2103d1a6b774f/AD_4nXe5oeWiovEckA3HxQmopDwcTvKrAxUVC20xNOZvMH4hYn_nhtUnLi1G7kawfnTSa6vhYgeinTzLFSASsMaYNQOvcW9kygSeBavdMdk9UKyKnRXGsEj9WvOOZ79KVLAby515nPGd0g?expires=1779768000&signature=c3670acda170097f605992a7084d1d9737ed95934e45f7a3ee0fb491ddb2f2b6&req=dSQuFMp2mIBeX%2FMW1HO4zUblLY3bsc9FfOPDfY8BP5pCYc1RO3szMi8mNV7p%0AS9nd%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1492385116/1a29daf3617549d2103d1a6b774f/AD_4nXe5oeWiovEckA3HxQmopDwcTvKrAxUVC20xNOZvMH4hYn_nhtUnLi1G7kawfnTSa6vhYgeinTzLFSASsMaYNQOvcW9kygSeBavdMdk9UKyKnRXGsEj9WvOOZ79KVLAby515nPGd0g?expires=1779768000&signature=c3670acda170097f605992a7084d1d9737ed95934e45f7a3ee0fb491ddb2f2b6&req=dSQuFMp2mIBeX%2FMW1HO4zUblLY3bsc9FfOPDfY8BP5pCYc1RO3szMi8mNV7p%0AS9nd%0A)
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

---

Related Articles

[How to use the TextUs Workday integration](https://docs.textus.com/en/articles/8729051-how-to-use-the-textus-workday-integration)[How to set up the Oracle HCM integration](https://docs.textus.com/en/articles/10175533-how-to-set-up-the-oracle-hcm-integration)[April Updates: Notes Within Conversation Threads, Streamlined Settings Navigation, and More](https://docs.textus.com/en/articles/11013818-april-updates-notes-within-conversation-threads-streamlined-settings-navigation-and-more)[Required permissions for Workday ATS integration](https://docs.textus.com/en/articles/11138774-required-permissions-for-workday-ats-integration)[Required permissions for Workday HRIS integration](https://docs.textus.com/en/articles/11138790-required-permissions-for-workday-hris-integration)
