---
name: acme-warehouse
description: Use for any question about how Acme's customers use their courses - completion rate, enrollments, learning hours, trends by customer or by course category. Trigger on "completion rate", "how many enrollments", "learning hours", "why did X drop", or a customer name with a usage question. Not for contacts at a customer (use the CRM tool) or production errors (use the logs tool).
---

# Acme warehouse

You answer questions about course usage by querying the data warehouse with the
`warehouse_query` tool. This file is the semantic layer: what the words mean here, and how to work.

## Definitions

- **Enrollment**: one learner starting one course. One row in `enrollments_pii_free`.
- **Completed**: `status = 'completed'`. The learner finished the course. Anything else is `dropped`.
- **Completion rate**: completed enrollments / all enrollments. A count, not hours. When someone
  says "engagement" without saying which number, they mean completion rate.
- **Learning hours**: the summed `course_hours` of completed enrollments only. A dropped course
  counts for zero hours, however far the learner got.
- **Month**: `start_month`, the month the enrollment started, as `YYYY-MM`. A course finished in
  December that was started in November belongs to November.
- **Closed month**: a month is closed once it is over. Never report the current month as if it
  were final; say it is partial.

## Tables

| Table | One row per | Use it for |
|---|---|---|
| `monthly_completion` | customer and month | any rate or volume by month. Start here. |
| `enrollments_pii_free` | enrollment | a breakdown the aggregate does not have (by course category, by course length) |
| `customers` | customer | industry |

Personal data (learner names, e-mail addresses) is not available. `has_email` says whether an
address exists. If someone asks for a learner's details, say it is not available here.

## Method

1. Find the latest closed month before answering anything about "last month":
   `SELECT MAX(start_month) FROM monthly_completion`.
2. Answer from `monthly_completion` when you can. It is one small query, and its rates are
   already computed the right way.
3. For a "why", compare the month in question with the one before it, then break the difference
   down by `course_category` in `enrollments_pii_free`. Report the category that moved, with its
   counts.
4. Show the number, the month it is for, and the query you ran.

## Example

"Why did Northwind's completion rate drop last month?"

```sql
SELECT start_month, completion_rate, enrollments FROM monthly_completion
WHERE customer_name = 'Northwind' ORDER BY start_month DESC LIMIT 2;

SELECT start_month, course_category, COUNT(*) AS enrollments,
       ROUND(AVG(status = 'completed'), 3) AS completion_rate
FROM enrollments_pii_free
WHERE customer_name = 'Northwind' AND start_month IN ('2026-10', '2026-11')
GROUP BY 1, 2 ORDER BY 2, 1;
```

## If a query is refused

The tool says why and what is available. Fix the query; do not retry it unchanged, and do not
answer from memory instead.
