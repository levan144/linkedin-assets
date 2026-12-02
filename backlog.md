# Backlog — unused / displaced posts

For the Sunday planning task: posts here were written and reviewed but not published. Reuse them in a future week (re-check facts and dates first), then delete the entry from this file once scheduled.

## Displaced 2026-12-02 — originally Saturday 2026-12-05 12:30 (week 2026-11-30)
Replaced by a mid-week news post (WP Rocket CVE-2026-125812). Image already in repo: `2026-11-30/6-sat-firstorcreate-unique.png` (raw URL at commit f8d78f410a630a311c943c0179b5bf4a94e6fa94). Alt text: "Code card: Order::firstOrCreate(['payment_id' => $id]) with a webhook delivered twice. No unique index gives 2 orders and 2 emails; a unique index gives 1 order. Fix: $table->unique('payment_id') in the migration and send the email only if $order->wasRecentlyCreated."

```
firstOrCreate() is only race-safe with a unique index.

A payment webhook arrives twice, milliseconds apart:

Order::firstOrCreate(['payment_id' => $id], [...]);

Both requests SELECT. Both find nothing. Both go to insert.

In Laravel 13, that second step is createOrFirst(): it tries the INSERT and, if the database throws a unique constraint violation, fetches the existing row instead.

So:
- with a unique index on payment_id: one order, the second request gets the existing row
- without one: nothing throws. Two orders, two confirmation emails.

updateOrCreate() goes through the same path.

The fix lives in the migration:
$table->unique('payment_id');

Clean up existing duplicates first, or the migration fails.

And send the email only if $order->wasRecentlyCreated. Otherwise the retry sends it again.

My rule: if a column must be unique, the database enforces it. Checks in code still race.

Where else have you seen check-then-insert break?

#Laravel #PHP #MySQL
```
