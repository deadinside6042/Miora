# Miora 2.0 — Product and Architecture Foundation

Status: planning baseline  
Branch: `miora-2.0-foundation`  
Production reference: Miora 1.0 on `main`

## Product direction

Miora 2.0 is the planned successor to Miora 1.0. Version 1.0 remains stable and continues operating independently while 2.0 is designed, built, and tested.

The central product addition is **Miora Together**: two partners can participate in one shared conversation with Miora acting as an impartial, psychologically grounded facilitator. The product is not designed to take sides or assume that preserving the relationship is always the right outcome.

## Core experience

### My Miora
- Each person has an individual space for private conversations.
- Individual conversation history is visible only to that account holder.
- Private conversations are not exposed to a partner or included in the shared conversation unless the owner explicitly chooses to share specific content.
- The individual experience retains Miora's steady, perceptive, plain-spoken conversational approach.

### Miora Together
- Two linked partner accounts can participate in a shared conversation.
- Both people can contribute naturally and openly; do not impose rigid alternating turns.
- Miora facilitates only when useful: for example, when one person is being talked over, the discussion is stuck, a clarification is needed, or the exchange is becoming difficult to follow.
- Miora remains impartial without flattening meaningful differences in responsibility, harm, power, or safety.
- The shared conversation has its own history, separate from either person's private history.

## Non-negotiable privacy and safety requirements

1. A partner must never be able to read, search, export, or infer the contents of the other person's private conversations through the app or API.
2. Shared conversation access must be explicitly granted by both participants and revocable through a clearly defined unlink/leave process.
3. Every private and shared conversation request must be authorized server-side. Hiding UI elements is not access control.
4. Shared messages must be associated with the shared conversation and the authenticated author.
5. Database policies (including Supabase Row Level Security where applicable) must enforce the same boundaries as the API.
6. Do not reuse the production 1.0 Supabase project or production user data for 2.0 development.
7. Do not copy production secrets, tokens, or credentials into source control or the 2.0 environment.
8. Safety support must account for coercion, abuse, threats, and situations where joint conversation may be unsafe; never force a couples format.

## Development and release boundaries

- Keep `main` and the deployed 1.0 service unchanged.
- Use this 2.0 foundation branch for isolated development until a dedicated repository is established.
- 2.0 must have its own backend deployment, environment variables, database project, app identity/package identifier, and release channel before any external testing.
- Do not point a 2.0 build at the 1.0 production database or API by default.
- Do not enable public registration, change 1.0 authentication settings, or alter 1.0 account data as part of 2.0 work.
- Keep the initial infrastructure compatible with the existing $0 operating constraint; identify free-tier limits and failure modes before relying on them.

## Initial architecture audit (read-only)

Inspected the current tracked Android, FastAPI, and Supabase migration files. This is a code-level audit only; production database policies and live service settings have not been independently inspected.

### Current component map

| Area | Current 1.0 implementation | 2.0 implication |
|---|---|---|
| Android client | Single Kotlin/Jetpack Compose app; most UI and networking live in `MainActivity.kt`. | Reuse visual foundations selectively, but split screens, API clients, session state, and conversation models before adding two modes. |
| App identity | Package/application ID is `com.miora.wellbeing`. | 2.0 needs a distinct application ID so it can be installed alongside 1.0. |
| API endpoint | Android Gradle config hardcodes the 1.0 Render URL in debug and release. | Make the 2.0 API endpoint independently configurable; never inherit the production URL as a 2.0 default. |
| Backend | FastAPI app in `backend/main.py`; AI provider/model are environment-configured. | Reuse the proven individual-chat behavior, but deploy it as a separate service with separate secrets and data. |
| Authentication | Supabase Auth password login and refresh endpoints; backend validates bearer tokens against Supabase. The current Android UI is sign-in-only. | Design partner linking on top of authenticated identities. Registration and account lifecycle need a deliberate 2.0 design. |
| Private conversations | Backend creates owner-scoped `conversations` and `messages`; API queries filter by both conversation ID and authenticated user ID. | Keep individual conversations strictly owner-scoped. Shared conversations must use a separate membership/authorization model, not weaken these checks. |
| Profile and memory | `user_profiles` stores preferred name and memory summary; backend loads it for the authenticated user. | Keep each partner's profile and memory private; never automatically inject one partner's private profile into the shared context. |
| Knowledge library | `knowledge_resources` contains approved shared reference material. | Can be recreated in a separate 2.0 database from reviewed source content; do not share production credentials. |
| Mood and journal | Mood and journal are stored locally using Android SharedPreferences; journal text is not sent to AI chat. | Revisit local storage protection and user-facing privacy explanations before external testing. |
| Database migrations | Tracked migrations define `user_profiles` and `knowledge_resources`. The backend also relies on `conversations` and `messages`, whose schema/policies are not defined in the tracked migrations inspected. | Recover and document the actual production schema/policies before designing 2.0 migrations. Do not assume undocumented RLS behavior. |
| Network boundary | Backend CORS currently allows all origins; credentials are disabled. | Set an explicit 2.0 origin policy once the 2.0 clients and domains are known. |

