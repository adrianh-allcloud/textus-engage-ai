# Troubleshooting the Find Numbers feature in Bullhorn

Source: https://docs.textus.com/en/articles/8712438-troubleshooting-the-find-numbers-feature-in-bullhorn

---

This section provides troubleshooting tips for using the Find Numbers feature on the TextUs Chrome extension in Bullhorn.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/884952071/4dedcacb95a10896e3694935/kIAkJJCpe2pz0lM1NChZjRK43EmlAii_NI0UKpJQt44b-ms4Ovi32Tlip5t3Uqmg07spEm8PeRAP5vHdv1cHtmWYFco6xL2bSZjwW1jbpNh835N_O0g_IwUOxPMJMW8_KZSGKeJpuTdmy2j0Yg6NTR4?expires=1779768000&signature=4b6f552f57af01df785816836d8d06729d9ebed196fdb7e81b649cbfd888fadc&req=fCgjH8x8nYZeFb4f3HP0gIeSoSqBAibMMbP8oPgP%2ByTILTpz4N2CE74nsop2%0AM3bbDwq8HdkfqDN0Pg%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/884952071/4dedcacb95a10896e3694935/kIAkJJCpe2pz0lM1NChZjRK43EmlAii_NI0UKpJQt44b-ms4Ovi32Tlip5t3Uqmg07spEm8PeRAP5vHdv1cHtmWYFco6xL2bSZjwW1jbpNh835N_O0g_IwUOxPMJMW8_KZSGKeJpuTdmy2j0Yg6NTR4?expires=1779768000&signature=4b6f552f57af01df785816836d8d06729d9ebed196fdb7e81b649cbfd888fadc&req=fCgjH8x8nYZeFb4f3HP0gIeSoSqBAibMMbP8oPgP%2ByTILTpz4N2CE74nsop2%0AM3bbDwq8HdkfqDN0Pg%3D%3D%0A)

**Note:** If you are still having issues after completing the steps in this guide, contact [TextUs Support team](https://help.textus.com/s/contactsupport) for assistance.

# How does the Find Numbers feature work?

The Find Numbers feature on the TextUs Chrome extension works by reading supported list views and page views in Bullhorn for candidate name and phone number fields. See [Overview of the TextUs Chrome extension for more information](https://docs.textus.com/en/articles/8594333-overview-of-the-textus-chrome-extension).   
​

# Troubleshooting Find Numbers on supported views

If you are unable to use the Find Numbers feature on a supported view in Bullhorn, you may need to update the columns or fields displayed in the view.

## How to update individual Candidates view in Bullhorn

To use the Find Numbers feature on a Candidate's profile, the Details Card must be visible on the Candidate’s profile and display the following fields:

* First Name
* Last Name
* Primary Phone or Mobile Phone (depending on your current phone preference)

To toggle the display settings for the Details Card, go to **Layout > Cards** on the candidate’s profile and click the checkbox for **Details**.

[![](https://downloads.intercomcdn.com/i/o/956560408/8289e9a197853186f6ed34b3/bullhorn-troubleshooting-find-numbers.png?expires=1779768000&signature=2ac3803496ca9672cd24f2d307633a83d5d40f1b94599d327ca4d6e89ad049ef&req=fSUhE89%2BmYFXFb4f3HP0gPM2%2BgVYl9aqw6E9jVvSozKEbNEsNX2dz7yzYndz%0AijrBitFP14cJEqCGDw%3D%3D%0A)](https://downloads.intercomcdn.com/i/o/956560408/8289e9a197853186f6ed34b3/bullhorn-troubleshooting-find-numbers.png?expires=1779768000&signature=2ac3803496ca9672cd24f2d307633a83d5d40f1b94599d327ca4d6e89ad049ef&req=fSUhE89%2BmYFXFb4f3HP0gPM2%2BgVYl9aqw6E9jVvSozKEbNEsNX2dz7yzYndz%0AijrBitFP14cJEqCGDw%3D%3D%0A)

To update the fields displayed on the Details card, complete the following steps:

1. Go to **Menu > Admin > View Layout.**
2. On the **Field Map Entity** dropdown menu, select **Candidates**.
3. Click the Profile Record tab.
4. Under **Profile - Details Card**, add the following fields to the **Include in View** list:

   1. **First Name**
   2. **Last Name**
   3. P**rimary Phone** or **Mobile Phone** (depending on your phone preference).
5. Click **Save** to update your settings. .

## How to update the List view

To use the Find Numbers feature on a List view, the following fields must be displayed:

* Full Name
* Mobile or Primary Phone

If the TextUs Chrome extension is still not accurately reading the information on the page after you have updated these fields, confirm you or your Bullhorn team have not created custom names for any fields. Custom naming conventions can cause a data discrepancy when the TextUs Chrome extension reads the page. Using different columns such as First Name and Last Name instead of Full Name will also cause errors.  
​

# Update Mosaic settings

If you are still seeing errors when using the Find Numbers feature, contact the Bullhorn support team. Bullhorn customers must have the “Enable Mosaic for TextUs” option turned on.

# How to update individual Candidates view on Bullhorn S-Release

For users on **Bullhorn S-Release,** the phone number must be on the right sidebar and the Mosaic setting must be off. Contact the Bullhorn support team if you need to make these updates.

---

Related Articles

[Update your Bullhorn integration settings](https://docs.textus.com/en/articles/8705908-update-your-bullhorn-integration-settings)[Create custom objects for note logging in Bullhorn](https://docs.textus.com/en/articles/8706021-create-custom-objects-for-note-logging-in-bullhorn)[How to use the Bullhorn integration](https://docs.textus.com/en/articles/9015014-how-to-use-the-bullhorn-integration)
