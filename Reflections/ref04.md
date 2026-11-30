## Reflection 4

## What was good?

I particularly enjoyed working with triggers because I could see how the database automatically responds to certain events without requiring me to perform every action manually.

It was interesting to see an alarm record created automatically when I inserted a vibration reading above the specified limit. I also liked testing the audit trigger because it allowed me to see how changes to existing readings could be recorded.

The practical access-control exercise was also useful. I created the machine_health view, tested a read-only connection and confirmed that a SELECT query worked while a DELETE operation was rejected.

## What was difficult?

One of my challenges was understanding the difference between the different types of triggers and when they should be used. At first, I needed to understand why an AFTER INSERT trigger was suitable for creating an alarm after a reading had been inserted.

I also found the access-control exercise challenging because the lecturer demonstrated the commands using chmod, while I was working on Windows. I had to use Windows file permissions through PowerShell to demonstrate the same general idea.

Another challenge was measuring the performance cost of triggers and understanding why adding automatic database actions can increase the time needed to insert records.

## Exploration and show stoppers

I explored the effect of triggers on database performance by comparing the time required to insert 10,000 readings with and without the alarm trigger.

In my test, inserting the records with the alarm trigger took 0.086328 seconds, while inserting them without the trigger took 0.048740 seconds. This showed me that triggers add some processing overhead because the database has to perform additional actions when the specified condition is met.

I also experimented with changing the alarm trigger from AFTER INSERT to BEFORE INSERT. I performed this experiment using a separate copy of the database so that my original database remained unchanged. The BEFORE INSERT trigger still created an alarm, and the reading was inserted successfully.

This experiment helped me understand why AFTER INSERT was the appropriate default for this task: the alarm is intended to be created as a response to a reading that has been inserted.

## Interaction with peers and instructors

The lecturer's instructions helped me understand the purpose of the integrity constraints, triggers and access-control exercises. I followed the provided tasks when creating the alarm and audit triggers, building the database view and testing read-only access.

I also learned the importance of keeping my original database safe when experimenting with changes. For the BEFORE INSERT experiment, I used a separate database copy rather than changing the original database.

Keeping screenshots of the trigger definitions, alarm results, audit records, permissions and benchmark results also helped me organise the evidence for my portfolio.

## How did you verify AI suggestions?

I used AI as a learning assistant to understand SQL triggers, database views, file permissions and trigger performance. I checked the suggested SQL statements against the lecturer's instructions and executed them in my SQLite database.

I did not rely only on the explanations. I checked whether the triggers were created, inspected the alarm and audit tables, and tested whether the read-only connection allowed SELECT operations while rejecting DELETE operations.

I also checked the actual benchmark results and tested the BEFORE INSERT trigger in a separate database copy. This helped me understand that AI suggestions should always be tested against the real database results and the lecturer's requirements.

## Help and extra work

During this module, I used additional explanations and practical examples to improve my understanding of database integrity, triggers, access control and performance. I also used PowerShell commands to manage the database file permissions because I was working on Windows rather than using the lecturer's Unix-style chmod commands.

I carried out an additional experiment by changing the alarm trigger to BEFORE INSERT and observing the result. I also measured the insertion time with and without the alarm trigger.

I still need more practice with database security and trigger design, but I feel more confident in understanding how databases can automatically protect data, record changes and control access. Module 4 showed me that database management involves more than storing and retrieving information; it also involves keeping data reliable, secure and consistent.