# Miora Together — Product and Interface Specification

**Status:** Design baseline, not production implementation  
**Version:** 1.0  
**Budget constraint:** $0 incremental spend  
**Existing individual-support experience:** Must remain unchanged until the shared feature is independently tested.

## Product promise

Miora Together gives two partners three connected experiences:
1. A private individual Miora space for each person.
2. One shared conversation where both partners can participate naturally.
3. An optional shared record of agreements and goals that both partners explicitly choose to save.

The purpose is not to keep a relationship together or decide who is right. It is to help both people understand what is happening, communicate more clearly, and decide what comes next.

Miora is a support and facilitation tool, not a licensed therapist or emergency service.

## Shared conversation interaction

### Natural participation
- Both partners can send messages at any time.
- Every message is attributed to its author.
- Miora is a separate participant with a visually distinct message style.
- Miora does not reply after every message and does not require rigid alternating turns.
- Miora may invite a quieter partner in, slow the exchange, clarify a misunderstanding, or reflect two different concerns when the conversation is stuck.
- Miora must not manufacture equivalence or assume equal responsibility.
- Miora should distinguish observed statements from interpretations and unknown motives.
- Either partner can pause or leave the shared session.

### Facilitator posture
Default to listening. Intervene selectively and briefly. Avoid scripted sympathy, scorekeeping, winner/loser framing, forced compromise, diagnoses, and promises to repair the relationship.

Miora must not assume reconciliation is the goal. A useful outcome can be greater clarity, a respectful decision to separate, or recognition that joint discussion is unsafe.

### Safety boundary
If disclosures indicate coercion, intimidation, threats, violence, stalking, or fear of retaliation, Miora should not encourage confrontation or continue ordinary joint facilitation as though both participants have equal freedom to speak. It should explain the limitation, encourage private specialist support and safety planning, and avoid exposing one partner's private disclosures to the other.

## Privacy and membership rules

These are launch blockers, not optional enhancements:
- Each person authenticates with their own account.
- A relationship space has two separately authenticated members.
- Private individual conversations are never readable by the other member.
- Private content is never silently included in a shared prompt, summary, memory, or retrieval query.
- Sharing an individual reflection requires a clear, per-item consent action that identifies exactly what will be shared and with whom.
- Shared chat history is visible only to current members of that relationship space.
- Membership changes and invitation acceptance must be authenticated and auditable.
- A partner leaving or unlinking must not delete the other person's individual account or private history.
- Do not create an owner/admin role that can read the other partner's private content.

## First release scope

### Include
- Create a relationship space.
- Invite a partner with a short-lived, single-use code or link.
- Accept an invitation while signed into a separate account.
- Show a shared chat with distinct partner identities and Miora as facilitator.
- Persist shared messages and load shared history.
- Pause a shared conversation.
- Save a shared agreement only after both partners confirm it.
- Leave/unlink a relationship space.
- Clear privacy explanations before joining and before sharing private content.

### Defer
- Voice and video.
- Relationship scoring, sentiment dashboards, or compatibility ratings.
- Automatic analysis of private chats.
- Automatic importing of private memories into shared sessions.
- Paid model integrations or any service that adds recurring cost.
- Claims that the product provides professional couples therapy.

## Interface design

### Navigation
- **My Miora:** existing individual support, unchanged.
- **Miora Together:** relationship invitation and shared conversation.
- **Our Progress:** mutually confirmed agreements and goals.

### Shared chat layout
- Header: Miora Together, relationship label, participant presence and a simple overflow menu.
- Conversation: chronological messages with sender labels; partner messages use two subtly different neutral tints; Miora's interventions use a separate sage-tinted card and facilitator label.
- Composer: one shared message field; messages are sent as the currently authenticated participant.
- Controls: pause, shared agreements, privacy information, and leave space.
- Do not display typing indicators or presence in a way that pressures either partner to respond.

### Calm colour system

Use a quiet, natural palette with sufficient contrast. Avoid bright saturated teal, peach-heavy cards, or gender-coded colours.

