# How to set up SSO in TextUs with Azure

Source: https://docs.textus.com/en/articles/8673201-how-to-set-up-sso-in-textus-with-azure

---

You can enable Single Sign-On (SSO) with Azure for your TextUs account to allow your users to easily and securely log in the TextUs web app, mobile app, and Chrome extension.

This guide provides you with instructions for requesting and activating SSO with Azure.

# Getting started with Azure SSO

**Note**: Your Azure admin should complete the steps in this guide to ensure your configuration has the correct account settings and permissions.

To integrate Azure SSO with your TextUs account, complete the following steps:

* Step 1: Locate your domain in Azure AD
* Step 2: Request the configuration
* Step 3: Activate the connection

## Step 1: Locate your domain in Azure AD

To enable Azure SSO, you will need to provide TextUs with your primary Azure AD domain name found in the **Primary domain** field on the **Overview** tab of your Azure AD setup.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900704182/f840bb9fe0db6adc8562f0dd/0kAn73RfwB70SR5kwG6hUJzAuQMsF82wN9SohiDQsMvpaDcn-hWqQLO7HjvGyjJtCn6_xPlnbJzVqBuP0Zg7VNIVRVH1SZicKweKf9GCkAKKohXKAamRuhfaqwGilMAVQRR002dTLlnBhGULStTbPU5wUoW6ZGdGqW9qfvWrnM2rvrQIxTU91vKdB8BW5w?expires=1779768000&signature=ef91464cc0c2e3c1d404a16cba633340ce88f30719e76564c1034dfaecb0e13d&req=fSAnEcl6nIldFb4f3HP0gP5JQonHdOyme1pAdjQHnQTXpdspSRJVVsd8VYfN%0ATTfmPGDFJW9n3d2OlA%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900704182/f840bb9fe0db6adc8562f0dd/0kAn73RfwB70SR5kwG6hUJzAuQMsF82wN9SohiDQsMvpaDcn-hWqQLO7HjvGyjJtCn6_xPlnbJzVqBuP0Zg7VNIVRVH1SZicKweKf9GCkAKKohXKAamRuhfaqwGilMAVQRR002dTLlnBhGULStTbPU5wUoW6ZGdGqW9qfvWrnM2rvrQIxTU91vKdB8BW5w?expires=1779768000&signature=ef91464cc0c2e3c1d404a16cba633340ce88f30719e76564c1034dfaecb0e13d&req=fSAnEcl6nIldFb4f3HP0gP5JQonHdOyme1pAdjQHnQTXpdspSRJVVsd8VYfN%0ATTfmPGDFJW9n3d2OlA%3D%3D%0A)

## Step 2: Request the configuration

Next, submit a support request to the TextUs Help Center to enforce SSO through Azure. The following is an example support request:

*Please enable the following domains for SSO to our TextUs account for Example Incorporated. Our identity provider is Azure AD.*

* *exampleIncorporated.com*
* *exampleCorporation.com*
* *example.com*

## Step 3: Activate the connection

After the TextUs Customer Experience team confirms that the domains are enabled for SSO, complete the following steps:

1. Go to <https://next.textus.com/>.
2. Enter your email address associated with one of the domains listed in the previous section.
3. On the pop up menu, click **Log in with Azure**.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900704188/1c30f09d930e52335c4dc32d/lJQlWPE6FwaL_TpbDp-fjm5f7wib2bIYMHSxVEjmyU6DdBRSTtGDXAyJcqJHpPL9CDR1ipOb2VSBDUScheOlE0ixVhQlMkWWPxEQLUoH6l8saJxQX7jXwE32c5hCPmfC_W9W_ppW1hRSU9dPtzI7lk_Jq_Avzt-6G-1itpA2GHnYs7dAGv_-q-A92AZHZQ?expires=1779768000&signature=1655956ee87067f75056ccfbc7ef7751e5577d4d9a54a99a102b3c704208b6c2&req=fSAnEcl6nIlXFb4f3HP0gPWtFZdiZwf7%2B%2B56L40GmV%2FV2KbAjeRnBsrbT0JI%0AR0Q%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/900704188/1c30f09d930e52335c4dc32d/lJQlWPE6FwaL_TpbDp-fjm5f7wib2bIYMHSxVEjmyU6DdBRSTtGDXAyJcqJHpPL9CDR1ipOb2VSBDUScheOlE0ixVhQlMkWWPxEQLUoH6l8saJxQX7jXwE32c5hCPmfC_W9W_ppW1hRSU9dPtzI7lk_Jq_Avzt-6G-1itpA2GHnYs7dAGv_-q-A92AZHZQ?expires=1779768000&signature=1655956ee87067f75056ccfbc7ef7751e5577d4d9a54a99a102b3c704208b6c2&req=fSAnEcl6nIlXFb4f3HP0gPWtFZdiZwf7%2B%2B56L40GmV%2FV2KbAjeRnBsrbT0JI%0AR0Q%3D%0A)
4. Click **Allow** on the **TextUs is requesting access to your Azure AD Domain** pop up,
5. The domain is authorized for Azure users to log in to TextUs. If you have multiple domains, repeat steps 1-4 to authorize each additional domain.

Your users can now log in to TextUs using Azure from the login screen of the web app, mobile app, or Chrome extension. If you have any questions or issues during the setup process, contact [TextUs Technical Support.](https://docs.textus.com)

---

Related Articles

[How to set up the BlueSky integration](https://docs.textus.com/en/articles/8590087-how-to-set-up-the-bluesky-integration)[How to set up the JobDiva integration](https://docs.textus.com/en/articles/8594166-how-to-set-up-the-jobdiva-integration)[How to set up the LaborEdge integration](https://docs.textus.com/en/articles/8594292-how-to-set-up-the-laboredge-integration)[How to set up SSO in TextUs with Okta](https://docs.textus.com/en/articles/8672725-how-to-set-up-sso-in-textus-with-okta)[How to connect TextUs to Zapier](https://docs.textus.com/en/articles/12109888-how-to-connect-textus-to-zapier)
