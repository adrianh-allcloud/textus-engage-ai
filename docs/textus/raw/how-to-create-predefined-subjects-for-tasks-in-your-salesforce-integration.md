# How to create predefined subjects for tasks in your Salesforce integration

Source: https://docs.textus.com/en/articles/8609460-how-to-create-predefined-subjects-for-tasks-in-your-salesforce-integration

---

The TextUs integration for Salesforce allows you to customize task objects to automatically add “Inbound Text” or “Outbound Text” to the subject line of each text message to help your users categorize and organize their logged text messages in Salesforce.

This guide provides you with instructions on how to create a record-triggered flow that stamps information on the subject line for every sent or received text message task in Salesforce. For more information on how record-triggered flows work, see the [Salesforce knowledge base](https://trailhead.salesforce.com/).

**Note**: Before you can build a record-triggered flow, you need to integrate TextUs and Salesforce and set up your API key. For more information, see [How to set up your Salesforce integration](https://docs.textus.com/en/articles/8594078-how-to-set-up-the-salesforce-integration).

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795204/97a86f0a3c591f420e2a565e/jOo_pmP-l95NOnuZjNWk-wm_2MEXHKX7S5S7xLZHtlkOxAEU8nrtq4_vgofkjTNagTsXOqLX8S3VfnqvmcB-myPu-uNrurU2CEQ7xTcZ-NKU-gorOvgoW8XIT7-aWHK5mxQ0eGa7RaCIphDPN9FrFkw?expires=1779768000&signature=b1df5f95dd99265c76f7a8eefc24952b3f7d4a44fe74e17c794bb7ce8c08d46d&req=fCgvEcB7n4FbFb4f3HP0gIB15f%2F46IjKuh5ismYIvTqyVB4sLbyd1g2x8srW%0AX%2FDZQNaq9UqbPj8FNg%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795204/97a86f0a3c591f420e2a565e/jOo_pmP-l95NOnuZjNWk-wm_2MEXHKX7S5S7xLZHtlkOxAEU8nrtq4_vgofkjTNagTsXOqLX8S3VfnqvmcB-myPu-uNrurU2CEQ7xTcZ-NKU-gorOvgoW8XIT7-aWHK5mxQ0eGa7RaCIphDPN9FrFkw?expires=1779768000&signature=b1df5f95dd99265c76f7a8eefc24952b3f7d4a44fe74e17c794bb7ce8c08d46d&req=fCgvEcB7n4FbFb4f3HP0gIB15f%2F46IjKuh5ismYIvTqyVB4sLbyd1g2x8srW%0AX%2FDZQNaq9UqbPj8FNg%3D%3D%0A)

# How it works

**Note**: Your Salesforce admin should complete the steps in this guide to ensure your integration has the correct account settings and permissions.

To create tasks with predefined subject values in your Salesforce integration, complete the following steps:

* [Step 1: Create a record-triggered flow](#h_446aaa019f)
* [Step 2: Configure the start trigger](#h_08dc02963d)
* [Step 3: Configure the Get Records element](#h_94d2231d50)
* [Step 4: Set the Decision element](#h_97fdab33a7)
* [Step 5: Edit the formula variables](#h_f608c5453d)
* [Step 6: Update the records](#h_606c2d7f9a)
* [Step 7: Connect and test the flow](#h_69d2253b82)
* [Step 8: Activate the flow](#h_5a988df60c)

## Step 1: Create a record-triggered flow

**Note**: The steps in this section use the **Free-Form** view on the **Flow Builder** page. You can switch between the Free-Form and Auto-Layout views by using the dropdown menu at the top of the **Flow Builder** page.

First, create your record-triggered flow by completing the following steps:

1. On the **Setup** page, enter **Flows** in the **Quick Find** search box, then select **Flows**.
2. Click **New Flow**.
3. Select **Record-Triggered Flow**, then click **Create**.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795209/b2be4240b03a48cb0cfe80a8/WjOipmJBOxjU0GuigDzne_K0fpNlYpPfnG01Uw1_sgvKJL2ZooaXI96zfsgmaDqpgly11lv5nmpzbxzGKeuJGh_Klc-_P1QEdwq4Urg8fTo_7QwpKLRMr53dUj9HpX-TjBQtGBb-LQivNpRTCy27lP4?expires=1779768000&signature=991beaeb8af17809072d103ce9f85b0d325c7c60b2180048c5d0248701310bf7&req=fCgvEcB7n4FWFb4f3HP0gLxQrQHBRur9TbePQE8er5C%2FNlBZQ1VfmQdvYSoI%0ANY0%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795209/b2be4240b03a48cb0cfe80a8/WjOipmJBOxjU0GuigDzne_K0fpNlYpPfnG01Uw1_sgvKJL2ZooaXI96zfsgmaDqpgly11lv5nmpzbxzGKeuJGh_Klc-_P1QEdwq4Urg8fTo_7QwpKLRMr53dUj9HpX-TjBQtGBb-LQivNpRTCy27lP4?expires=1779768000&signature=991beaeb8af17809072d103ce9f85b0d325c7c60b2180048c5d0248701310bf7&req=fCgvEcB7n4FWFb4f3HP0gLxQrQHBRur9TbePQE8er5C%2FNlBZQ1VfmQdvYSoI%0ANY0%3D%0A)

## Step 2: Configure the start trigger

Next, configure the trigger and set entry conditions on the **Configure** **Start** menu.

1. In the **Object** field, enter **Task**.
2. Under **Configure Trigger**, select **A record is created**.
3. Under **Condition Requirements**, select **All Conditions Are Met (AND).**
4. Define the first condition so that the flow is triggered for records that have the TextUs Message field *and* the field contains a value:

   * Field: **tubl\_Textus\_Message\_c**
   * Operator: **Is Null**
   * Value: **False**
5. In the **Optimize this Flow for** section, select **Fast Field Updates**.
6. Click **Done**.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795213/7881d0bffa1d2112e79cb1c2/dTigM1osQFa0Bz758IQaPfGy8dCPMMcNXVhGNPgv-YgPv4tQcVLxW_xvZhg-aPTKhWcmRUC3I6IwtS3YNa2xKkrZ5RR0UlAHewRWBzZSsFCiUJLct4AKhJDb9oOYVpjVGu27iKqblubKjlM4OraMkb8?expires=1779768000&signature=1b849797ad32a897f4b9c5c50699b8d1707a4c654ea09ed7bec652b50faeebe3&req=fCgvEcB7n4BcFb4f3HP0gGbhFS10czFSAnnoq%2B5NHAbLdGt%2FPQ6whTgCbFNI%0AnYA%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795213/7881d0bffa1d2112e79cb1c2/dTigM1osQFa0Bz758IQaPfGy8dCPMMcNXVhGNPgv-YgPv4tQcVLxW_xvZhg-aPTKhWcmRUC3I6IwtS3YNa2xKkrZ5RR0UlAHewRWBzZSsFCiUJLct4AKhJDb9oOYVpjVGu27iKqblubKjlM4OraMkb8?expires=1779768000&signature=1b849797ad32a897f4b9c5c50699b8d1707a4c654ea09ed7bec652b50faeebe3&req=fCgvEcB7n4BcFb4f3HP0gGbhFS10czFSAnnoq%2B5NHAbLdGt%2FPQ6whTgCbFNI%0AnYA%3D%0A)

## Step 3: Configure the Get Records element

Next you'll need to find Salesforce records that meet filter conditions, and store values from the records in variables.

1. In the Toolbox on the left sidebar, click the **Elements** tab, then drag the **Get Records** icon to your Flow Builder.

   [![](https://downloads.intercomcdn.com/i/o/1006364487/745da35404c46eb8d273bed1/image.png?expires=1779768000&signature=5155fc2e882d8ae2a075cc0b3b9e954a4b0ea54bb79cc02258bf2c83cee35670&req=dSAnEMp4mYVXXvMW1HO4zRHMI2xRh1tJa0Wrki8JpehKBNGSqqVUlFTN8wtR%0Aaz5X%0A)](https://downloads.intercomcdn.com/i/o/1006364487/745da35404c46eb8d273bed1/image.png?expires=1779768000&signature=5155fc2e882d8ae2a075cc0b3b9e954a4b0ea54bb79cc02258bf2c83cee35670&req=dSAnEMp4mYVXXvMW1HO4zRHMI2xRh1tJa0Wrki8JpehKBNGSqqVUlFTN8wtR%0Aaz5X%0A)

   1. You'll need to find and store the records for the **Custom** setting that contains the Text Task Subject configuration for TextUs Client Application. In the **TextUs Custom Settings**, you have the ability to customize the value listed. The default is set to "Text".

   [![](https://downloads.intercomcdn.com/i/o/1006367057/9f305a1a9fe99771cce7abda/image.png?expires=1779768000&signature=adf0622e628846c6b5cddc67291d1106f53a90d379ab6705e334ecacfa5215fc&req=dSAnEMp4moFaXvMW1HO4zWZxWD3CyNrspYja7ssHZNdGF7vU60hBHtSKC05%2B%0A8li3%0A)](https://downloads.intercomcdn.com/i/o/1006367057/9f305a1a9fe99771cce7abda/image.png?expires=1779768000&signature=adf0622e628846c6b5cddc67291d1106f53a90d379ab6705e334ecacfa5215fc&req=dSAnEMp4moFaXvMW1HO4zWZxWD3CyNrspYja7ssHZNdGF7vU60hBHtSKC05%2B%0A8li3%0A)
2. On the **New Get Records** view, enter the following information:

   1. Label: **Get Custom Settings**
   2. Object: **TextUs Settings**
   3. Under **Filter TextUs Settings Records**:

      1. Set the **Field** value to **tubl\_TaskSubject\_c**
      2. Set the **Operator** to **Is Null**
      3. Set the **Value** to **FALSE**
   4. Click **Done**.

   [![](https://downloads.intercomcdn.com/i/o/1006380085/66b90ab4d9a08123a3525c9c/image.png?expires=1779768000&signature=1743abf7d487fa57b69cbfa5eff24f9593c77120fda7a2c7902833145ff4152f&req=dSAnEMp2nYFXXPMW1HO4zT%2BYNHK9JUcg6gNUpQSh4qeW9wOCMiZltm8vR5pp%0AzvT0%0A)](https://downloads.intercomcdn.com/i/o/1006380085/66b90ab4d9a08123a3525c9c/image.png?expires=1779768000&signature=1743abf7d487fa57b69cbfa5eff24f9593c77120fda7a2c7902833145ff4152f&req=dSAnEMp2nYFXXPMW1HO4zT%2BYNHK9JUcg6gNUpQSh4qeW9wOCMiZltm8vR5pp%0AzvT0%0A)
3. On the **Flow Builder** page, connect the **Start** element to the **Get records** icon.

## Step 4: Set the Decision element

Now that you have created your flow, use the steps below to set the Decision element and connect it to the start trigger.

1. On the **Toolbox** left sidebar, click the **Elements** tab, then drag and drop the **Decision** icon to your Flow Builder.
2. On the **New Decision** view, enter the following information:

   * Label**: Check Subject Settings**
   * API Name: This field auto-populates with the API name.
   * Description: Enter an optional description.
3. Under **Outcome Details**, enter the following information:

   * Label: **Subject Match**
   * API Name: This field auto-populates with the API name.
   * Condition Requirements to Execute Outcome: Select **All Conditions Are Met (AND)**
   * Resource: **Record.Subject**
   * Operator: **Equals**
   * Value: **Get\_Custom\_Settings.tubl\_\_TaskSubject\_\_c**
4. On the **Default Outcome** tab, use the default settings. If the default outcome occurs, the flow will be complete and will not perform any other action.
5. Click **Done** to update your settings.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795223/38643d26e72a2e622599b644/mLoxQepRU58DlUU9QdNBBtgVQNxxSFHO-p7T8UW52ieJO_ieDQl1wu-lwy7lPiNn37ijN6vp94OFV9cM--3lbwguufNdxqqnkdFTPw6i56NmMyKziitnQCNS-rvfBuZ60vYaJjfvT_7-Zr5-cVVi-3s?expires=1779768000&signature=5ceab5beaf93d084108271650fe970dd64deb155bdf6bae2724a7a19aa6a0627&req=fCgvEcB7n4NcFb4f3HP0gNmGJUy7hdMBhPSxdcMuU8XSDJJhA5soVGgT0gYs%0Avc8%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795223/38643d26e72a2e622599b644/mLoxQepRU58DlUU9QdNBBtgVQNxxSFHO-p7T8UW52ieJO_ieDQl1wu-lwy7lPiNn37ijN6vp94OFV9cM--3lbwguufNdxqqnkdFTPw6i56NmMyKziitnQCNS-rvfBuZ60vYaJjfvT_7-Zr5-cVVi-3s?expires=1779768000&signature=5ceab5beaf93d084108271650fe970dd64deb155bdf6bae2724a7a19aa6a0627&req=fCgvEcB7n4NcFb4f3HP0gNmGJUy7hdMBhPSxdcMuU8XSDJJhA5soVGgT0gYs%0Avc8%3D%0A)

## Step 4: Edit the formula variables

Before your integration can modify the subject line of a task, it needs to determine if the text is inbound or outbound using the following formula variable settings:

1. On the left-hand side under the toolbox, go to the **Manager** tab and click **New Resource**.
2. Update the information on the **New Resource** view:

   * Resource Type: **Formula**
   * API name: **Subject\_Auto**
   * Data Type: **Text**
3. Click **Done**.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795235/e5b383d42470283649535ac0/WyQSlUaGe4yUg4Gwr_Slzr7EkkaT-rzstmiBNl1SyHVJJ5dFINk3qSpSsMsIRmBEsoHwTjQl48aGSJnJMPA-16yWPxA1tGRUmfBndq9bzuFletVAwTsx4y3ToXZ7-nPGkokWWuDrGjVH-VhhoEFo7bE?expires=1779768000&signature=b3af8bc7b405e567ea4f48edab4b76c79a20160d7487536fce4fb1df61a187df&req=fCgvEcB7n4JaFb4f3HP0gO8gATjCsW95VX16BLBtUPOU1%2BpUgDspb5W11dLr%0Ab0U%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795235/e5b383d42470283649535ac0/WyQSlUaGe4yUg4Gwr_Slzr7EkkaT-rzstmiBNl1SyHVJJ5dFINk3qSpSsMsIRmBEsoHwTjQl48aGSJnJMPA-16yWPxA1tGRUmfBndq9bzuFletVAwTsx4y3ToXZ7-nPGkokWWuDrGjVH-VhhoEFo7bE?expires=1779768000&signature=b3af8bc7b405e567ea4f48edab4b76c79a20160d7487536fce4fb1df61a187df&req=fCgvEcB7n4JaFb4f3HP0gO8gATjCsW95VX16BLBtUPOU1%2BpUgDspb5W11dLr%0Ab0U%3D%0A)

## Step 5: Update the records

1. On the **Toolbox** left sidebar, click the **Elements** tab, then drag and drop the **Update Records** icon to your Flow Builder.
2. Update the information on the **New Update Records** view:

   * Label: **Update Subject Line**
   * API Name: **Update\_Subject\_Line**
   * Description: Enter an optional description.
3. Under **How to Find Records to Update and Set Their Values**, select **Use the task record that triggered the flow**.
4. On the **Condition Requirements to Update Record** dropdown menu, select **None- Always Update Record**.
5. Update the information under Set Field Values for the Task Record:

   * Field: **Subject**
   * Value: **Subject\_Auto**
6. Click **Done**.

   [![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795244/cd576001ce4687d00d7eee34/q0ulznxOPb1IMmOIj9KKHDIW1MbGzNGqs0pKIuCt26cnPdYTWndPyj-vFoMmbvph7xJdUS4BtlTKutjMkujdXausr_jGVjfMqFn6LLlavfGgI-zXEBFG6pFhWxLKACK_h5xk6X7VBKkqE-2YZvxIfkY?expires=1779768000&signature=7132fea624632f92bd3da9048e3dffa30d8e19fd4493e9c99a5510efa608cfda&req=fCgvEcB7n4VbFb4f3HP0gA4g5gboJLLP4Z%2BPFvG%2BUSOvbbQ5WmsnKVQcQpz1%0A73E%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795244/cd576001ce4687d00d7eee34/q0ulznxOPb1IMmOIj9KKHDIW1MbGzNGqs0pKIuCt26cnPdYTWndPyj-vFoMmbvph7xJdUS4BtlTKutjMkujdXausr_jGVjfMqFn6LLlavfGgI-zXEBFG6pFhWxLKACK_h5xk6X7VBKkqE-2YZvxIfkY?expires=1779768000&signature=7132fea624632f92bd3da9048e3dffa30d8e19fd4493e9c99a5510efa608cfda&req=fCgvEcB7n4VbFb4f3HP0gA4g5gboJLLP4Z%2BPFvG%2BUSOvbbQ5WmsnKVQcQpz1%0A73E%3D%0A)

## Step 6: Connect and test the flow

On the **Flow Builder** page, click the circle at the bottom of the **Decision** icon and drag the gray line to connect it to the **Update Record** icon, select the outcome as **Subject Match**, then click **Done**. When you are finished, click the **Save** button to update your flow.

After you finish creating your record-triggered flow, it’s best practice to debug the flow immediately by clicking the **Debug** button at the top of the **Flow Build** page. Testing your flow before activating it lets you try different scenarios without impacting your data.

[![](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795268/acf8f1e1b2267ffaa70daf32/UdRj0uXxTwe-0pVDaU1mqFUq-nA0W3-A-zAyqUD_sh6hDDfMnvYR_UR65g5rDNMKdwLuP8DA7-iURBgjb35Re2he3SOccbn9Il4KpKcUTTqUKmCVwWZMBZDpwDuOad7mY_DIOcICXo30Y7pkk5p-QY0?expires=1779768000&signature=87f4c11b72f2e00425db2751bbd316c8b1d8e64922ffeb98f8e7b4b25dbed221&req=fCgvEcB7n4dXFb4f3HP0gExphSJ2ncACb%2FvPqxJSpSd3UEEWEz%2B8YuY8ydwy%0Ayj1a6Zyt8fgTOPLkfg%3D%3D%0A)](https://textus-31bf3455b889.intercom-attachments-7.com/i/o/888795268/acf8f1e1b2267ffaa70daf32/UdRj0uXxTwe-0pVDaU1mqFUq-nA0W3-A-zAyqUD_sh6hDDfMnvYR_UR65g5rDNMKdwLuP8DA7-iURBgjb35Re2he3SOccbn9Il4KpKcUTTqUKmCVwWZMBZDpwDuOad7mY_DIOcICXo30Y7pkk5p-QY0?expires=1779768000&signature=87f4c11b72f2e00425db2751bbd316c8b1d8e64922ffeb98f8e7b4b25dbed221&req=fCgvEcB7n4dXFb4f3HP0gExphSJ2ncACb%2FvPqxJSpSd3UEEWEz%2B8YuY8ydwy%0Ayj1a6Zyt8fgTOPLkfg%3D%3D%0A)

## Step 7: Activate the flow

When you’ve finished testing your flow and you are ready to make your record-triggered flow live, click the **Activate** button.

All logged text messages should now be stamped as inbound or outbound once the task is created. Any previous records will need to be manually modified if desired.

---

Related Articles

[How to set up the Salesforce integration](https://docs.textus.com/en/articles/8594078-how-to-set-up-the-salesforce-integration)[Add automated text messages to your Salesforce flows](https://docs.textus.com/en/articles/8594090-add-automated-text-messages-to-your-salesforce-flows)[How to use custom metadata included in your Salesforce integration](https://docs.textus.com/en/articles/8594131-how-to-use-custom-metadata-included-in-your-salesforce-integration)[How to add the TextUs embedded window in Salesforce](https://docs.textus.com/en/articles/11511091-how-to-add-the-textus-embedded-window-in-salesforce)[June Updates: Salesforce Integration Version 4.0](https://docs.textus.com/en/articles/11517991-june-updates-salesforce-integration-version-4-0)
