# How to set up SSO in TextUs with Okta

Source: https://docs.textus.com/en/articles/8672725-how-to-set-up-sso-in-textus-with-okta

---

You can enable Single Sign-On (SSO) with Okta for your TextUs account to allow your users to easily and securely log in the TextUs web app, mobile app, and Chrome extension.

This guide provides you with instructions for configuring service provider-initiated (SP-initiated) SSO with Okta. Note that SSO Okta for TextUs users can only authenticate users that already exist in your TextUs account. It does not provision new users, update a user’s TextUs password, or update user metadata from their Okta profile.

# Getting started with Okta SSO

**Note**: Your Okta admin should complete the steps in this guide to ensure your configuration has the correct account settings and permissions.

The TextUs application is configured for OIDC (OpenID Connect). To integrate Okta SSO with your TextUs account, complete the following steps:

* [Step 1: Configure your Okta account](#h_470002a232)
* [Step 2: Request the configuration](#h_e8748d5d14)

## Step 1: Configure your Okta account

**Note**: When configuring your Okta account, your Okta users must have an active TextUs account, and their Okta login email must match their TextUs login email.

1. Log in to Okta as an administrator, then click the **Admin** button to access the administrator dashboard.
2. On the sidebar menu, click **Applications**, then select **Applications** in the dropdown.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900596762/8faf10cf024756997436d648/nkSHMkXsqv6PLzXFI0j3X6ZU3mfvUp87iUWFqb3py3JknWww4i8jwoKdYnEsx0mUSnmus31-ZE56xVMEYStPN1feKIgjqDjyIaOE4hPwPAlOq64FQtZczRj-vhuaYn0Wc8_-WPT1t3iyQfvWN7Lbom8?expires=1779768000&signature=e45e4cc624fc3ffba421c60a292ada7bfa9e412913da1ad8cd3e7bb536e933b3&req=fSAnE8B4moddFb4f3HP0gAbGuQJi3HSyQtixE4XVDuzYS13InG2RY2XOwl14%0AgYo%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900596762/8faf10cf024756997436d648/nkSHMkXsqv6PLzXFI0j3X6ZU3mfvUp87iUWFqb3py3JknWww4i8jwoKdYnEsx0mUSnmus31-ZE56xVMEYStPN1feKIgjqDjyIaOE4hPwPAlOq64FQtZczRj-vhuaYn0Wc8_-WPT1t3iyQfvWN7Lbom8?expires=1779768000&signature=e45e4cc624fc3ffba421c60a292ada7bfa9e412913da1ad8cd3e7bb536e933b3&req=fSAnE8B4moddFb4f3HP0gAbGuQJi3HSyQtixE4XVDuzYS13InG2RY2XOwl14%0AgYo%3D%0A)
3. On the **Applications** page, click **Browser App Catalog**.
4. Under **Browse App Integration Catalog**, enter “TextUs” in the search field and select **TextUs OIDC** from the results.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900596779/f2aa4b86478d2b520782e29b/euCLfT8KLvIVm37JyM-EpAcNpy7c2H3-hzOT5j8cQu23bJqxYD4DQ_QVLumpSRT9ti6IgJ3PISW780NNYt8qFR1OrvQuZ67adzyVYxZ6CJ6NAfsdvLaOPqWKjsT40PmbE1VPScyGUiupQZZYtb-RaUE?expires=1779768000&signature=62890cd1dcfed63892845c8929e66460cd5fa7baf065ced539c8a3ee8c9ee145&req=fSAnE8B4moZWFb4f3HP0gKa5F%2F1Olj1qam72677lykYoWBxX6lUAULLHoTg6%0Ac1M%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900596779/f2aa4b86478d2b520782e29b/euCLfT8KLvIVm37JyM-EpAcNpy7c2H3-hzOT5j8cQu23bJqxYD4DQ_QVLumpSRT9ti6IgJ3PISW780NNYt8qFR1OrvQuZ67adzyVYxZ6CJ6NAfsdvLaOPqWKjsT40PmbE1VPScyGUiupQZZYtb-RaUE?expires=1779768000&signature=62890cd1dcfed63892845c8929e66460cd5fa7baf065ced539c8a3ee8c9ee145&req=fSAnE8B4moZWFb4f3HP0gKa5F%2F1Olj1qam72677lykYoWBxX6lUAULLHoTg6%0Ac1M%3D%0A)
5. Click **Add Integration** to add the app to your organization.
6. On the **Add TextUs** page under **General settings**, enter an optional application label or use the default label.
7. Click **Done**.
8. Go to the **Assignments** tab, then click the **Assign** dropdown to add people or groups to your integration.

   * If you select **Assign to People**, you must add each individual user to your TextUs SSO integration.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900596790/334686843838764ea141ea41/BQlq9qttyzbWOrvrj4QwHsxTiGWoFUQeyyCx0UQFtnhoLVKG9u6FBLF0zcOzafczZcd-8Y6dz6P22yWe5m4oV6j3KB8IW2ZweA1jG3iVmUXSCrimlBMHfo0bQiuTVQ-d4RzGqac2c8MLY2ToDRcD1kI?expires=1779768000&signature=3fceea69017cb0b69ec9b87534f8403aa7321a38aee84602fcec38bfef67bfc6&req=fSAnE8B4mohfFb4f3HP0gNRe36ld602exWiqTSSPG1Ka5tViNBp7AVz%2BGPG6%0AIlQ%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900596790/334686843838764ea141ea41/BQlq9qttyzbWOrvrj4QwHsxTiGWoFUQeyyCx0UQFtnhoLVKG9u6FBLF0zcOzafczZcd-8Y6dz6P22yWe5m4oV6j3KB8IW2ZweA1jG3iVmUXSCrimlBMHfo0bQiuTVQ-d4RzGqac2c8MLY2ToDRcD1kI?expires=1779768000&signature=3fceea69017cb0b69ec9b87534f8403aa7321a38aee84602fcec38bfef67bfc6&req=fSAnE8B4mohfFb4f3HP0gNRe36ld602exWiqTSSPG1Ka5tViNBp7AVz%2BGPG6%0AIlQ%3D%0A)
