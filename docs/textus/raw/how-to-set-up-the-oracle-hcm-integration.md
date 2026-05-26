# How to set up the Oracle HCM integration

Source: https://docs.textus.com/en/articles/10175533-how-to-set-up-the-oracle-hcm-integration

---

The TextUs integration for Oracle Human Capital Management (HCM) connects your TextUs accounts with your Oracle HCM instance so that you can do the following:

* Automatically import employees and sync employee details from Oracle HCM into TextUs.
* Send and receive text messages with employees in Oracle HCM.

Before you begin your integration setup within TextUs, you will need to create a new user within your HCM instance. You will then input the login information for that user within TextUs in order to connect the two platforms.

# Step 1: Create an integration system user

To begin, you will create a new user account within your Oracle HCM instance. You should save the new **User ID** and **Password** for this account, as you will need it in a moment when authenticating your integration within TextUs.

# Step 2: Enable the Oracle HCM integration in TextUs

Now that you have created a new integration system user within Oracle HCM, it’s time to configure the integration within TextUs. To do this, complete the following steps:

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. In the TextUs web app, click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View**.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260829600/8958d2369faf479a22d6c1d587ac/AD_4nXcSOVwBTB4rQJqBNAyywgYQNYvoEngXjsnIsIROR_QV54zqZ60FnNljL6DywNa5ORPPyyYDgCki4CTGbQv6una3-UB0oGSJ61p2TT1EuSoZbq4tgvaiXnHRTPdqhqQdYlsrqvif?expires=1779768000&signature=feb9ee62e6598de5f2a3e28e011e4fca5d104636b28cfdbf84ecd8f4de75e9ab&req=dSIhFsF8lIdfWfMW1HO4zZGwvCdI4Yfd7arzO4BINkQhZsFFPKy1Ifw2YN3k%0A2Fue%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260829600/8958d2369faf479a22d6c1d587ac/AD_4nXcSOVwBTB4rQJqBNAyywgYQNYvoEngXjsnIsIROR_QV54zqZ60FnNljL6DywNa5ORPPyyYDgCki4CTGbQv6una3-UB0oGSJ61p2TT1EuSoZbq4tgvaiXnHRTPdqhqQdYlsrqvif?expires=1779768000&signature=feb9ee62e6598de5f2a3e28e011e4fca5d104636b28cfdbf84ecd8f4de75e9ab&req=dSIhFsF8lIdfWfMW1HO4zZGwvCdI4Yfd7arzO4BINkQhZsFFPKy1Ifw2YN3k%0A2Fue%0A)
4. Click the Settings tab, then click **Account Settings** > **Integrations**.
5. Click find the Oracle HCM box and click **Connect.**

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260830497/f05ec737431fe1911737a66175e5/AD_4nXfNHgJqXmrGnmhEa4MUP3aDNbnlJbFkoDxaeHpfAOeadNNgJVXBwQ9I-K-KR_5YyAOWOeiA6SKmSEhBDxNUjdB2kpLWdCpg_1ImIWWkicBE_ULE-Qa4ZAzRZcIKPeha0F1dseZLqw?expires=1779768000&signature=579252aa7f91c77469749248a9eb121c538598e94eb15f826456249c472921d2&req=dSIhFsF9nYVWXvMW1HO4zfzaC645S790QUk2fp3isHt1j%2B%2BFhJoKxQ%2FBwwPJ%0AL74s%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260830497/f05ec737431fe1911737a66175e5/AD_4nXfNHgJqXmrGnmhEa4MUP3aDNbnlJbFkoDxaeHpfAOeadNNgJVXBwQ9I-K-KR_5YyAOWOeiA6SKmSEhBDxNUjdB2kpLWdCpg_1ImIWWkicBE_ULE-Qa4ZAzRZcIKPeha0F1dseZLqw?expires=1779768000&signature=579252aa7f91c77469749248a9eb121c538598e94eb15f826456249c472921d2&req=dSIhFsF9nYVWXvMW1HO4zfzaC645S790QUk2fp3isHt1j%2B%2BFhJoKxQ%2FBwwPJ%0AL74s%0A)
6. In the modal, you will be prompted to enter your **Oracle HCM Server URL**. Follow the instructions provided within the modal to obtain this, either by finding your welcome email or requesting a new welcome email.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260832508/77fba425732f17f3881044723ea2/AD_4nXfi4dECMpRqUy6QbHjaqzCgFW3GHO0mtCHifNHUSjfAsLw0MsBBi-4FS8UkW_UmsJzloZzTyOyWEKs-CVN3fs2PvMvxeBtyfRdGHcSvHa4hZjxqSnuBZTK7j1bM-qnYMPf7wciuYw?expires=1779768000&signature=29184d80150a067af42a22c7b2c16c5ce72493b8dce1b212d629df1b84445356&req=dSIhFsF9n4RfUfMW1HO4zXoOodOcO7h22Zb%2B0JuunfOtNewG7B17DjOUZKdS%0AwGZ5%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260832508/77fba425732f17f3881044723ea2/AD_4nXfi4dECMpRqUy6QbHjaqzCgFW3GHO0mtCHifNHUSjfAsLw0MsBBi-4FS8UkW_UmsJzloZzTyOyWEKs-CVN3fs2PvMvxeBtyfRdGHcSvHa4hZjxqSnuBZTK7j1bM-qnYMPf7wciuYw?expires=1779768000&signature=29184d80150a067af42a22c7b2c16c5ce72493b8dce1b212d629df1b84445356&req=dSIhFsF9n4RfUfMW1HO4zXoOodOcO7h22Zb%2B0JuunfOtNewG7B17DjOUZKdS%0AwGZ5%0A)
7. You will then be asked for your Oracle HCM credentials. Enter the **User ID** and **Password** for the user account you just created.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260833018/e70fe8daf02ec23139b47dc7738b/AD_4nXf8Yv4PvbuTFCdu8WWoTEaugp8meIm6Frtwo6y7NcVpg5Se8haE_rFMCdFvGfPXhzL-M7e-wvCipgjlxmPDOQcnINdObM__5o5FtimKxFC49Ksa5mXBgkTjrQtQAkCV8n6hUJiFyg?expires=1779768000&signature=2153c4c29cf5f2fb1a33e9fac961be34d97798ab14efd2b86c1c3dec6a57d414&req=dSIhFsF9noFeUfMW1HO4zeEpHtusGwPgSvQGTmai1Fc7iT5yk6mekftxmIPY%0AI0ag%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260833018/e70fe8daf02ec23139b47dc7738b/AD_4nXf8Yv4PvbuTFCdu8WWoTEaugp8meIm6Frtwo6y7NcVpg5Se8haE_rFMCdFvGfPXhzL-M7e-wvCipgjlxmPDOQcnINdObM__5o5FtimKxFC49Ksa5mXBgkTjrQtQAkCV8n6hUJiFyg?expires=1779768000&signature=2153c4c29cf5f2fb1a33e9fac961be34d97798ab14efd2b86c1c3dec6a57d414&req=dSIhFsF9noFeUfMW1HO4zeEpHtusGwPgSvQGTmai1Fc7iT5yk6mekftxmIPY%0AI0ag%0A)
8. The integration process is complete. Oracle HCM will now display under **Connected** at the top of the Integrations page.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260828832/1c919e4b724cd28f168e7a00117c/AD_4nXfshrLBWJdcRAn4ho8tbMMa8zANpRV7q8sGj5tyBnJrPPGOP6VUyvYL6dE_THTX5jdPmOc_IAU2tul0DFSOGWdJS4T18FusL6Giv_ulCOam3A6V0HiVOTkrwGrffUyOzg2WU4Mx?expires=1779768000&signature=1a9a990921316db6ca1db4ef51f4433a0efde8cbd32f4f2cf5b461546e7ecbf4&req=dSIhFsF8lYlcW%2FMW1HO4zdM58b9os8jgNJgCl%2BQTLyKYi2alsejau8AHAlYy%0A61mLmB5o1rd%2B4a%2FJ9W8%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1260828832/1c919e4b724cd28f168e7a00117c/AD_4nXfshrLBWJdcRAn4ho8tbMMa8zANpRV7q8sGj5tyBnJrPPGOP6VUyvYL6dE_THTX5jdPmOc_IAU2tul0DFSOGWdJS4T18FusL6Giv_ulCOam3A6V0HiVOTkrwGrffUyOzg2WU4Mx?expires=1779768000&signature=1a9a990921316db6ca1db4ef51f4433a0efde8cbd32f4f2cf5b461546e7ecbf4&req=dSIhFsF8lYlcW%2FMW1HO4zdM58b9os8jgNJgCl%2BQTLyKYi2alsejau8AHAlYy%0A61mLmB5o1rd%2B4a%2FJ9W8%3D%0A)

---

Related Articles

[How to set up the JobAdder integration](https://docs.textus.com/en/articles/8590073-how-to-set-up-the-jobadder-integration)[How to set up the BlueSky integration](https://docs.textus.com/en/articles/8590087-how-to-set-up-the-bluesky-integration)[How to set up the JobDiva integration](https://docs.textus.com/en/articles/8594166-how-to-set-up-the-jobdiva-integration)[How to set up the LaborEdge integration](https://docs.textus.com/en/articles/8594292-how-to-set-up-the-laboredge-integration)[How to set up the Oracle Taleo integration](https://docs.textus.com/en/articles/10167203-how-to-set-up-the-oracle-taleo-integration)
