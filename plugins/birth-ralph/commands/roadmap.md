# /birth-ralph roadmap

Scaffold and guide roadmap creation for the ralph workflow.

## Instructions

The roadmap is the foundation for the ralph spec/plan/build cycle. Help the user create a structured roadmap.

### Roadmap Structure

Ralph expects:
```
docs/
├── roadmap.md              # High-level vision and phases
└── roadmap-support/        # Detailed breakdowns per phase/area
    ├── phase-1-foundation.md
    ├── phase-2-features.md
    └── ...
```

### Setup Flow

1. **Check if roadmap exists**
   - If `docs/roadmap.md` has content, show it and ask if user wants to extend or replace
   - If empty/missing, proceed with creation

2. **Gather project vision**
   Ask the user:
   - What is this project? (one sentence)
   - What's the end goal? (what does "done" look like?)
   - Who is it for?

3. **Define phases**
   Guide user through defining 2-4 phases:
   - Phase 1: Foundation (what needs to exist first)
   - Phase 2: Core features (main functionality)
   - Phase 3: Polish (UX, reliability, edge cases)
   - Phase 4: Launch (deployment, operations, scale)

   For each phase, ask:
   - What's the goal of this phase?
   - What are the key deliverables? (3-5 items)

4. **Create docs/roadmap.md**
   Structure:
   ```markdown
   # [Project Name] Roadmap

   ## Vision
   [One paragraph from user input]

   ## Phases

   ### Phase 1: [Name]
   **Goal:** [description]
   - Deliverable 1
   - Deliverable 2
   - ...

   ### Phase 2: [Name]
   ...
   ```

5. **Create roadmap-support files**
   For each phase, create `docs/roadmap-support/phase-N-name.md`:
   ```markdown
   # Phase N: [Name]

   ## Goal
   [From user input]

   ## Work Items

   ### [Deliverable 1]
   **Description:** [expand on what this means]

   **Tasks:**
   - [ ] Task 1
   - [ ] Task 2

   **Acceptance Criteria:**
   - [ ] Criterion 1
   - [ ] Criterion 2

   ### [Deliverable 2]
   ...
   ```

6. **Explain next steps**
   - "Your roadmap is set up. Run `/birth-ralph run` and select 'spec' mode to generate specs from your roadmap."

## Interaction Style

- Conversational but efficient
- Help user think through their project structure
- Offer examples when they seem stuck
- Don't over-engineer - start simple, iterate later

## Output

After completion:
- List files created
- Show roadmap summary
- Explain how spec mode will use this
