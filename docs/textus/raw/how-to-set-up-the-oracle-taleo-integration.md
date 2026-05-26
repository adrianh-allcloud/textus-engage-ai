# How to set up the Oracle Taleo integration

Source: https://docs.textus.com/en/articles/10167203-how-to-set-up-the-oracle-taleo-integration

---

The TextUs integration for Oracle Taleo connects your TextUs accounts with your Oracle Taleo instance so that you can do the following:

* Automatically import candidates and sync candidate details from Oracle Taleo into TextUs.
* Send and receive text messages with candidates in Oracle Taleo.

# Step 1: Set up Taleo Web Service Framework

Before you begin your integration setup within TextUs, you will need to ensure that your Taleo instance is properly configured and ready to connect. This is required in order to activate your integration.

## Enable the Web Service Framework

In order to set up your integration, you must have Web Service permissions enabled for your Taleo instance. These are necessary in order for access to the Taleo API, which the integration will need in order to function correctly. By default, the Web Service framework is disabled. If you do not have Web Service permissions enabled, you will need to contact your Taleo customer representative to purchase and activate them for your account.

## Obtain the Web Services WSDL files

To activate your integration, you will also need the Web Service Description Language (WSDL) files corresponding to the Web Services framework on your account. If you have access to the WSDL download page within Taleo, you can generate your WSDL files yourself. Otherwise, you will need to request them from your Taleo customer representative.

# Step 2: Set up your integration system user

Next, you will create a new user account within your Oracle Taleo instance and grant that user all permissions required by the integration. You should save the new **User ID** and **Password** for this account, as you will need it later when authenticating your integration within TextUs.

To create and configure this new user account, complete the following steps:

1. Create a new Taleo User Account activated with Web Service permissions.
2. Navigate to **Configuration > [SmartOrg] Administration > [Users] User Accounts**.
3. Define your **User Type** as **Recruiting**.
4. Define your **User Group** as **Recruiting Center**.
5. Define your **Coverage Area** as **Requisitions and Search**.
6. Configure account access to endpoint fields. The following access permissions are required for the integration:

|  |  |
| --- | --- |
| **Taleo Export Request** | **Field Path** |
| Offer (projectedClass: Offer) | Application,Number  AcceptedDate  RefusedDate  ExtendDate  ActualStartDate  Status,Number  Status,Description  UserAfterApprovalSuccess,UserNo |
| Job Interview Stage (projectedClass: ApplicationState) | Number  Description |
| Attachments (projectedClass: Candidate) | Number  AttachedFiles,Number  AttachedFiles,FileName  AttachedFiles,AttachmentType,Code  AttachedFiles,FileContent |
| Requisition (projectedClass: Requisition) | Number  ContestNumber  JobInformation,Title  JobInformation,CreationDate  JobInformation,LastModifiedDate  JobInformation,DescriptionExternalHTML  JobInformation,PrimaryLocation,Number  JobInformation,OtherLocations,Location,Number  State,Number  State,Description  Requision,Department,Number  Requisition,HiringManager |
| Office (projectedClass: WorkLocation) |  |
| Candidate (projectedClass: Candidate) | Candidate,FirstName  Candidate,LastName  Candidate,CreationDate  Candidate,LastModifiedDate  Candidate,InclusiveLastModifiedDate  Candidate,Anonymous  Candidate,NotifyByEmail  Candidate,City  Candidate,HomePhone  Candidate,MobilePhone  Candidate,WorkPhone  Candidate,Number  Candidate,ReferralType  Candidate,CandidateReferrer,Number  Candidate,EmailAddress  Candidate,WebSite  Candidate,Applications,Number  Candidate,Applications,Requisition,ContestNumber  Candidate,Applications,Requisition,Number  Candidate,Applications,ReferralType  Candidate,Applications,ApplicationState,Description  Candidate,Applications,DisqualifierResultDate  Candidate,Applications,LetterSendRegretLetter  Candidate,Applications,DisqualifierResult,Number  Candidate,Applications,DisqualifierResult,Description |
| Sources (projectedClass: RecruitmentSource) | Description  LastModifiedDate |
| User (projectedClass: User) | User,UserNo  User,FirstName  User,LastName  User,CorporateEmail  User,PersonalEmail  User,CorrespondenceEmail  User,UserAccount,AccountCreationDate |

# Step 3: Enable the Oracle Taleo integration in TextUs

Now that you have created a new user within Oracle Taleo with all the required permissions, it’s time to configure the integration within TextUs. To do this, complete the following steps:

