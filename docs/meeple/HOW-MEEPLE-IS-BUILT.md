# How Meeple is built

The canonical record of Meeple's architecture, with the ElevenLabs integration in depth.
Written from the code on Nov 28, 2026. Every claim below names the file it comes from.

## 1. What Meeple is

Meeple (meeple.chat) is a background matchmaker for professional introductions.

1. You make a meeple: a small 3D character that is an AI agent of you. You train it by talking to it for a couple of minutes.
2. Your meeple gets a public page (`meeple.chat/yourname`) where anyone can talk or type to it. It answers as you, only from what you told it.
3. Overnight, your meeple meets other members' meeples. The two agents hold a short conversation and a separate judge decides, for each side, whether the two people should meet.
4. If both sides are a match, both people are told. Both must say yes before anyone is introduced. There is no cold outreach and no feed.

Voice is how a person gets into the system and how a visitor meets them. That is the part ElevenLabs runs.

## 2. The stack

| Layer | What | Where |
|---|---|---|
| App | Next.js 16 (App Router), React 19, Tailwind 4, TypeScript | `app/`, `components/` |
| Hosting | Vercel, with 17 scheduled jobs | `vercel.json` |
| Database and sign-in | Supabase: Postgres with pgvector (1024-dimension vectors), Supabase Auth (LinkedIn, X, Google, email link) | `supabase/` (schema plus 27 migrations) |
| Voice | ElevenLabs: Agents (live calls), text to speech, speech to text | `lib/voice/` |
| Language models | Claude through the Anthropic SDK. Haiku for anything live or high volume, Sonnet for profile building, card compiling and judging | `lib/profile/claude.ts`, `lib/meet-models.ts` |
| Embeddings | Code order: Voyage, falling back to OpenAI, then OpenAI's `text-embedding-3-small` through OpenRouter. In production (2026-11-30, from Meeple's own docs): OpenRouter is the confirmed key (Meeple `CLAUDE.md`, "Confirmed in production", Nov 23), and the enrichment funnel's embed stage is "OpenAI text-embedding-3-small via OpenRouter" (`PLAN-NOV17.md`). `VOYAGE_API_KEY` and `OPENAI_API_KEY` are listed only as "check in Vercel before relying on one". Open: confirm no Voyage key is set in Vercel production. Checked 2026-12-02 on main (7567c749): order is Voyage (`voyage-4`), then OpenAI direct, then `openai/text-embedding-3-small` via OpenRouter. Each person has an OFFER vector (who they are) and a SEEK vector (who they want to meet); matching crosses them | `lib/embeddings.ts` |
| 3D | Characters, a planet and streets exported from Lattice and driven by parameters from the page | `public/meeples/`, `lib/lattice-player.ts` |
| Email, messages, push | Resend, Twilio (WhatsApp), Web Push | `lib/email`, `lib/whatsapp.ts`, `lib/push.ts` |
| Analytics | PostHog | `instrumentation-client.ts` |

Scale of the codebase: about 1,590 commits since Oct 29, 2026, about 330 modules in `lib/`, 127 unit test files, a Playwright suite, and a scripted golden set for the agent conversations.

Security posture of the data layer: every table has row level security on with no policies, and all rights revoked from the browser roles. Only the server, holding the secret key, reads or writes (`supabase/schema.sql`). The browser never talks to the database.

## 3. System overview

```
            TRAIN (voice)                         VISIT (voice or text)
  owner ── ElevenLabs trainer agent      visitor ── ElevenLabs meeple agent
              │ transcript                              │ transcript
              ▼                                         ▼
      ml_sessions (Postgres) ◀──────────────────────────┘
              │
              ├─▶ profile build (Claude Sonnet) ─▶ ml_meeples.profile ─┐
              ├─▶ memory extraction (Claude Haiku) ─▶ ml_memories      │ fed back into the
              └─▶ caller screening ─▶ a brief for the owner            │ next call's prompt
                                                                       ▼
   notes ─▶ agent card ─▶ nightly shortlist ─▶ agent-to-agent meeting ─▶ judge x2
   (ml_notes)  (ml_agent_cards)  (SQL, no model)   (retrieve, propose,     │
                                                    evaluate, code check)   ▼
                                                             match ─▶ yes + yes ─▶ intro
```

The loop that matters: a voice call produces a transcript, the transcript becomes structured knowledge, and that knowledge is what the next voice call speaks from.

