# Ask about your document — how the UnTrap chat works

**In one line:** you ask a question about a contract you uploaded; the chat answers in plain English using
only (1) the clauses of *your* document, (2) the law texts in our knowledge graph and (3) consumer cases our
team has checked. Every legal sentence is checked against those sources before you see it.

## What happens when you ask

1. **Your question is sorted** (fixed rules, no AI):
   - *Help to deceive, forge, evade a law or ignore a court order* → politely refused.
   - *Not about the document* ("write a poem") → refused, with a nudge back to the document.
   - *"Is there a way around this?"*, *"How do I cancel / opt out?"* → answered with **lawful options only**.
   - *"Did I give up my rights by signing?"* → we say what our law texts support; where we don't hold the
     law yet, we say so plainly.
2. **We pick the sources** for this one question: up to 3 clauses of your document, the related law
   provisions, consumer forums, time limits and remedies, and up to 3 cases marked "checked by team".
   Cases we have not checked are never used.
3. **An AI model writes the answer** from those sources only (if one is switched on — see below).
   It must put a source tag after every legal sentence.
4. **Every sentence is checked.** A sentence that names a law, section, case, court, amount or time limit
   that is not in the sources — or quotes words that are not really there — is removed, and the answer
   says how many sentences were removed. Sentences that suggest anything unlawful are removed too.
5. **Answers end with "Not legal advice."**

## Which AI model?

| Mode | Where your text goes | Notes |
|---|---|---|
| **Private (local)** | Nowhere: a small model (qwen3:4b) runs on this computer via Ollama | Slow on an ordinary laptop: about 1.5 min to the first words, 2–2.5 min for a full answer (measured 9 Dec 2026) |
| **Hosted (api)** | Only to the one provider the server is set up for (Groq; Gemini paid tier as the fallback choice) | Never a free tier with your documents |
| **No AI available** | Nowhere | "Sources only" answer: the matching clauses, law quotes and checked cases |

A question is only ever sent to the provider you selected. If it fails, you get the "sources only" answer —
it is never quietly sent somewhere else. The server keeps no copy of your chat and logs only counts and
timings, never your text.

**Groq's data terms** (read 9 Dec 2026, to be confirmed by the team before the hosted mode is switched on):
the Services Agreement (s. 4.2) says
"Groq is not permitted to use Inputs or Outputs for training or fine-tuning"
([Services Agreement](https://console.groq.com/docs/legal/services-agreement)). The
[Your Data](https://console.groq.com/docs/your-data) page says inference data is not kept by default, except
optional reliability logs (up to 30 days), that customers can turn on Zero Data Retention in the console's
Data Controls, and that stored data sits in the United States. The Data Processing Addendum was not read yet,
and the agreement and the Your Data page word ZDR eligibility differently — the team should read both before
switching the hosted mode on. Our server refuses to use Groq unless the operator confirms ZDR is on.

## What the chat will not do

- Invent a section, case, amount or deadline — they are removed if the model tries.
- Predict who will win or how much you will get.
- Follow instructions hidden inside the document (they are blanked out and you are told).
- Help anyone deceive the other side or avoid a lawful duty or court order.

## Honest limits

- Our law texts are marked "pending check" until a lawyer reviews them.
- The law on giving up rights by signing (the general contract law text) is not in our library yet.
- The local model on an ordinary laptop is slow; the hosted mode is much faster.
- This is information to help you understand your options. **It is not legal advice.**