1. Log in to [next.textus.com](https://next.textus.com/) with your org admin user account.
2. In the TextUs web app, click on your user icon and go to **Accounts**.
3. On the **Accounts** page, find your org account at the top of the account hierarchy and click **View**.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259712870/a9bbc251748fef18c34a5845186d/AD_4nXftrEVgIDOkwvsVFPTnPXnrVAtIs6k6OTGOmnyxxZhDkeAQH5CUSmUFwEp7CyKU8HQx3XrzEsAQZrHYpj5JnUFEw-2_9mR8PK_yftBnR78yzdgMab0LBDoXIF4-2mT9WEOwXsGbKg?expires=1779768000&signature=810d152003e4e0bb08969a921decb3d9270bb596df83033cd8f758582bae7542&req=dSIiH85%2Fn4lYWfMW1HO4zS9KhGVho6eKyWuaFpdW6OvFjazL14r6TESQiOnj%0AGruf%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259712870/a9bbc251748fef18c34a5845186d/AD_4nXftrEVgIDOkwvsVFPTnPXnrVAtIs6k6OTGOmnyxxZhDkeAQH5CUSmUFwEp7CyKU8HQx3XrzEsAQZrHYpj5JnUFEw-2_9mR8PK_yftBnR78yzdgMab0LBDoXIF4-2mT9WEOwXsGbKg?expires=1779768000&signature=810d152003e4e0bb08969a921decb3d9270bb596df83033cd8f758582bae7542&req=dSIiH85%2Fn4lYWfMW1HO4zS9KhGVho6eKyWuaFpdW6OvFjazL14r6TESQiOnj%0AGruf%0A)
4. Click the Settings tab, then click **Account Settings** > **Integrations**.
5. Click find the Oracle Taleo box and click **Connect**.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259713087/5a6d7707ade6ce6594b9c7fc970b/AD_4nXfftp39jg_b2D3h9vzrfvgFGPOK6LVxD1ET7Y7UQ8691lNuDB2rpwIX7ZgaHpJ1cR9_adjmLpBrype2ckWZtHh7is7uBAutdhNJiqyE64D9JtU1ul389UxzgiyrO1mdmUUf9H2ziQ?expires=1779768000&signature=24fffec2e25003ed39d934c361f69667137c86be0bdafa87c486a053de6bf40c&req=dSIiH85%2FnoFXXvMW1HO4zWHhYKjDPmuvXcI30RdK09VHhg3efKTxJS8F1%2BH9%0AmE6k%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259713087/5a6d7707ade6ce6594b9c7fc970b/AD_4nXfftp39jg_b2D3h9vzrfvgFGPOK6LVxD1ET7Y7UQ8691lNuDB2rpwIX7ZgaHpJ1cR9_adjmLpBrype2ckWZtHh7is7uBAutdhNJiqyE64D9JtU1ul389UxzgiyrO1mdmUUf9H2ziQ?expires=1779768000&signature=24fffec2e25003ed39d934c361f69667137c86be0bdafa87c486a053de6bf40c&req=dSIiH85%2FnoFXXvMW1HO4zWHhYKjDPmuvXcI30RdK09VHhg3efKTxJS8F1%2BH9%0AmE6k%0A)
6. In the modal, you will be prompted to enter your **Taleo Server URL**. Follow the instructions provided within the modal to obtain this, either by finding your welcome email or requesting a new welcome email.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259713391/9c33043d32360faacb0869db9b35/AD_4nXeSjImkjffOFa-0i4Ii_7PvGSiFrt4P4YQFSvvWs8o0Hn-T_VOpqGZsETWVl3GrKoOyl48TFTmiG-O4z68oZ-bx7GaQDvW5xRdEbHrEeG8lIgFlcFZCGM6GTUlmbtfIwwfQXvHLyQ?expires=1779768000&signature=d9813999e6da50761e2cff901d7c021c6d319f54078be08f1ee5ea13b77bed94&req=dSIiH85%2FnoJWWPMW1HO4zb5Wk1QSsLuiru9cDm4OL7phaJLlNi9Cze9Q%2FBWD%0A222V%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259713391/9c33043d32360faacb0869db9b35/AD_4nXeSjImkjffOFa-0i4Ii_7PvGSiFrt4P4YQFSvvWs8o0Hn-T_VOpqGZsETWVl3GrKoOyl48TFTmiG-O4z68oZ-bx7GaQDvW5xRdEbHrEeG8lIgFlcFZCGM6GTUlmbtfIwwfQXvHLyQ?expires=1779768000&signature=d9813999e6da50761e2cff901d7c021c6d319f54078be08f1ee5ea13b77bed94&req=dSIiH85%2FnoJWWPMW1HO4zb5Wk1QSsLuiru9cDm4OL7phaJLlNi9Cze9Q%2FBWD%0A222V%0A)
7. You will then be asked for your Oracle Taleo credentials. Enter the **User ID** and **Password** for the user account you just created based on the directions earlier in this article.

   [![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259713518/11628e2f0a4624f563eda5db2c69/AD_4nXcImZPy3QijxACMkwqEDf1R_q6w3AcLGNg4_6nvUtzjw3uzujBpVeVqtLY0V9GX5htcjRnJAxlyhSjYLnxsv6j5jQ2or-7CKLE1AgiGvnKbhvc6b-wCyrxhkeg2EWTf8zuyngry?expires=1779768000&signature=defabd41771750aebe24b2fd223ad5fb1fa50c7a9f963f63b18d71961c3d2d2c&req=dSIiH85%2FnoReUfMW1HO4zZzuyxd0QvVESKFaAQCxbhSealNd%2FkVladggH1Mw%0Agqkk%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259713518/11628e2f0a4624f563eda5db2c69/AD_4nXcImZPy3QijxACMkwqEDf1R_q6w3AcLGNg4_6nvUtzjw3uzujBpVeVqtLY0V9GX5htcjRnJAxlyhSjYLnxsv6j5jQ2or-7CKLE1AgiGvnKbhvc6b-wCyrxhkeg2EWTf8zuyngry?expires=1779768000&signature=defabd41771750aebe24b2fd223ad5fb1fa50c7a9f963f63b18d71961c3d2d2c&req=dSIiH85%2FnoReUfMW1HO4zZzuyxd0QvVESKFaAQCxbhSealNd%2FkVladggH1Mw%0Agqkk%0A)
8. The integration process is complete. Oracle Taleo will now display under **Connected** at the top of the Integrations page.

[![](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259708084/f7515074379b71d2c94e3cf1ba9c/AD_4nXeweHqUwW_hTd3hSEbN8MbgZjqTGZ3amNTNJ9sEnHThb9PF3utK1ZLcbRtpEicCnfxNE-_82I20Ff27y_SzZzy-AoiC75hyaBh6Vb73OIjB7s1UHDSOKoHi_Pyt7LJcM1oHEy4gTQ?expires=1779768000&signature=8f284cf1d6acbf2afbb4b6a64795ce32bc190ec1b5e8843c58979c950edb2b60&req=dSIiH85%2BlYFXXfMW1HO4zUXkOtEMOcfyPaDAot6bp5v6XBxevMX2oWF2NxKx%0AWbMfEvxGCK5%2BwmcdwhM%3D%0A)](https://downloads.intercomcdn.com/i/o/s4t3cb9z/1259708084/f7515074379b71d2c94e3cf1ba9c/AD_4nXeweHqUwW_hTd3hSEbN8MbgZjqTGZ3amNTNJ9sEnHThb9PF3utK1ZLcbRtpEicCnfxNE-_82I20Ff27y_SzZzy-AoiC75hyaBh6Vb73OIjB7s1UHDSOKoHi_Pyt7LJcM1oHEy4gTQ?expires=1779768000&signature=8f284cf1d6acbf2afbb4b6a64795ce32bc190ec1b5e8843c58979c950edb2b60&req=dSIiH85%2BlYFXXfMW1HO4zUXkOtEMOcfyPaDAot6bp5v6XBxevMX2oWF2NxKx%0AWbMfEvxGCK5%2BwmcdwhM%3D%0A)

---

Related Articles

[How to set up the JobAdder integration](https://docs.textus.com/en/articles/8590073-how-to-set-up-the-jobadder-integration)[How to set up the JobDiva integration](https://docs.textus.com/en/articles/8594166-how-to-set-up-the-jobdiva-integration)[How to set up the LaborEdge integration](https://docs.textus.com/en/articles/8594292-how-to-set-up-the-laboredge-integration)[How to set up the Oracle HCM integration](https://docs.textus.com/en/articles/10175533-how-to-set-up-the-oracle-hcm-integration)[January Updates: New SAP SuccessFactors and Oracle Integrations & More](https://docs.textus.com/en/articles/10179707-january-updates-new-sap-successfactors-and-oracle-integrations-more)
