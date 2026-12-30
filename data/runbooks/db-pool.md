# Database connection pool exhausted
Symptoms: errors acquiring a DB connection, timeout, pool exhausted, high error rate.
Action: restart the affected service to release leaked connections. Then raise a ticket to find the leak.
