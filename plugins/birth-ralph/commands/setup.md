# /birth-ralph setup

Interactive setup to fill gaps found by assess.

## Instructions

First, run the assess logic to understand current state. Then interactively help the user fill in missing pieces.

### Setup Flow

1. **Run assess first** - Identify what's missing

2. **For each missing item, offer to help:**

   **If .claude infrastructure missing:**
   - Offer to run /birth-ralph install

   **If AGENTS.md is just the template:**
   - Ask the user for their project's:
     - Build command (e.g., `npm run build`, `poetry run pytest`, etc.)
     - Test command
     - Run command (for dev mode)
     - Any special setup notes
   - Update `.claude/ralph/AGENTS.md` with their answers

   **If roadmap missing:**
   - Explain that roadmap is the foundation for spec generation
   - Offer to run /birth-ralph roadmap

   **If git not configured:**
   - Note that ralph pushes after each iteration
   - Ask if they want to initialize git / add remote

3. **After filling gaps:**
   - Run assess again to confirm status
   - Show next steps

## Interaction Style

- Ask one question at a time
- Provide sensible defaults where possible
- Allow user to skip items they want to handle manually
- Be concise - don't over-explain

## Output

After setup completes, show:
- What was configured
- Current assessment status
- Recommended next action
