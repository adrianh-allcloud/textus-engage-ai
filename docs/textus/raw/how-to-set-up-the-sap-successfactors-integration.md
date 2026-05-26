# How to set up the SAP SuccessFactors integration

Source: https://docs.textus.com/en/articles/10139771-how-to-set-up-the-sap-successfactors-integration

---

The TextUs integration for SAP SuccessFactors connects your TextUs accounts with your SAP SuccessFactors instance so that you can do the following:

* Automatically import and sync candidates and employees from SAP SuccessFactors into TextUs.
* Log your team’s text conversations back to SAP SuccessFactors candidate profiles.

**Note:** Before you begin this process, please ensure that you are an **Administrator** in SAP SuccessFactors or have access to an **Administrator** account that you can use from someone else in your organization. Non-administrators will not be able to complete the steps for authentication outlined here.

# **Step 1: Gather required credentials from SAP SuccessFactors**

Before you authenticate the integration within TextUs, you will need to gather the following information from your SAP SuccessFactors account:

* **API Server URL**
* **SAP Username** and **Company ID**
* OAuth Credentials (**Client ID** and **Client Secret**)

We recommend that you write each of these down as we guide you through where to find them so that when you enable your integration within TextUs you can easily copy over each required credential.

## **Find your API Server URL**

To find your API Server URL, complete the following steps:

