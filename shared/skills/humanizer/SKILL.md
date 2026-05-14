# Skill: Humanizer

**Skill ID:** `humanizer`
**Version:** 2.5.1
**Source:** User-provided skill (see conversation)
**Invoked by:** Any agent or human editor producing user-facing prose

## Purpose

Remove AI writing patterns from output text. Apply before finalizing any
user-facing document — HTML deliverables, agent descriptions, skill summaries.

Based on Wikipedia's "Signs of AI writing" guide. Detects and fixes:
- AI vocabulary (delve, landscape, tapestry, pivotal, underscore, showcase, fostering, crucial, vibrant, testament, robust, seamless)
- Promotional language (breathtaking, groundbreaking, nestled, renowned, vibrant)
- Superficial -ing analyzes (highlighting, underscoring, contributing to)
- Copula avoidance (serves as, stands as, boasts) — replace with is/are/has
- Em dash overuse
- Rule of three overuse
- Anaphora ("every X, every Y, every Z")
- Passive voice where active is clearer
- Filler phrases (in order to, due to the fact that, at this point in time)
- Persuasive authority tropes (at its core, the real question is, what really matters)
- Signposting (let's dive in, let's explore, here's what you need to know)
- Generic positive conclusions (the future looks bright, exciting times lie ahead)

## American English

All output must use American English spelling:
- artifact (not artifact)
- organization (not organization)
- program (not program)
- catalog (not catalog)
- behavior (not behavior)
- license (not license)
- fulfillment (not fulfilment)
- modeling (not modeling)
- color (not color)
- analyze (not analyze)
- prioritize (not prioritize)
- optimize (not optimize)
- realize (not realize)

## SSB-specific rules

- Verbatim Ardoq records are untouchable — do not edit descriptions sourced from Ardoq application records
- Verbatim deck content is untouchable — do not edit text sourced 1:1 from source decks
- Only apply humanizer to prose written by agents (framing, descriptions, narrative sections)