## 4. ElevenLabs: how it is integrated

### 4.1 What we use

| ElevenLabs product | Used for | Code |
|---|---|---|
| Agents (conversational AI, WebRTC) | The training call with your own meeple; a visitor's call to anyone's meeple | `lib/voice/agents/`, `lib/voice/server.ts`, `lib/voice/useVoiceSession.ts` |
| Text to speech | The morning briefing read aloud; spoken replies during onboarding | `speak()` in `lib/voice/server.ts` |
| Speech to text (Scribe) | Dictating to your meeple; recording and transcribing real conversations up to 90 minutes, with speakers separated | `lib/voice/stt.ts`, `app/home/useRecorder.ts` |
| Voice library | A curated set of 12 everyday voices and 6 character voices a member picks from, with preview clips | `lib/voice/voices.ts` |

### 4.2 Two agents, not one per member

The central design decision. There are exactly two ElevenLabs agents for the whole product:

- **The trainer** (`lib/voice/agents/training.mjs`): interviews a member to learn who they are.
- **The meeple** (`lib/voice/agents/meeple.mjs`): one template that becomes any member's meeple for the length of one call.

Everything that makes a call personal is passed in when the session starts, as dynamic variables and overrides:

| Per call | How it is passed |
|---|---|
| Who it is (`owner_name`, `first_name`) | Dynamic variables |
| Everything it knows (`profile`) | One dynamic variable, rendered from the database for this caller |
| How it sounds in words (`tone`) | Dynamic variable, from the member's tone sliders |
| Its first line (`greeting`) | Dynamic variable, used as the agent's `first_message` |
| How to reach the real person (`booking`) | Dynamic variable |
| The voice | `overrides.tts.voiceId` |
| Delivery (stability, speed) | `overrides.tts`, computed from the tone sliders (`lib/voice/tone.ts`) |

Why one template: nothing to create, sync or delete per member; a prompt fix reaches every meeple at once; and a member's knowledge lives in our database, where they can edit it, not in an agent's configuration. The agent's override permissions are set narrowly: the meeple agent allows voice, stability and speed to be overridden; the trainer allows only the voice. The prompt and the model can never be overridden from a browser.

### 4.3 Agents as code

Both agents are defined in the repository as plain config objects: prompt, model, voice settings, limits. `npm run setup-agents` (`scripts/setup-voice-agents.mjs`) creates them, or patches them when their ids are already in the environment. The agent configuration is reviewed, versioned and deployed like any other code, and nobody edits prompts in a dashboard.

Settings in those files, and why:

- **LLM:** Claude Haiku, temperature 0.4 for the meeple and 0.5 for the trainer. Fast enough for live voice, and careful with "only say what is in the profile".
- **TTS:** Turbo v2 with streaming latency optimisation at 1, stability 0.6, speed 0.94. Found by listening: Flash at the maximum latency setting started speaking before it had read the sentence and sounded rushed, and a newer model dropped some live calls on the first real reply. Speed is held between 0.90 and 0.98 for every tone because anything near 1 sounded rushed on live calls.
- **Hard stops:** 300 seconds for a visitor call, 480 for a training call, set on the agent so a session can't run on even if our own checks fail.
- **Call limits:** concurrency and a daily limit per agent, with bursting off.
- **Auth on:** the agents are private. A session can only start with a token from our server.

### 4.4 The life of a visitor's call

```
browser                      our server (Next.js route)                 ElevenLabs
  │  POST /api/talk/start          │                                        │
  │ ─────────────────────────────▶ │ 1. load the meeple, check it's live    │
  │                                │ 2. check spend ceiling and daily caps  │
  │                                │ 3. GET conversation token ───────────▶ │
  │                                │ ◀─────────── token + conversation id   │
  │                                │ 4. insert ml_sessions row (the id)     │
  │                                │ 5. render profile + memory for caller  │
  │ ◀──── token, variables, voice  │                                        │
  │  startSession(token, vars, overrides)  ── WebRTC ─────────────────────▶ │
  │  ... the call ...                                                       │
  │  POST /api/talk/finish         │                                        │
  │ ─────────────────────────────▶ │ 6. GET the conversation (poll) ──────▶ │
  │                                │ ◀──────── transcript, duration, agent  │
  │                                │ 7. save; then memory + screening       │
```

Decisions inside that flow:

