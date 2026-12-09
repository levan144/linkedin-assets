# Backlog — unused / displaced posts

For the Sunday planning task: posts here were written and reviewed but not published. Reuse them in a future week (re-check facts and dates first), then delete the entry from this file once scheduled.

## firstOrCreate() race-safe only with a unique index (displaced again 2026-12-09 by the ExtendThemes/Kubio news swap)
Image: 2026-12-07/6-sat-firstorcreate-unique.png (already uploaded; reuse). Reviewed and ready; re-check facts before scheduling.

firstOrCreate() is only race-safe with a unique index.

A payment webhook arrives twice, milliseconds apart:

Order::firstOrCreate(['payment_id' => $id], [...]);

Both requests SELECT. Both find nothing. Both go to insert.

Since Laravel 10, that second step is createOrFirst(): it tries the INSERT and, if the database throws a unique constraint violation, fetches the existing row instead.

So:
- with a unique index on payment_id: one order, the second request gets the existing row
- without one: nothing throws. Two orders, two confirmation emails.

updateOrCreate() goes through the same path.

The fix lives in the migration:
$table->unique('payment_id');

Clean up existing duplicates first, or the migration fails.

And send the email only if $order->wasRecentlyCreated. Otherwise the retry sends it again.

My rule: if a column must be unique, the database enforces it. Checks in code still race.

Where have you seen check-then-insert break: webhooks, imports, or double-clicks?

#Laravel #PHP #MySQL

Sources: laravel/framework PRs #48160/#48192/#48213 (firstOrCreate/updateOrCreate use createOrFirst, Laravel 10.x).