9. After you finish adding users, click the **Sign On** tab and copy the following information:

   * **Client ID**
   * **Client Secret**
   * **Okta Domain**

* You will need to provide this information to the TextUs Support team when requesting your Okta SSO configuration.

## Step 2: Request the configuration

Next, submit a support request to the TextUs Help Center to enforce SSO through Okta. The following is an example support request:

*Please enable the following domains for Okta SSO to our TextUs account for Example Organization. We have authorized the TextUs application in Okta already.*

* *My email domain is: @example.com*
* *The URL to my Okta installation is: example.okta.com*
* *The Client ID: XXXXXXX*
* *The Client Secret is: XXXXXXX*

A TextUs support representative will contact you to confirm the start date and time for Okta SSO enforcement.

When setup is complete, your users will be able to log in to TextUs using Okta from the login screen of the web app, mobile app, or Chrome extension. If you have any questions or issues during the setup process, contact [TextUs Support](https://help.textus.com/s/contactsupport).

---

Related Articles

[How to set up the Microsoft Dynamics integration](https://docs.textus.com/en/articles/8590078-how-to-set-up-the-microsoft-dynamics-integration)[How to set up the JobDiva integration](https://docs.textus.com/en/articles/8594166-how-to-set-up-the-jobdiva-integration)[How to set up SSO in TextUs with Azure](https://docs.textus.com/en/articles/8673201-how-to-set-up-sso-in-textus-with-azure)[Single sign-on (SSO) overview](https://docs.textus.com/en/articles/8673289-single-sign-on-sso-overview)[How to set up the Oracle Taleo integration](https://docs.textus.com/en/articles/10167203-how-to-set-up-the-oracle-taleo-integration)