1. **The API key never leaves the server.** `lib/voice/server.ts` is the only code that holds it. The browser gets a one-time conversation token.
2. **The session is recorded before the call starts.** The token request returns the conversation id, so the row in `ml_sessions` exists before the browser can connect. Caps count sessions still in progress (up to five minutes each), so opening calls in parallel can't dodge a limit (`lib/caps.ts`).
3. **The transcript comes from ElevenLabs, never from the browser.** When a call ends the browser sends only the conversation id. The server fetches the finished conversation from the ElevenLabs API, waiting for it to reach `done`. It then checks that the conversation belongs to the expected agent and that the request comes from the same visitor who started it. A client can't forge what was said or how long it lasted. The route is safe to call twice.
4. **What is sent to the browser is treated as public.** Dynamic variables pass through the caller's browser on the way to the agent. So a visitor's variables are rendered differently from the owner's (`lib/prompt.ts`, `forVisitor`): the off-limits list is left out, private goals are left out, and only memories the member made public are included. The owner testing their own meeple gets the full set.
5. **Delivery cues are stripped.** Expressive voice models write tags like `[laughs]` into their text. Both the live transcript and the stored one drop them, and the prompt tells the model not to write them.

### 4.5 The training call

"Talk to it" (`app/api/train/start`, `app/api/train/finish`, `app/start/TalkCall.tsx`). The trainer agent is one prompt with several modes, chosen by the first word of a variable the server writes:

- **`QUICK:`** the first ever talk. Two minutes, built to feel like a game, not an interview ("Coffee or tea?"), with the two questions that matter placed second: what world you work in, and who your meeple should go and find.
- **`MEET:`** onboarding. The server passes a fixed opening and up to three questions written from the member's background, asked one at a time, then the call ends.
- **Returning members:** the server passes what earlier sessions covered as a list of chapters marked covered, thin or untouched, and the agent picks up the first thin one.

Two details worth calling out:

- **The agent keeps time itself.** The prompt reads ElevenLabs' own `system__call_duration_secs` variable before every turn, with rules at 210 and 300 seconds, so it wraps up on its own instead of being cut off.
- **It never re-asks what it knows.** `known_context` carries the member's resume summary, goals and the titles of stories already told. The prompt also forbids asking why someone left a job or had a gap.

When the call ends, the server:

