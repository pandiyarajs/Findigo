# Findigo

The opening uses the presenter’s original recording. The rest of the narration was synthesized locally from that short voice reference. This demonstration uses the original 5,000 simulated reports.

## 00:00 · Presenter introduction

[Presenter introduces Findigo]

## 00:06 · How Findigo is built

I built Findigo as a local web app for lost property. Let me show you how this backpack becomes a searchable report.

I used Codex to build the Python app, wire up the search branches in LangGraph, and write the evaluation scripts.

## 00:21 · Indexing a report

Each report stays in one piece. That keeps the color, location, and distinctive features together.

I index the words in SQLite. I also use an embedding model to turn the same report into a vector, which I store in ChromaDB.

## 00:35 · How LangGraph runs a search

When someone searches for a lost bag, the Python server passes the description to LangGraph. It runs two searches in parallel.

One looks for matching words, including aliases like backpack. The other searches by meaning. Hybrid Search combines their rankings.

With reranking enabled, the app adds points when the color, location, or identifying marks match the description.

## 01:01 · Checking an answer

When you open a result and ask a question, a LangChain prompt sends just that report and your question to the local model.

The app checks the evidence and cites the original report. If it can't verify a detail, it declines to answer.

## 01:15 · The comparison

A traveler loses a school bag. A finder calls it a backpack. Can we get the right report into the first five results?

## 01:24 · Search 5,000 reports

Let’s try it on 5,000 simulated reports.

I’ll enter the traveler’s description, leave the brand out, and hit Search.

## 01:33 · Compare four search methods

Here's our blue Nike backpack. Before running the test, I marked report number one as the target.

In the retrieval lab, compare the last two columns. Hybrid search ranks our backpack second. With reranking, it comes first.

## 01:49 · Recall at five

Now let's score a hundred searches. Each has one target. We give a search one point if the target appears in the first five, and zero otherwise.

Keyword search scored seventy two hits. Semantic search scored ninety. Both versions of hybrid search scored a hundred.

That looks perfect. But did the extra ranking step actually help?

## 02:10 · Reciprocal rank

I switch to fifteen descriptions written separately from the generator. Let's inspect the school bag.

Hybrid search puts the target in second place. Reranking moves it to first. Both count as hits.

Reciprocal rank gives second place half a point, and first place a full point. Anything beyond ten gets zero.

## 02:30 · Reranking experiment

Across all fifteen searches, the average rises from zero point six two to zero point six nine.

We kept the same search rules and switched the ranking bonus on and off. It moved good results higher, but found no extra targets in the top five.

## 02:46 · Inspect a miss

Here's the catch. We found only eleven of the fifteen targets. That's below our goal of ninety percent.

Look at this one. The person describes something they put cards in while borrowing books. No method finds the target in the first ten.

I add the brand, color, and leather design to my wallet search at the library. Now it ranks first. This retry stays out of the score.

## 03:08 · Verify a citation

Finding a report is only half the job. I'll open the backpack and ask where it was found.

The answer says, beside a bench. I open the citation and check those exact words in the original report.

## 03:22 · Test an unsupported question

In an early test, I asked who handed in an umbrella. The model said campus staff did, even though the report never named anyone.

I changed the prompt to request an exact quote. The app checks the text against the source and declines questions outside its scope.

Let's ask again. This time it refers me to the lost and found desk.

## 03:43 · Answer quality

I tested twenty questions. All ten answers came directly from the cited reports. All eight unsupported questions were declined.

But two questions we could answer were declined as well. Look at the broken zipper. The evidence is right there.

That's why I measure both source support and correct answers. A cautious system can still leave users stuck.

## 04:05 · Latency budget

For speed, I timed search and report answering together, after warming up the models.

Nineteen of twenty runs finished in about two hundred and eighty five milliseconds or less, well inside my two and a half second budget.

## 04:20 · What to test next

My next test would use descriptions from real travelers. Our generated examples share vocabulary with the search rules.

## 04:29 · Closing thought

The traveler said school bag. The finder said backpack. Findigo connects the two and shows you the evidence.

Findigo. Lost somewhere. Found smarter.
