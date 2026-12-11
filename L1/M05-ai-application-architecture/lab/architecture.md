# Reference architecture: the refund helper, version 2

Module M5, Sat 12 Dec 2026. Print one copy per team, on one page.

A food delivery app wants the refund helper in two places: the support chat inside the app, and the support email
inbox. A team has proposed the design below. It works in their demo. Your job is to read it as a reviewer.

```mermaid
flowchart LR
    U1([Customer, in-app chat]) --> LB[Load balancer]
    LB --> A["A. Chat service<br/>3 servers"]
    U2([Customer, email]) --> B["B. Email service<br/>reads the inbox every minute"]
    A --> C["C. Context builder"]
    B --> C
    C --> DB[(Orders database)]
    C --> D["D. Model call<br/>gpt-5, hosted"]
    D --> E["E. Answer checker"]
    E --> F["F. Payment service"]
```

## What each box does

**A. Chat service.** Receives each chat message. Runs on 3 servers behind a load balancer, which sends each message
to whichever server is least busy. Each server keeps the conversations it has seen in its own memory, and sends the
whole conversation so far with every new message.

**B. Email service.** Reads the support inbox once a minute. One email is one complaint. It has its own copy of the
prompt in its code; the chat service has another copy. When someone spots a bad refund, they edit the copy in that
service and deploy it the same day.

**C. Context builder.** Looks up the order by its id in the orders database (Postgres, about 3 ms). To be safe, it
also adds the full 15-point refund policy, the customer's last 20 orders and today's menu, "so the model has
everything it could need". If the order lookup fails, it writes "Order details are not available right now." in
place of the order, and carries on.

**D. Model call.** Sends the prompt and the context to `gpt-5`, a hosted model, with schema mode on and temperature
0. The call waits for as long as the model takes to answer. Only this provider is set up.

**E. Answer checker.** Parses the answer as JSON. If it doesn't parse, it asks the model again, until it does.

**F. Payment service.** Pays every answer that the checker passes, straight to the customer's payment method. No
amount is too big to pay automatically.

## What the team measured in their demo

- 20 complaints, all answered. 18 of the refunds were right.
- The chat felt "a bit slow" on some messages.
- Nobody saw an error.

## Your task

1. Name the layer of every box: **prompt**, **context**, **model** or **code**. Some boxes hold more than one.
2. Find the weak points. A weak point is a part of the design where a customer gets the wrong refund, waits too
   long, or where the cost grows without anyone noticing.
3. Rank your three weakest, and say which one you would fix first.

Use the [worksheet](template.md).
