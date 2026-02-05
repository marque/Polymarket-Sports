# Project Todos

**Source of Truth:** AI/PRD.md
**Current Milestone:** [Milestone 1 of X]
**Last Updated:** [YYYY-MM-DD]

---

## Current Milestone: Milestone 1 - [Name]

**Goal:** [What we're achieving in this milestone]

### Tasks

- [ ] [Task 1 name]
  - **Requirement:** [What this must accomplish]
  - **Test plan:** [How we'll verify it works]
  - **Files:** [Where the code will live]

- [ ] [Task 2 name]
  - **Requirement:** [What this must accomplish]
  - **Test plan:** [How we'll verify it works]
  - **Files:** [Where the code will live]

- [ ] [Task 3 name]
  - **Requirement:** [What this must accomplish]
  - **Test plan:** [How we'll verify it works]
  - **Files:** [Where the code will live]

**Success Criteria:**
- ✅ [Criterion 1]
- ✅ [Criterion 2]
- ✅ [Criterion 3]

---

## Example: Completed Todo

- [x] ✅ Set up authentication (COMPLETED 2025-10-02)
  - **Requirement:** Users can log in with email/password
  - **Test plan:** Unit tests + manual login flow test
  - **Tested:** ✅ All tests pass, manual flow verified
  - **Committed:** abc123f
  - **Files:** src/auth/login.ts, src/auth/session.ts

---

## Example: In-Progress Todo

- [ ] 🔄 **Implement token refresh** (IN PROGRESS - 60%)
  - **Requirement:** Auto-refresh OAuth tokens before expiry
  - **Test plan:** Unit test + manual test with expired token
  - **Status:** 📍 Refresh logic works, need concurrent protection
  - **Next:** ➡️ Add mutex for concurrent refresh
  - **Files:** 📁 src/auth/oauth.ts:125-150
  - **Blocker:** None

**Good vs Bad Status Updates:**
- ✅ Good: "API integrated, need error handling"
- ❌ Bad: "I successfully integrated the API by creating a new service class and implementing the fetch methods, but I still need to add comprehensive error handling for network failures and timeout scenarios"

---

## Example: Blocked Todo

- [ ] 🚫 **Add payment processing** (BLOCKED)
  - **Requirement:** Process credit card payments
  - **Test plan:** Integration test with Stripe test mode
  - **Status:** 📍 0% - Waiting on decision
  - **Next:** ➡️ Blocked until Boss decides: Stripe vs PayPal
  - **Files:** 📁 src/payments/
  - **Blocker:** ⛔ Need to choose payment provider

---

## Next Milestones (Future)

### Milestone 2: [Name]
**Goal:** [Brief description]
- Not yet started

### Milestone 3: [Name]
**Goal:** [Brief description]
- Not yet started

---

## Completed Milestones

### Milestone 0: Project Setup (COMPLETED YYYY-MM-DD)
- [x] Created PRD
- [x] Set up GitHub repository
- [x] Initialized project structure
- [x] Configured build tools

---

## Todo Workflow Guide

### Emoji Legend

- 🔄 **In Progress** - Currently working on this
- ✅ **Complete** - Tests pass, code committed
- 🚫 **Blocked** - Waiting on decision or external dependency
- ➡️ **Next Action** - Immediate next step
- 📍 **Status** - Current progress details
- 📁 **Files** - Code locations
- ⛔ **Blocker** - What's blocking progress

### Starting a Todo
1. Add 🔄 emoji + make title **bold**
2. Change text to "(IN PROGRESS - X%)"
3. Add **Status:** 📍 line with current progress
4. Add **Next:** ➡️ line with immediate next step
5. Update **Files:** 📁 with actual file paths

### During Work
1. Update progress percentage (0% → 25% → 50% → 75% → 90%)
2. Update **Status:** 📍 as you progress
3. Update **Next:** ➡️ with current next step
4. If blocked: Change 🔄 to 🚫, add **Blocker:** ⛔

### Completing a Todo
1. Verify test plan executed ✅
2. Change 🔄 to ✅, mark [x] checkbox
3. Change "(IN PROGRESS - X%)" to "(COMPLETED YYYY-MM-DD)"
4. Add **Tested:** ✅ line with test results
5. Add **Committed:** line with commit hash
6. Keep completed items until milestone finishes

### Archiving
- When milestone completes, move all completed todos to "Completed Milestones"
- Keep only current milestone tasks visible
- Archive old milestones to `AI/Archive/todos-milestone-X.md`

---

## Notes

- **High signal/noise** - Keep status updates concise and actionable
- **Use emojis consistently** - 🔄 for in-progress, ✅ for complete, 🚫 for blocked
- **Only mark complete after tests pass** - Never mark done if tests fail
- **In-progress limit** - Work on 1-2 todos at a time max (look for 🔄 emoji)
- **Test plans required** - Every todo must have clear test criteria
- **Commit before completing** - Must have commit hash to mark complete
- **Update inline status** - Keep status current so next session knows where to continue
- **Bold in-progress titles** - Makes them easy to spot when scanning

---

*Todos are living documents - update frequently as work progresses.*
