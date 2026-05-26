# Additional phone field mapping for Bullhorn message logging

Source: https://docs.textus.com/en/articles/8840254-additional-phone-field-mapping-for-bullhorn-message-logging

---

[![Bullhorn_PhoneFields.png](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/937559718/051fab202e390baad0fd2a58/rtaImage?expires=1779768000&signature=854dd621993d7ab18b1a224c1b0edc5f3d40b3aac4885077572264b0abdd529c&req=fSMgE8x3moBXFb4f3HP0gEBdshHjJt9UoWCp%2FzQr7i%2BLa9yc8Vf7pbUNXzXg%0A0FFeyjA7PnI1TNsxzA%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/937559718/051fab202e390baad0fd2a58/rtaImage?expires=1779768000&signature=854dd621993d7ab18b1a224c1b0edc5f3d40b3aac4885077572264b0abdd529c&req=fSMgE8x3moBXFb4f3HP0gEBdshHjJt9UoWCp%2FzQr7i%2BLa9yc8Vf7pbUNXzXg%0A0FFeyjA7PnI1TNsxzA%3D%3D%0A)

Previously for the Bullhorn integration, text conversations were logged to Contact, Candidate, and Lead records as “notes” based on phone number matches across five standard Bullhorn phone fields. Since Bullhorn admins can update their Bullhorn phone field mappings to store additional numbers for third parties such as emergency contacts or references, this sometimes resulted in messages being logged inaccurately.

Now, org admins have more control over which phone fields their Bullhorn integration uses to determine which records to log notes to. By default, messages are now only logged based on the Phone and Mobile number fields in the Bullhorn ATS. However, org admins can configure their Bullhorn integration to log notes based on three additional phone field mappings: Phone 2, Phone 3, and Work Phone. This will allow organizations to customize and improve the accuracy of the message logging in their Bullhorn ATS depending on how they store phone numbers within Bullhorn records.

For more information on how to configure, see [Update your Bullhorn integration settings](https://docs.textus.com/en/articles/8705908-update-your-bullhorn-integration-settings#h_6a615e2ec6).

---

Related Articles

[Update your Bullhorn integration settings](https://docs.textus.com/en/articles/8705908-update-your-bullhorn-integration-settings)[Create custom objects for note logging in Bullhorn](https://docs.textus.com/en/articles/8706021-create-custom-objects-for-note-logging-in-bullhorn)[How to use the Bullhorn integration](https://docs.textus.com/en/articles/9015014-how-to-use-the-bullhorn-integration)
