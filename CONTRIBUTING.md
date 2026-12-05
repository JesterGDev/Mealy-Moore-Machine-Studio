# Contributing Guide

Welcome to **Mealy/Moore Machine Studio**! This guide is written so that everyone on our 5-person team can contribute safely without overwriting each other's work or breaking the `main` branch.

---

## 1. Golden Rules

1. **Never push directly to `main`.** The `main` branch must always stay clean, runnable, and integrated.
2. **Work inside your assigned folder.** See the [Team Responsibilities](README.md#15-team-responsibilities) table in `README.md` and [Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx](Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx).
3. **Do not change shared interfaces silently.** If you need to change the FSM JSON schema, an API endpoint, or a public Python function signature, talk to Dawar and the team first and update the draft specs in `docs/`.
4. **Test before you open a Pull Request.** Make sure your module's tests pass and the app still starts locally.

---

## 2. First-Time Setup: Cloning the Repository

Clone the repository onto your computer and enter the project folder:

```bash
git clone https://github.com/<your-username>/mealy-moore-studio.git
cd mealy-moore-studio
```

Make sure your Git identity is set (you only need to do this once per computer):

```bash
git config --global user.name "Your Full Name"
git config --global user.email "your.email@example.com"
```

---

## 3. Branch Naming Convention

Always create a new branch from an up-to-date `main` branch before making changes.

Use one of these three prefixes:

- `feature/module-name` — for new modules or features
  - Examples: `feature/fsm-core`, `feature/frontend-editor`, `feature/codegen-c`, `feature/conformance-w-method`, `feature/example-controllers`
- `fix/issue-description` — for bug fixes
  - Examples: `fix/moore-initial-output`, `fix/health-cors-header`
- `docs/documentation-name` — for documentation updates
  - Examples: `docs/api-contract-review`, `docs/evaluation-tables`

---

## 4. Step-by-Step Git Workflow

### Step 1: Update your local `main` branch

```bash
git checkout main
git pull origin main
```

### Step 2: Create and switch to your branch

```bash
git checkout -b feature/your-module-name
```

(`git checkout -b` creates the new branch and switches into it.)

### Step 3: Make changes and check what changed

Check which files you edited or created:

```bash
git status
```

Preview line-by-line changes:

```bash
git diff
```

### Step 4: Stage and commit your work

Stage specific files (preferred so you don't commit temporary files):

```bash
git add backend/app/fsm_core/
```

Or stage all tracked/new non-ignored changes:

```bash
git add .
```

Commit with a clear, short message describing *what* you did:

```bash
git commit -m "Add Moore machine simulation in fsm_core"
```

Good commit message examples:
- `Add Mealy/Moore validation rules`
- `Build initial React Flow state canvas`
- `Add switch-based C code generator`
- `Create traffic light controller JSON example`

### Step 5: Push your branch to GitHub

```bash
git push -u origin feature/your-module-name
```

(`-u` links your local branch to the remote branch so future pushes only need `git push`.)

### Step 6: Open a Pull Request (PR) on GitHub

1. Open the repository page on GitHub.
2. Click **Compare & pull request** for your pushed branch.
3. Set the base branch to `main`.
4. Write a short summary explaining:
   - Which module you changed
   - How you tested it (commands run and results)
   - Any dependencies or interface questions for other team members
5. Request a review from **Dawar** (and any teammate whose module connects to yours).

---

## 5. Reviewing Another Person's Pull Request

1. Read the PR description and check which folders were modified.
2. Verify that the PR only edits the author's assigned module (unless coordinated in advance).
3. If the PR touches shared files (`docs/`, `backend/app/models/`, `frontend/src/types/`), verify that the team agreed on the change.
4. Pull the branch locally and run the relevant tests if needed:
   ```bash
   git fetch origin
   git checkout feature/teammate-branch
   ```
5. Leave polite, specific comments if something looks wrong or unclear, or click **Approve** when everything checks out.

---

## 6. Coordinating Shared Interface Changes

Our modules communicate through three shared contracts:

1. **FSM JSON Schema** — `docs/fsm-json-schema.md`
2. **Backend API Contract** — `docs/api-contract.md` and `backend/app/models/`
3. **C Runtime & Test Protocol** — `docs/c-runtime-protocol.md`

If you discover a missing field or edge case:
- **Do not** silently invent a new field name in your own module.
- Open an issue or message Dawar and affected module owners on the same day.
- Once agreed, update the contract doc, Pydantic models, and TypeScript types together.

---

## 7. Reporting Bugs & Integration Problems

When reporting a bug or integration mismatch (via GitHub Issues or team chat), include:

1. **Module affected** (e.g., `fsm_core`, `frontend`, `codegen`, `conformance`, `api`).
2. **Steps to reproduce** (the exact command, endpoint, or JSON input used).
3. **Expected result vs. actual result** (paste the full error message or traceback).
4. **Blocking status** using our Team Plan labels:
   - *Start blocker* / *Integration blocker* / *Final-testing dependency* / *Not a blocker*.

---

## 8. Before You Mark a Handover Done

Per Section 8.1 of [Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx](Documentation/Mealy_Moore_Machine_Studio_Team_Plan.docx), a module handover includes:
- Code pushed to GitHub in your assigned folder
- Updated module `README.md` with setup/run instructions
- Documented public function names or API routes
- At least one sample input and expected output
- Unit tests and their passing output
- Any known limitations clearly listed