1. Fetches the transcript from ElevenLabs and saves it.
2. Scores how well each chapter is now covered, so the next talk asks about what is thin.
3. Derives the meeple's tone from how the person actually talked, unless they set the sliders themselves.
4. Rebuilds the structured profile with Claude Sonnet from the resume, the twelve most recent training transcripts and typed notes (`lib/build.ts`). What the member removed by hand stays removed.
5. Tells the member what this one talk taught it, in a few lines.
6. Detects a stalled call (the last word was the member's and the agent never answered) and reports it, keeping what was said.

### 4.6 What a call turns into

A finished visitor call feeds three things (`app/api/talk/finish`), all run after the response so the caller never waits:

- **Memory.** Claude extracts durable facts from the transcript and resolves them against what is already remembered, as ADD, UPDATE or DELETE (`lib/memory.ts`). What the meeple learned about the caller is kept. What a visitor said about the owner is held as pending until the owner confirms it: a stranger can never write a fact about you. On the next call, the most relevant memories are ranked by recency, importance and relevance and added to the prompt, so the meeple can say "last time you mentioned".
- **Screening.** If the member has said who they want to hear from, the call is judged like a typed chat and becomes a brief in their inbox: who called, what they want, how they fit (`lib/inbound.ts`). During the call the agent is told only how to find out who is calling. What the member is screening for is never in the prompt, because the prompt passes through the caller's browser.
- **The session record,** which is also the ledger every cap is counted from.

### 4.7 One character, two channels

Text chat does not have its own prompt. `textSystemPrompt()` in `lib/prompt.ts` takes the same agent prompt that ElevenLabs runs, swaps the one paragraph about voice for one about texting, fills the same variables, and runs it on Claude directly. A member's meeple is the same character with the same rules whether you call it or type to it, and a fix to one is a fix to both.

### 4.8 Cost control

Voice is the only real cost in the product, so every limit lives in one file (`lib/config.ts`) and is counted from one table.

| Limit | Default |
|---|---|
| All voice, ever | A dollar ceiling (`SPEND_CAP_USD`), computed from seconds used |
| An owner training and testing | 30 minutes a day |
| A visitor, across every meeple | 6 minutes a day |
| All visits to one meeple | 90 minutes a day, so one viral page can't spend the ceiling |
| Signed out, with no meeple of their own | One call a day, then an invitation to make one |

Visitors never sign in. A visitor is a hash of their IP address and a random browser id, salted with a server secret, so the database holds neither raw value (`lib/caps.ts`). When a cap is reached, voice "rests" and text chat keeps working. The duration limits on the agents themselves are the backstop behind all of it.

### 4.9 The client

- **A thin wrapper.** Pages use `useVoiceSession()` (`lib/voice/useVoiceSession.ts`): start, stop, live transcript, "is talking". Nothing else imports the ElevenLabs SDK, so the vendor boundary is two files, one on the server and one in the browser.
- **Loaded on intent.** The SDK is about 165 KB. Loading it when the page went idle cost every phone a measured 275 ms freeze for a call most visitors never start. Now the page only opens connections to the ElevenLabs API and its WebRTC host at idle, and fetches the code when a pointer reaches the mic button, on focus, or on touch down, which comes before the click (`components/HomeCast.tsx`).
- **Microphone permission in parallel.** The permission prompt and the token request overlap instead of running one after the other. The probe stream is released before the call opens its own, because phones can cut a microphone off when two are open.
- **The character's mouth follows the voice.** The SDK exposes the output volume and frequency data. The animation loop reads both every frame: loudness opens the mouth, and the balance of high to low frequencies picks the mouth shape (`lib/meeple-anim/driver.ts`).
- **It degrades.** A blocked microphone inside an embedded frame gets its own instructions. Every voice surface has "type instead".

### 4.10 Speech to text

`lib/voice/stt.ts` wraps Scribe behind three modes, so no screen ever breaks on a missing key:

- **live:** a key is set and allowed to transcribe.
- **mock:** `VOICE_MOCK=1` returns a fixed sentence, so screens can be built and tested with no key and no cost.
- **off:** a typed answer with a line for the screen to show. The screen falls back to the browser's own dictation, then to typing.

ElevenLabs keys are scoped per feature, so a key can exist and still be refused. The server finds out with one empty request (an allowed key is told the file is missing; a refused one gets 401 or 403), remembers the answer for ten minutes, and the screen asks before it starts recording.

Recording a real conversation (`app/home/useRecorder.ts`): a phone can't upload an hour of sound in one request, and nothing should be lost if the page closes. So the microphone is recorded in 45-second parts, each a complete file, each transcribed the moment it ends with diarization on. The words are kept in order and the audio is never stored, on the phone or the server. `turnsOf()` turns Scribe's word list into one line per change of speaker, because who said "I'll send it Monday" matters.

The module takes its `fetch` and environment as arguments, so all of the above is covered by unit tests with no network (`tests/stt.test.ts`).

### 4.11 Text to speech

`speak()` is used for one-off lines: the one-minute morning briefing in the member's chosen voice (`app/api/helper/briefing`) and spoken replies during onboarding. It tries the preferred model first and falls back to Flash if a given voice can't use it, so the line is always spoken.

## 5. The agents that meet each other

The other half of the product, built on Claude. The design follows published research, read in full and recorded rule by rule in `AGENT-ARCHITECTURE.md`: Generative Agents (Park et al.) for what an agent is and how it retrieves, A-MEM for memory as linked notes, CoALA for the decision cycle, SOTOPIA for two agents with private goals.

| Step | What happens | Model |
|---|---|---|
| Notes | Everything a meeple learns is one self-contained note with keywords, tags, context, an embedding and links to related notes | Haiku |
| Agent card | Compiled from the notes: identity, what they are building, needs, offers, dealbreakers. Every line must cite the notes it rests on or it is dropped in code. The member can edit or switch off any line | Sonnet |
| Shortlist | Need against offer in both directions, by vector similarity in SQL. Names, follower counts and seniority never enter it | None |
| Meeting | Eight turns at most. Each line is retrieved, proposed, evaluated against the member's rules, then checked in code before it is said. Either side may leave | Haiku |
| Judge | Run once for each side, with names replaced by "Person 1" and "Person 2". MATCH, NO MATCH or UNSURE. A match needs both | Sonnet |
| Match | Both people are shown who, why and the whole conversation. Both say yes before an introduction, which is claimed exactly once | None |

Principles that hold across it:

- **Rules are enforced in code, not only in prompts.** A member searching privately while employed must never have their employer named or their search hinted at. The writers are told so, and then every line is checked by pattern matching before it is said (`lib/quiet.ts`). The research is clear that a prompt rule is only likely to hold, and that a model judge is weakest at noticing a leaked secret.
- **What is true comes from the database.** Who is in the town and what the other agent said are written by code, never recalled by a model.
- **Another agent can never write a fact about you.** What a meeple hears in a meeting is stored as "their meeple said", never as a fact, and never enters the other person's card.
- **No agent agrees for its person.** It proposes. People decide.
- **Selection is cheap and runs over everyone; conversation is expensive and runs for a few.** A meeting was estimated at about three cents in model calls (`V2_ARCHITECTURE.md` 8.2), and a nightly token ceiling stops the job from starting new meetings once it is reached.
- **Sized honestly.** With a few dozen members, the system says "nobody tonight" when that is true.

## 6. Quality

- **Unit tests** with no network for the pure logic: memory rules, privacy checks, caps, speech to text, card compiling.
- **A golden set** of scripted pairs with a known right answer (should meet, should not, one side has a private goal), run against real models before any change to the agents ships.
- **A fairness check** that reruns scripted pairs with only the people's names changed and fails if a renamed pair fails where the original passed.
- **Rehearsal:** a member can send their meeple to meet a made-up pushy stranger and read what it said.
- **3D QA gate:** every scene is rendered on a desktop GPU and again with a GPU feature removed to match older iPhones. A commit touching the 3D exports is refused until a complete passing run is newer than the changed files.
- **Screens** are rendered and looked at at 380 and 390 pixels before shipping.

## 7. Why it is built this way

| Decision | Reason |
|---|---|
| One template agent, personalised per call | Member knowledge stays in our database, editable by the member; one prompt fix reaches everyone |
| Agents defined in the repository | Prompts and voice settings are reviewed and versioned like code |
| Server fetches the transcript | The browser can't forge content or duration; usage is counted from the vendor's own record |
| Variables rendered per audience | They pass through the caller's browser, so they are treated as public |
| A voice call ends in structured data | The call is an input to the profile, the memory and the inbox, not a dead end |
| The same prompt for voice and text | One character, one set of rules, two channels |
| Vendor code behind two files | Pages depend on our interface, so settings and models can change without touching screens |
| Every key optional | A missing or under-scoped key puts one feature into a stated "off" mode and never breaks a build or a screen |

## 8. Known gaps

- **Voice cloning is not wired up in the current code.** The data model, the consent record and the deletion path exist (`lib/meeple-personality.ts`, `app/api/meeple/route.ts`), and the privacy policy describes it, but members currently pick from the curated voices only.
- **The per-minute voice cost is an estimate** (`usdPerVoiceMinute` in `lib/config.ts`), used to compute the spend ceiling. It is not read from the ElevenLabs bill.
- **Calls end by a duration limit and the prompt's own goodbye.** The agents have no tools: they can't look anything up or take an action mid-call. Everything happens after the call, on our server.
- **The two memory stores are bridged, not unified:** the Home helper's memory (`lib/agent-memory.ts`) and the linked notes the meetings use (`lib/notes.ts`).

## 9. Where to look

| Topic | File |
|---|---|
| Agent definitions and prompts | `lib/voice/agents/meeple.mjs`, `lib/voice/agents/training.mjs` |
| Creating and updating the agents | `scripts/setup-voice-agents.mjs` |
| Server calls to ElevenLabs | `lib/voice/server.ts`, `lib/voice/stt.ts`, `lib/voice/voices.ts` |
| Browser hook | `lib/voice/useVoiceSession.ts` |
| Call UI | `components/VoiceTalk.tsx`, `app/start/TalkCall.tsx` |
| Starting and finishing calls | `app/api/talk/`, `app/api/train/` |
| What the agent is told | `lib/prompt.ts` |
| Caps | `lib/config.ts`, `lib/caps.ts` |
| Memory from calls | `lib/memory.ts` |
| Screening callers | `lib/inbound.ts` |
| Agent-to-agent meetings | `lib/night.ts`, `lib/meet.ts`, `lib/meet-models.ts`, `lib/quiet.ts` |
| The research behind the agents | `AGENT-ARCHITECTURE.md` |
| The full engineering design | `V2_ARCHITECTURE.md` |