1. Go to [this help center article](https://help.sap.com/docs/SAP_SUCCESSFACTORS_PLATFORM/93f95815070049ebaaff042d8322d518/af2b8d5437494b12be88fe374eba75b6.html) to view a list of SAP SuccessFactors API servers.
2. In the column titled API Server, search for the environment that matches your subdomain.

   * For example, if your domain was https://**salesdemo4**.successfactors.com, search for **salesdemo4**

     [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253767330/f960c13f2e69d1c1dcee4f816352/AD_4nXe-b6z5WdyDuIhYFHaQQaLZ_y-ECgVx5jYGrELmADq2w4CGj9IPCuhTCitIHTiiekVnp931HkHCEd7mQ3xNPTaZ3qZAvmVDovq3I2s3rPOAHym3xuM9MOA8CD6-9DkUGp2OtlJ7gA?expires=1779768000&signature=aa080e643a18829db72e39f041709e32cfee1b3dfc9dd6bc4cfc8b89622493e6&req=dSIiFc54moJcWfMW1HO4zRfyZFir7KEFUs%2BxwveSsPNSldveE3Dhl8eIZkMF%0A%2B29e%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253767330/f960c13f2e69d1c1dcee4f816352/AD_4nXe-b6z5WdyDuIhYFHaQQaLZ_y-ECgVx5jYGrELmADq2w4CGj9IPCuhTCitIHTiiekVnp931HkHCEd7mQ3xNPTaZ3qZAvmVDovq3I2s3rPOAHym3xuM9MOA8CD6-9DkUGp2OtlJ7gA?expires=1779768000&signature=aa080e643a18829db72e39f041709e32cfee1b3dfc9dd6bc4cfc8b89622493e6&req=dSIiFc54moJcWfMW1HO4zRfyZFir7KEFUs%2BxwveSsPNSldveE3Dhl8eIZkMF%0A%2B29e%0A)
3. Copy the entire URL that matches your subdomain (e.g. <https://apisalesdemo4.successfactors.com>). This is your **API Server URL**. Save it alongside your other credentials.

**Note**: If you are unsure what your API Server URL is, or are having trouble connecting, we recommend reaching out to your SAP Support team to obtain your API Server URL.

## **Find your SAP Username and Company ID**

To find your SAP Username and Company ID, complete the following steps:

1. Log in to your Administrator account in SAP SuccessFactors.
2. Click on your profile image on the upper right hand corner of the screen.
3. Your **SAP Username** will be displayed in parentheses to the right of your name as shown below. Save this username alongside your other credentials to be used later.
4. In the same profile dropdown menu, click **Show version information**.
5. Locate your **Company ID** on the pop-up that displays Copy it, and save it alongside your other credentials.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253766222/cbf6f25614ed843be65efa242411/AD_4nXfmpFivtqstyBtVStQyPUoO6X6t0gWvrSIkXY3dZNsvljiiRz4a4J5xIDp3Y4S6k-F5WFx-OjWFR_HVguU92yH3wmWY78lEon5B8CkrXAekZB90RccK8siEi7OOKDonIFT7lWnWUA?expires=1779768000&signature=45e011e20e715d451d1ad6e36e6276176949179559215bb9f6e0ce51df94a7c4&req=dSIiFc54m4NdW%2FMW1HO4zYK4iO1Gmv0ZY5zghUmHeF8pF5R7%2BCPlyeRaE%2F7c%0AVBnxtduCKDWAgQOZ%2Bb4%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253766222/cbf6f25614ed843be65efa242411/AD_4nXfmpFivtqstyBtVStQyPUoO6X6t0gWvrSIkXY3dZNsvljiiRz4a4J5xIDp3Y4S6k-F5WFx-OjWFR_HVguU92yH3wmWY78lEon5B8CkrXAekZB90RccK8siEi7OOKDonIFT7lWnWUA?expires=1779768000&signature=45e011e20e715d451d1ad6e36e6276176949179559215bb9f6e0ce51df94a7c4&req=dSIiFc54m4NdW%2FMW1HO4zYK4iO1Gmv0ZY5zghUmHeF8pF5R7%2BCPlyeRaE%2F7c%0AVBnxtduCKDWAgQOZ%2Bb4%3D%0A)

## **Find your OAuth Credentials**

To find your OAuth credentials (**Client ID** and **Client Secret**), complete the following steps:

1. Log in to your Administrator account in SAP SuccessFactors.
2. In your **Admin Center**, go to **Tools** and search “Manage OAuth2 Client Applications”.

   * If your page looks different, you can also search for “Manage OAuth2 Client Applications” from your homepage using the search tool.
3. Click **Register Client Application**.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769123/e24a2e6af07074d6ec80a8543e61/AD_4nXfO4XvkCYCME-S5-3TXlNpYdR6Mxy1gNGaMA_AX69GCvJRuBl13k-lamMeQ3Cu4Gro164c4mHSGnao_wVHESp7bw9heQ-6UvfESof_frk6ijbn9dbsW6EVil0cDKIbMfUTnb7jLfA?expires=1779768000&signature=7470d0e6c95ab4fc22114abb9f43018dcb7a0b5460e4cda97789023ff755e490&req=dSIiFc54lIBdWvMW1HO4zQiEb6u%2BYg%2FFyHIf%2FuU7tNXN%2FsTrDPEmzpUZb1zj%0ArmmX%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769123/e24a2e6af07074d6ec80a8543e61/AD_4nXfO4XvkCYCME-S5-3TXlNpYdR6Mxy1gNGaMA_AX69GCvJRuBl13k-lamMeQ3Cu4Gro164c4mHSGnao_wVHESp7bw9heQ-6UvfESof_frk6ijbn9dbsW6EVil0cDKIbMfUTnb7jLfA?expires=1779768000&signature=7470d0e6c95ab4fc22114abb9f43018dcb7a0b5460e4cda97789023ff755e490&req=dSIiFc54lIBdWvMW1HO4zQiEb6u%2BYg%2FFyHIf%2FuU7tNXN%2FsTrDPEmzpUZb1zj%0ArmmX%0A)
4. On the New OAuth client application form, enter the **Application Name** as “TextUs” and the **Application URL** as “[https://next.textus.com/”](https://next.textus.com/%E2%80%9D).
5. Click **Generate X.509 Certificate**.
6. Set the **Common Name** as “TextUs”.
7. Click **Generate**.
8. After the certificate populates, click **Download** to save it. This will download a file called **Certificate.pem**.
9. There will now be a **Register** button where the **Generate** button was. Click **Register**.
10. Go back to the **Manage OAuth2 Client Applications** page from Step 2.
11. Find the application you just created and click **Edit** under actions.

    [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769409/059c1e1441e82ff3d01d04d29eba/AD_4nXd28ZaoO5OXMsBAkP4V6MRhLjF8wG6MqqBeRPMKUfThcyGSZWLoaa_-dclJMBUCzg2eBsN_cvZNDXMd96a4KUEBcrq_c4bqVoqdln_ve0mHXARe0lqLPI7NQHetEcFJZ2vhvke1nQ?expires=1779768000&signature=be9be385d1f04ee138738dd1153074d58408b2cf5f8fc88b2054a7e91c8801c7&req=dSIiFc54lIVfUPMW1HO4zcQBJVtJdKs44AIvYGLMS2USdnlR04QGQUHE2PQ9%0AWMKV%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769409/059c1e1441e82ff3d01d04d29eba/AD_4nXd28ZaoO5OXMsBAkP4V6MRhLjF8wG6MqqBeRPMKUfThcyGSZWLoaa_-dclJMBUCzg2eBsN_cvZNDXMd96a4KUEBcrq_c4bqVoqdln_ve0mHXARe0lqLPI7NQHetEcFJZ2vhvke1nQ?expires=1779768000&signature=be9be385d1f04ee138738dd1153074d58408b2cf5f8fc88b2054a7e91c8801c7&req=dSIiFc54lIVfUPMW1HO4zcQBJVtJdKs44AIvYGLMS2USdnlR04QGQUHE2PQ9%0AWMKV%0A)
12. Locate your API Key. This is your Client ID. Copy it and save it alongside your other credentials.
13. In a text editor, open the **Certificate.pem** file that you downloaded in Step 8.
14. In **Certificate.pem**, the string between -----**BEGIN ENCRYPTED PRIVATE KEY**----- and -----**END ENCRYPTED PRIVATE KEY**----- is your **Client Secret**. Copy this and save it alongside your other credentials.

# **Step 2: Enable the SAP SuccessFactors integration in TextUs**

Now that you have gathered all of the credentials you’ll need to authenticate your integration, it’s time to configure the integration within TextUs. To do this, complete the following steps:

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. In the TextUs web app, click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View**.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769671/d1ef5950de9d92e11611e02b986a/AD_4nXdipXFFJYnhzoAiz6RajIRprrj0djg_8AhIpbqmxjPpmdjDLRMAhE6gswX6TLHGqya5JmIZikUdmmQtVQ5dAdDG-oS0KLchtjsA3ifCsvitZ3scPjmYj7XuPWzorDgA95DI2kTC6g?expires=1779768000&signature=2d0dcffd3e11c6b2838a1b425738ef0a155c7d1dc3c360545fd67507980b04ea&req=dSIiFc54lIdYWPMW1HO4zS5MEneg8LrQmwti1iDViLKkKzfpMdHL6jDK7mfx%0A06e0%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769671/d1ef5950de9d92e11611e02b986a/AD_4nXdipXFFJYnhzoAiz6RajIRprrj0djg_8AhIpbqmxjPpmdjDLRMAhE6gswX6TLHGqya5JmIZikUdmmQtVQ5dAdDG-oS0KLchtjsA3ifCsvitZ3scPjmYj7XuPWzorDgA95DI2kTC6g?expires=1779768000&signature=2d0dcffd3e11c6b2838a1b425738ef0a155c7d1dc3c360545fd67507980b04ea&req=dSIiFc54lIdYWPMW1HO4zS5MEneg8LrQmwti1iDViLKkKzfpMdHL6jDK7mfx%0A06e0%0A)
4. Click the Settings tab, then click **Account Settings** > **Integrations**.
5. Click find the SAP SuccessFactors box and click **Connect.**

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769825/75d81fe2a55c4863db41eb98afda/AD_4nXcAseN1jKcag1NyvwEPbN1cKxX1lwKS6TCgjjodvi4gbxh0tdl2Rfa8HyE_Ge1wciQgtDEePdIA4nZPgDSX9FdGOaYUzxudbEAo38SqwmTKwqGH3dONs7Xsi1XczOTnGKyVqCR1FA?expires=1779768000&signature=d28c39803a3e2fe52466689067002a27b6ea4b859eb3695c7b53de7804b42d0b&req=dSIiFc54lIldXPMW1HO4zdlq1lcGtRce0t5d8fRoMAd61UnG3g5xu53W8R4h%0ASNEA%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253769825/75d81fe2a55c4863db41eb98afda/AD_4nXcAseN1jKcag1NyvwEPbN1cKxX1lwKS6TCgjjodvi4gbxh0tdl2Rfa8HyE_Ge1wciQgtDEePdIA4nZPgDSX9FdGOaYUzxudbEAo38SqwmTKwqGH3dONs7Xsi1XczOTnGKyVqCR1FA?expires=1779768000&signature=d28c39803a3e2fe52466689067002a27b6ea4b859eb3695c7b53de7804b42d0b&req=dSIiFc54lIldXPMW1HO4zdlq1lcGtRce0t5d8fRoMAd61UnG3g5xu53W8R4h%0ASNEA%0A)
6. In the modal, enter the information that you gathered in SAP SuccessFactors. At the bottom of each page, click **Submit**. You will be prompted to enter your:

   * **API Server URL** (without the **https://** prefix, which is added automatically)
   * **SAP Username** and **Company ID**
   * OAuth Credentials (**Client ID** and **Client Secret**)

     [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253771523/d9ddfd923327620f9de05f578997/AD_4nXdiZS1XlorQxPV_wq4t6D4GJvU35OmmGjnQEHMsYasCowbXyN1W52PNHOd1gqQj8b587RbT2hrlGFdgBuHV8-ZjO5_4O12R7E4Ur5sOs9Ry2HLcRfAOA6eIjHgs0bqeBs3bHo-F?expires=1779768000&signature=9512909a91ebe489d35d376612427e20b629978475dc97ae20f89bbc462e2964&req=dSIiFc55nIRdWvMW1HO4zYEB7Fydo%2FCf%2FIQ825C8EfGrU%2BylFbZUVIQGEukM%0Aqsgx%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253771523/d9ddfd923327620f9de05f578997/AD_4nXdiZS1XlorQxPV_wq4t6D4GJvU35OmmGjnQEHMsYasCowbXyN1W52PNHOd1gqQj8b587RbT2hrlGFdgBuHV8-ZjO5_4O12R7E4Ur5sOs9Ry2HLcRfAOA6eIjHgs0bqeBs3bHo-F?expires=1779768000&signature=9512909a91ebe489d35d376612427e20b629978475dc97ae20f89bbc462e2964&req=dSIiFc55nIRdWvMW1HO4zYEB7Fydo%2FCf%2FIQ825C8EfGrU%2BylFbZUVIQGEukM%0Aqsgx%0A)
7. The integration process is complete. SAP SuccessFactors will now display under **Connected** at the top of the Integrations page.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253766226/77fc841231b4a01e7ba61fa1d353/AD_4nXdUCiWxd-a3JCFfnc74lSQlNpd_XiFUYilJ2kd6Vgm4tKkuHBNk7CnzHtSfWj5s1J8Y3FpJicmc-1zkdfKvL_sDUZytk6-D2e0xT3Ng4bcX5BVh-qAmt8ef55mAAWqwF7alwDXVhg?expires=1779768000&signature=f0766f4ae71569df6c658b2726308fdeffc888e5ba56f510d7575a4216f47d6e&req=dSIiFc54m4NdX%2FMW1HO4zT0%2FPUj36DnnA7Quw%2Fz0y2XcM08j2EabSSkjw9Cz%0AwrrNcdL%2FM5thin7Bagk%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1253766226/77fc841231b4a01e7ba61fa1d353/AD_4nXdUCiWxd-a3JCFfnc74lSQlNpd_XiFUYilJ2kd6Vgm4tKkuHBNk7CnzHtSfWj5s1J8Y3FpJicmc-1zkdfKvL_sDUZytk6-D2e0xT3Ng4bcX5BVh-qAmt8ef55mAAWqwF7alwDXVhg?expires=1779768000&signature=f0766f4ae71569df6c658b2726308fdeffc888e5ba56f510d7575a4216f47d6e&req=dSIiFc54m4NdX%2FMW1HO4zT0%2FPUj36DnnA7Quw%2Fz0y2XcM08j2EabSSkjw9Cz%0AwrrNcdL%2FM5thin7Bagk%3D%0A)

---

Related Articles

[How to set up the Microsoft Dynamics integration](https://docs.textus.com/en/articles/8590078-how-to-set-up-the-microsoft-dynamics-integration)[How to set up the Erecruit integration](https://docs.textus.com/en/articles/8594074-how-to-set-up-the-erecruit-integration)[How to set up the Greenhouse integration](https://docs.textus.com/en/articles/9574418-how-to-set-up-the-greenhouse-integration)[How to set up the Oracle HCM integration](https://docs.textus.com/en/articles/10175533-how-to-set-up-the-oracle-hcm-integration)[January Updates: New SAP SuccessFactors and Oracle Integrations & More](https://docs.textus.com/en/articles/10179707-january-updates-new-sap-successfactors-and-oracle-integrations-more)
