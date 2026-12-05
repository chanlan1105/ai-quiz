---
name: "multiple-choice-questions"
description: "Writes multiple-choice exam-style questions based on markdown lecture notes. Use on invocation only."
---

# Multiple-choice questions from course content

The goal is to generate multiple-choice exam-style questions from the course content at the undergraduate level. The user must indicate the course content from which to generate questions, how many questions to generate, and how to distribute the questions. If left undefined, default to distributing the questions evenly across the targeted course content.

Each question should have 5 possible answers, with one correct answer and four plausible, but clearly incorrect distractors.

Add the questions to a json file `mcq/questions.json` with the following structure:

```json
[
  {
    "question": "What is the capital of France?",
    "answers": [
      "Berlin",
      "Madrid",
      "Paris",
      "Rome",
      "London"
    ],
    "correct": 2,
    "topic": "Geography",
    "type": "fundamentals",
    "explanation": "Paris is the capital of France."
  }
]
```

Note:
- The `correct` field contains the index of the correct answer in the `answers` array.
- The `topic` field is derived from the course content and should be a string no more than a couple of words.
- An explanation can be provided, but it is strictly optional. It should only be provided for non-trivial questions, and should be limited to one sentence.

The `type` field should be one of the following:
- "fundamentals": Recall of definitions, terminology, named laws/theorems, identifying components.
- "calculation": Apply a procedure to produce a value or string.
- "reasoning": Why / what-if / compare / predict-the-outcome / choose-the-right-approach.
- "gotchas": Common misconceptions, edge cases, easily confused terms, exceptions to rules.
