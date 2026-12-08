# Project guidance

## Goal
Build a small, understandable computational physics or engineering project for a college course. The project should produce numerical results, include meaningful data analysis, and be straightforward to explain in a short video.

## Work efficiently
- Start by checking the existing files and understanding the current state before proposing changes.
- Keep the solution focused on the assignment and its deadline. Prefer the simplest approach that answers the scientific question; avoid unnecessary frameworks, dependencies, abstractions, and polish.
- Make small, targeted edits. Explain important choices in plain language so the student can understand and present the work.
- Avoid repeated broad scans, regenerating unchanged files, and long speculative plans. Ask before doing expensive or unusually large work.
- Use concise answers and focused commands. Run only checks that are relevant to the change or requested by the student; summarize what was checked and any limitation.

## Scientific and programming quality
- Use Python as the default unless the student chooses a web-based project.
- State assumptions, units, parameter values, and numerical methods clearly. Make plots and analysis traceable to reproducible code and data.
- Prefer readable code and standard scientific Python tools. Add dependencies only when they are needed and explain how to install them.
- Do not invent results. Recompute results from the project code and distinguish model assumptions from conclusions.
- Help the student learn: explain the key ideas and leave them able to describe how the code works.

## Git and sharing
- Keep changes in small, reviewable commits and help the student commit and push frequently when GitHub is set up.
- Never put passwords, tokens, API keys, private data, or local environment files in Git. Check what will be published before creating a public repository.
- Keep the README useful to a classmate: question, method, how to run, dependencies, results, and limitations.
- Prepare the project so the student can demonstrate it and summarize it clearly in a short video.
