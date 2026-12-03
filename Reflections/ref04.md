## Reflection 4

## What was good?

I particularly enjoyed working with triggers because I could see how the database automatically responds to certain events without requiring me to perform every action manually.

It was interesting to see an alarm record created automatically when I inserted a vibration reading above the specified limit. I also liked testing the audit trigger because it allowed me to see how changes to existing readings could be recorded.

## What was difficult?

One of my challenges was understanding the difference between the different types of triggers and when they should be used. At first, I needed to understand why an AFTER INSERT trigger was suitable for creating an alarm after a reading had been inserted.

Another challenge was measuring the performance cost of triggers and understanding why adding automatic database actions can increase the time needed to insert records.

## Exploration and show stoppers

I explored the effect of triggers on database performance by comparing the time required to insert 10,000 readings with and without the alarm trigger.

In my test, inserting the records with the alarm trigger took 0.086328 seconds, while inserting them without the trigger took 0.048740 seconds. This showed me that triggers add some processing overhead because the database has to perform additional actions when the specified condition is met.

## Interaction with peers and instructors

The lecturer's instructions helped me understand the purpose of the integrity constraints, triggers and access-control exercises. I followed the provided tasks when creating the alarm and audit triggers, building the database view and testing read-only access.

I also learned the importance of keeping my original database safe when experimenting with changes. 

Keeping screenshots of the trigger definitions, alarm results, audit records, permissions and benchmark results also helped me organise the evidence for my portfolio.

## How did you verify AI suggestions?

I used AI as a learning assistant to understand SQL triggers, database views, file permissions and trigger performance. I checked the suggested SQL statements against the lecturer's instructions and executed them in my SQLite database.

I did not rely only on the explanations. I checked whether the triggers were created, inspected the alarm and audit tables, and tested whether the read-only connection allowed SELECT operations while rejecting DELETE operations.

I also checked the actual benchmark results and tested the BEFORE INSERT trigger in a separate database copy. This helped me understand that AI suggestions should always be tested against the real database results and the lecturer's requirements.

## Help and extra work

During this module, I used additional explanations and practical examples to improve my understanding of database integrity, triggers, access control and performance. I also used PowerShell commands to manage the database file permissions because I was working on Windows rather than using the lecturer's Unix-style chmod commands.

I still need more practice with database security and trigger design, but I feel more confident in understanding how databases can automatically protect data, record changes and control access. 