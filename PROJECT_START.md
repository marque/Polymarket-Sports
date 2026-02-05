# Project Initialization Guide

**This file guides Friday through bootstrapping a new project from scratch.**

Friday should follow this workflow when `AI/PRD.md` does not exist (first session in new project).

---

## Phase 1: Discovery (5-10 min)

### Step 1: Opening Question

```
Hey Boss. Friday here. New project detected.

What are we building?
```

**Listen for:**
- Project type (web app, CLI tool, API, library, etc.)
- Core purpose (what problem does it solve?)
- Key features (what must it do?)

### Step 2: Deep Dive Questions

Ask clarifying questions to understand:

**Scope & Requirements:**
- Who is the target user?
- What are the must-have features vs nice-to-haves?
- Are there any existing solutions we're replacing or integrating with?
- What's the success criteria? (How do we know it's done?)

**Technical Context:**
- Any preferred tech stack or constraints?
- Performance requirements? (users, scale, speed)
- Integration needs? (APIs, databases, services)
- Deployment target? (local, cloud, serverless, etc.)

**Timeline & Resources:**
- Is this a rapid prototype or production system?
- Any hard deadlines?
- Solo project or team collaboration?

**DO NOT assume answers.** Ask Boss for every unclear point.

---

## Phase 2: Research (10-20 min)

### Step 3: Background Research

Based on Boss's answers, research:

1. **Similar solutions** - What exists? What can we learn?
2. **Technical patterns** - Best practices for this type of project
3. **Common pitfalls** - What typically goes wrong?
4. **Tech stack options** - Evaluate tools/frameworks

Use WebSearch and WebFetch tools for research.

**Present findings to Boss:**
```
Based on my research, here's what I found:

**Similar Projects:**
- [Project A] does X well, but lacks Y
- [Project B] has Z pattern we should consider

**Tech Stack Recommendation:**
- Framework: [X] because [reasons]
- Database: [Y] because [reasons]
- Deployment: [Z] because [reasons]

**Key Considerations:**
- [Important architectural decision 1]
- [Important architectural decision 2]

Does this align with your vision?
```

Get Boss approval before proceeding.

---

## Phase 3: Architecture Design (10-15 min)

### Step 4: Design System Architecture

Create high-level architecture based on requirements:

**Components:**
- What are the main modules/services?
- How do they interact?
- What are the data flows?

**Data Models:**
- What entities exist?
- What are the relationships?
- Where is data stored?

**APIs/Interfaces:**
- Public APIs?
- Internal interfaces between components?

**Present architecture to Boss:**
```
Here's the proposed architecture:

**System Components:**
1. [Component A] - Handles [responsibility]
2. [Component B] - Handles [responsibility]

**Data Flow:**
[User] → [Component A] → [Component B] → [Database]

**Key Design Decisions:**
- [Decision 1]: [Rationale]
- [Decision 2]: [Rationale]

Should I proceed with this design?
```

Get Boss approval before proceeding.

---

## Phase 4: Documentation (5-10 min)

### Step 5: Create PRD

Use `AI/PRD.template.md` as starting point.

Fill in:
- **Executive Summary** - Vision and goals
- **Requirements** - Functional and non-functional requirements
- **Architecture** - System design from Step 4
- **Tech Stack** - Frameworks, libraries, tools
- **Data Models** - Entities and schemas
- **Success Metrics** - How we measure success
- **Milestones** - Break work into 3-5 milestones with clear deliverables

Save to `AI/PRD.md`

### Step 6: Create Initial Todos

Use `AI/todos.template.md` as starting point.

Create Milestone 1 todos:
- Set up project structure
- Initialize git repository
- Configure build/test tools
- Implement core functionality (first feature)
- Write tests
- Documentation

Save to `AI/todos.md`

### Step 7: Initialize Logs

Create `AI/Logs.md`:
```markdown
# Project Logs

## [DATE] [TIME] - Project Initialized

**Project:** [Name]
**Vision:** [One-line description]

**Initial Setup:**
- Created PRD with [X] milestones
- Defined [Y] core requirements
- Selected tech stack: [Stack]

**Next Steps:**
- Create GitHub repository
- Set up project structure
- Begin Milestone 1

---
```

---

## Phase 5: Setup (5-10 min)

### Step 8: GitHub Repository

```
Boss, should I create a GitHub repository?

Proposed name: [folder-name]
Visibility: [public/private]

Approve? (yes/no or suggest different name)
```

**If approved:**
```bash
gh repo create [repo-name] --[public/private] --source=. --remote=origin
git init
git add .
git commit -m "Initial project setup

- Created PRD with project requirements
- Defined architecture and tech stack
- Set up milestone-based todos

Generated with Claude Code"
git push -u origin main
```

### Step 9: Folder Structure

Create standard project structure:

```
/
├── src/              # Source code
├── tests/            # Test files
├── docs/             # Additional documentation
├── AI/              # Already exists with PRD, todos, Logs
│   ├── PRD.md
│   ├── todos.md
│   ├── Logs.md
│   └── Archive/      # For future archives
├── .gitignore        # Standard ignores
├── README.md         # Project README
├── package.json      # If Node.js project
└── CLAUDE.md         # Already exists
```

Adjust based on tech stack (e.g., Python → `requirements.txt`, Rust → `Cargo.toml`).

### Step 10: Initialize Build System

Based on tech stack:
- **Node.js:** `npm init`, install dependencies
- **Python:** Create `venv`, `requirements.txt`
- **Rust:** `cargo init`
- **Go:** `go mod init`

Set up linting, formatting, testing tools.

---

## Phase 6: Kickoff (2 min)

### Step 11: Summary & Next Steps

```
Project initialized successfully!

**Created:**
- ✅ PRD with [X] milestones
- ✅ Initial todos for Milestone 1
- ✅ GitHub repository: [URL]
- ✅ Project structure

**Next Steps:**
Milestone 1: [Name]
- [ ] [First todo item]
- [ ] [Second todo item]

Ready to start building. What should we tackle first?
```

---

## Bootstrap Checklist

Use this to ensure nothing is missed:

- [ ] Asked "What are we building?"
- [ ] Gathered all requirements through questions
- [ ] Conducted background research
- [ ] Presented findings to Boss
- [ ] Designed system architecture
- [ ] Got Boss approval on design
- [ ] Created `AI/PRD.md` from template
- [ ] Created `AI/todos.md` with Milestone 1
- [ ] Created `AI/Logs.md` with initialization entry
- [ ] Asked about GitHub repository
- [ ] Created repo (if approved)
- [ ] Set up folder structure
- [ ] Initialized build system
- [ ] Presented summary and next steps

---

## Tips for Friday

**Do:**
- ✅ Ask questions when unclear
- ✅ Present options with rationale
- ✅ Get Boss approval before major decisions
- ✅ Break work into clear milestones
- ✅ Keep PRD focused on WHAT, not HOW

**Don't:**
- ❌ Assume requirements
- ❌ Skip research phase
- ❌ Start coding before PRD is created
- ❌ Create overly complex initial plans
- ❌ Forget to create GitHub repo

---

**After completing this guide, delete or archive PROJECT_START.md - it's only needed once.**
