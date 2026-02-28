# Human Annotation Instructions
## Study: AI Coding Agent Failure Modes in Conference Talks

### Your Task
You will read 75 short passages (each ~300 words) extracted from AI engineering
conference talk transcripts. For each passage, classify whether each of 5 failure
modes is **described as having actually occurred** to the speaker or someone they
are directly reporting on.

### CRITICAL DISTINCTION
A speaker DISCUSSING a failure mode in general terms is NOT the same as a speaker
REPORTING that it happened to them or a specific project. Only classify as "present"
if the passage describes a specific incident or firsthand experience.

Examples:
- "AI agents tend to get stuck in loops" -> death_loops = 0 (general discussion)
- "Our agent got stuck trying the same fix 10 times on the migration" -> death_loops = 1 (specific incident)

### The 5 Failure Modes

# Failure Mode Codebook

## 1. Death Loops

**Definition**: The AI coding agent enters a cycle where it repeatedly attempts the same or similar fix for an error, failing each time without meaningful progress or strategy change.

**Inclusion Criteria**:
- The developer describes the AI trying the same approach 3+ times
- The AI cycles between two or more failed solutions without converging
- The developer explicitly states the AI "got stuck" or "kept trying the same thing"

**Exclusion Criteria**:
- The AI tries 2 different approaches (this is iterative debugging, not a loop)
- The developer is the one repeating prompts (this is human iteration, not AI looping)
- General slowness without repetition

**Positive Examples**:
1. "The agent kept trying to fix the import error by changing the module name back and forth"
2. "It went through 10 rounds of adding and removing the same dependency"
3. "Codex got stuck in an infinite loop trying to create the project structure"

**Negative Examples**:
1. "The AI suggested a fix, it didn't work, so we tried a different approach" (iteration, not loop)
2. "The build was slow" (performance, not looping)
3. "We had to prompt it several times" (human-driven retry, not AI loop)

---

## 2. Phantom Environment Bugs

**Definition**: The AI attempts to fix the application code when the actual root cause is an environmental issue (server state, port conflict, database corruption, stale cache, wrong config, missing API key, etc.).

**Inclusion Criteria**:
- The real fix required restarting a service, clearing cache, or changing config
- The AI modified source code in response to an environment-level error
- The developer identifies that the problem was "not in the code"

**Exclusion Criteria**:
- The code genuinely had a bug AND there was also an env issue
- The AI correctly identified the environment issue
- Config-as-code issues (e.g., Dockerfile bugs are code bugs)

**Positive Examples**:
1. "The AI kept editing the database query, but we just needed to restart the server"
2. "It tried to fix the connection code, but the real issue was the port was occupied"
3. "The model kept changing the API call format, but the API key was just expired"

**Negative Examples**:
1. "The Docker config was wrong and the AI fixed it" (config IS code)
2. "The AI identified we needed to restart" (correct diagnosis)
3. "There was a network timeout" (transient, not misdiagnosis)

---

## 3. Silent Regressions

**Definition**: While attempting to fix one issue, the AI introduces a new bug or breaks existing functionality in a different part of the system, without acknowledging or noticing the breakage.

**Inclusion Criteria**:
- A previously working feature stops working after the AI's change
- The AI does not mention or test the broken functionality
- The developer discovers the regression independently

**Exclusion Criteria**:
- The AI explicitly notes a trade-off or known side effect
- The breakage was in the same function/component being edited (that's the original bug)
- The developer asked the AI to make a breaking change

**Positive Examples**:
1. "It fixed the login but broke the registration page silently"
2. "The database migration worked but silently dropped a column used elsewhere"
3. "After the AI's CSS fix, the mobile layout was completely broken"

**Negative Examples**:
1. "The AI said this change might affect the API" (acknowledged, not silent)
2. "The fix had a typo" (same component, not regression)
3. "We decided to remove that feature" (intentional)

---

## 4. Context Amnesia

**Definition**: The AI loses track of previously established context, decisions, code changes, or conversation history during a session, leading to contradictory actions or forgotten requirements.

**Inclusion Criteria**:
- The AI re-introduces code it previously removed
- The AI asks about something already discussed
- The AI forgets a constraint or requirement stated earlier
- The AI silently deletes or overwrites previous work

**Exclusion Criteria**:
- The session naturally moved to a new topic (context switch, not amnesia)
- The AI has a genuine new context window (new session)
- The developer changed requirements

**Positive Examples**:
1. "The AI forgot we were using TypeScript and started writing JavaScript"
2. "It deleted the error handling we added 5 minutes ago"
3. "The model forgot the context of the user's previous interactions"

**Negative Examples**:
1. "We started a new session" (fresh context, not amnesia)
2. "The developer changed the requirements" (not AI forgetting)
3. "Different prompt, different output" (expected behavior)

---

## 5. Human Bail-Out

**Definition**: The developer explicitly stops using the AI agent and writes code manually, due to loss of trust, frustration, or the judgment that it would be faster to do it themselves.

**Inclusion Criteria**:
- The developer explicitly states they're "doing it manually" or "writing it myself"
- The developer expresses loss of trust in the AI's output
- The developer takes over after multiple failed AI attempts
- The developer says the AI "can't handle this"

**Exclusion Criteria**:
- The developer makes a small edit to AI-generated code (collaboration, not bail-out)
- The task naturally completed and the developer moved on
- The developer is teaching/explaining, not bailing out

**Positive Examples**:
1. "I'm just going to write it myself, I don't want to spend hours debugging"
2. "We can't keep relying on this AI tool. It's just not working for us"
3. "I had to take over because the agent couldn't handle the complexity"

**Negative Examples**:
1. "I tweaked the output slightly" (normal editing)
2. "The AI finished and I moved on to manual testing" (task complete)
3. "I showed the AI how to do it, then it continued" (teaching)


### How to Code
1. Read the passage carefully
2. For each failure mode, mark 0 (absent) or 1 (present)
3. If you mark 1, copy the specific phrase or sentence that is your evidence
4. Rate your confidence: 1=unsure, 2=fairly confident, 3=very confident
5. Add any notes about ambiguous cases

### Rules
- Code independently. Do NOT discuss your annotations with the other coder until
  both of you have finished all 75 passages.
- If in doubt, lean toward 0 (absent). We want conservative coding.
- A passage can have 0, 1, or multiple failure modes present.
- Take breaks. Annotation fatigue degrades quality — do max 25 passages per sitting.
