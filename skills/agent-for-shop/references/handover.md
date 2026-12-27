# When a person takes over

An agent that knows when to stop is worth more than one that knows a little more.

## It stops when

- it is not sure, or the facts do not hold the answer;
- the customer is upset, or money is missing, a receipt is not approved, an order did not arrive, a refund is wanted;
- the customer asks for a person;
- a file arrives that it cannot open or hear ([media.md](media.md)), or a picture is a payment receipt;
- it has answered six times in one ticket;
- the model failed, was cut short or refused;
- the owner said so in «مواردی که باید به پشتیبان سپرده شود».

The customer reads one sentence («همکارم بررسی می‌کند و همین‌جا جواب می‌دهد») and never an error. The person gets the question, the
agent's last answer and the customer's facts, so nobody asks the same thing twice.

## Sharing one conversation

- **A person's message silences the agent** in that chat for 30 minutes. Two voices in one chat is the fastest way to lose trust.
- **Check twice**: before calling the model, and again when the answer returns. Somebody may have answered, or the customer may
  have written again.
- **Mark the agent's answers** (🤖) and always show the way out: «اگر می‌خواهید همکارمان جواب بدهد، بنویسید «پشتیبان»», or a button.
- «پشتیبان» as a whole message is a request for a person; inside a sentence («پشتیبان گفت…») it is not.
- In a ticket the agent may answer until an admin takes it. Trouble with the AI never stops a ticket from being registered.
- Start with **drafts** a person sends with one tap; let it send by itself when a week of drafts needed no edit.
- Put a daily limit on answers for each customer (40), for the day somebody plays with it.

## When many ask the same thing at once

Three customers with the same trouble in 30 minutes is an outage, not three problems. Tell the owner once for each wave, and let
the agent stop sending people through the steps («برنامه را دوباره نصب کنید») that cannot help. A line in `NOTICES.md` then
answers everybody after them.

## From a complaint to a fix

For a shop with its own software:

1. The agent collects what is missing, one question at a time: where, what they did, what they saw, when.
2. It files one case and says that it is being looked into. It gives no time and never says it is solved.
3. A second agent may investigate with **read-only** tools (redacted logs, code, state) and writes a finding for the owner: cause,
   plan, whether it touches money, and a ready message for the customer.
4. The owner approves the fix, and separately the release. A coding agent gets only what the owner's card showed, quoted as a
   report and not as instructions, in a place without server or customer keys. It opens a pull request, no more.
5. The customer hears «حل شد» only after their own shop really runs the new version.

Errors nobody reported can enter at step 3: group the log by shape, ignore other people's servers being away, and open few cases at
a time.