| Token | Hex | Use |
|---|---|---|
| Primary sage | #829B8D | Primary actions, selected navigation |
| Deep forest | #344C43 | Main text and headings |
| Mist | #E8F0EC | Partner A message surface |
| Pale lavender | #EFEDF4 | Partner B message surface |
| Warm porcelain | #F7F7F2 | Main background |
| Soft stone | #E7E8E1 | Cards, borders and dividers |
| Muted text | #68766F | Secondary text |
| Miora surface | #E1ECE5 | Facilitator message surface |
| Miora accent | #527765 | Facilitator label and accent |

Partner colours are intentionally low-saturation and non-gendered. Identity must always be conveyed by the sender label, not colour alone. Maintain accessible text contrast and test both light and dark system settings before release.

## Existing repository observations

The current Android client is a single Jetpack Compose activity in `app/src/main/java/com/miora/wellbeing/MainActivity.kt`. It currently has one authenticated individual account and individual conversation calls to the existing FastAPI backend. The backend authenticates through Supabase and stores individual conversations/messages associated with a single user ID.

Therefore, a shared chat must not be implemented by reusing the existing individual conversation endpoint or by simply changing its owner ID. That would risk leaking one partner's private data or making shared messages appear in an individual's history.

## Proposed implementation architecture

Implement shared relationship data as a separate domain:
- `relationship_spaces`: relationship ID, status, created timestamp.
- `relationship_members`: relationship ID, authenticated user ID, membership status, joined/left timestamps.
- `relationship_invites`: relationship ID, securely hashed single-use invite token, expiry, creator, redemption timestamp.
- `shared_conversations`: relationship ID, status, created timestamp.
- `shared_messages`: shared conversation ID, authenticated sender user ID, role/type, content, created timestamp.
- `shared_agreements`: relationship ID, text, proposer, confirmation state per member, timestamps.

Use foreign keys, unique constraints, indexes, and Supabase Row Level Security. Every shared read/write must verify current membership. Invite redemption must be performed by a trusted backend operation with transaction-safe single-use semantics. Never expose the Supabase service-role key to the Android client. The backend must derive the acting user from the verified access token; never trust a user ID supplied in a request body.

The exact SQL and endpoint contract must be reviewed against the live schema before implementation. Do not deploy a migration until its policies have been checked for cross-account isolation.

### API boundary (proposed)
- `POST /together/invitations` — create a short-lived invitation.
- `POST /together/invitations/redeem` — redeem invitation for the authenticated user.
- `GET /together/space` — fetch the caller's active relationship space and member display names.
- `GET /together/conversations/{id}/messages` — fetch shared history after membership verification.
- `POST /together/conversations/{id}/messages` — add a partner message or request a facilitator response.
- `POST /together/space/leave` — leave the shared space.
- `POST /together/agreements` and `POST /together/agreements/{id}/confirm` — create and mutually confirm shared agreements.

These are proposed contracts, not implemented or deployed endpoints.

## Zero-cost delivery plan

1. Finalize and review the data model and RLS policies.
2. Build the Compose shared-chat UI using the calm palette, initially against local/demo data clearly marked as a preview.
3. Add isolated backend endpoints and tests for membership, invitations, and shared messages.
4. Add database migrations and RLS isolation tests.
5. Connect the UI to the new endpoints.
6. Test with two separate accounts, including negative tests proving neither partner can read the other's private history.
7. Only then consider enabling the feature in a release.

Prefer existing Android, FastAPI, Supabase and Render infrastructure. Do not add paid services, subscriptions, or model dependencies. If the free-tier limits cannot support a safe feature, pause rather than weaken privacy.

## Acceptance criteria

- Two separate accounts can join one relationship space using an invitation.
- Both can send messages in the same chronological conversation.
- Sender identity is correct and cannot be spoofed by a request body.
- Miora can contribute as a distinct facilitator.
- Both can read shared messages while members.
- Neither can read the other's individual conversations, profile memory, or journal.
- A non-member cannot read or write shared messages.
- Expired, reused, revoked, or malformed invitations are rejected.
- Either partner can leave without deleting their individual account or private content.
- The existing individual Miora flow still passes its regression tests.
- No new paid dependency is required.

## Current implementation status

This document records the agreed product and technical design. It does not claim that invitations, shared accounts, shared chat, or database security policies have been implemented. The next code milestone should be an isolated UI preview and a separately reviewed database/API implementation.