### Reuse from 1.0

- The established individual-support system prompt and conversational behavior, subject to safety review.
- The FastAPI/OpenAI-compatible provider integration and environment-based model configuration.
- Supabase Auth as an identity provider, if the 2.0 database and project are separate.
- Individual conversation persistence as a reference implementation, after confirming the actual database schema and RLS policies.
- Existing Compose palette and components as a starting point, not as a requirement to preserve the current single-screen-file structure.

### Redesign or verify before 2.0 testing

- Create separate 2.0 Android package/application ID and API configuration.
- Provision a separate Supabase project and independently deployed backend.
- Inspect the live 1.0 `conversations` and `messages` schema, indexes, constraints, grants, and RLS policies; the checked-in migrations do not contain their definitions.
- Design explicit partner relationship records, pending invitations, consent, revocation, and shared conversation membership.
- Implement server-side authorization and database RLS for private and shared conversation access before building shared-chat UI.
- Define what happens to shared history when a partner unlinks, deletes an account, or withdraws consent.
- Review local journal/mood storage and session-token storage; current Android code uses SharedPreferences.
- Review CORS, rate limits, error handling, and privacy-safe operational logging for the independent 2.0 service.

## Build sequence

### Phase 0 — Isolate and inspect
- Preserve the current 1.0 main branch and live deployment.
- Establish a separate 2.0 development line.
- Map the current Android client, FastAPI backend, authentication, conversation persistence, and Supabase schema.
- Identify which 1.0 components can be reused safely and which need redesign.

### Phase 1 — 2.0 individual foundation
- Create an independently configurable 2.0 app and backend.
- Preserve the proven individual conversation experience.
- Add clear account, privacy, data-retention, and deletion boundaries.
- Verify that the 2.0 environment cannot access 1.0 user data.

### Phase 2 — Partner relationship and consent
- Design partner linking with explicit consent from both accounts.
- Define invitation expiry, acceptance, decline, unlinking, account deletion, and recovery behavior.
- Define access control and database policies before implementing shared chat.

### Phase 3 — Shared conversation
- Add a separate shared conversation space and history.
- Support natural participation by both partners.
- Add facilitation that is responsive rather than turn-scripted.
- Test privacy isolation and adversarial access attempts before real-couple testing.

### Phase 4 — Controlled testing and successor release
- Test with synthetic accounts and non-sensitive test data first.
- Conduct limited opt-in testing only after privacy, safety, and operational checks pass.
- Release 2.0 as a separate app/service initially.
- Consider replacing 1.0 only after 2.0 is stable and users can migrate safely and voluntarily.

## Next engineering task

Recover the actual 1.0 database schema and RLS policies for `conversations` and `messages`, then design a separate 2.0 schema for individual conversations, partner relationships, shared conversations, and message membership. Keep all changes on this branch and in a new Supabase project. Do not modify production code, production data, authentication settings, or live service configuration during this work.
