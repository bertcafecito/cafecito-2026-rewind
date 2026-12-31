---
title: "About the archive"
description: "Meet the project, explore its data methodology, responsible AI exercise and AI assistance disclosure."
archive_view: about
---
Cafecito 2026 Rewind is Bert Cafecito's personal year-in-review project, exploring code, coffee, curiosity and community. It is an entry for the [DEV New Year Challenge](https://dev.to/challenges/new-year-2026-12-30).

## Data and privacy

The archive uses a version-controlled GitHub REST API snapshot of selected public, non-fork repositories, plus manually curated and sourced milestones. The cutoff is UTC; the coverage and limitations appear in [Year in numbers](../numbers/) and the [data methodology](https://github.com/bertcafecito/cafecito-2026-rewind/blob/main/docs/DATA_SOURCES.md).

No private GitHub activity, secrets, commit messages, or email addresses are included. Personal stories are subject to Bert's review before publication. The time capsule downloads include the same public content shown in the Lessons journal and Projects timeline; unpublished drafts are never committed.

## The 2026 Barista

The [Barista](../barista/) is a deliberately constrained, read-only archive subject matter expert. It accepts recognized archive questions about public projects, coding statistics, technical lessons, milestones, professional goals and architecture. Local greetings and refusals do not call Gemini. Unsupported wording may be declined even if the underlying topic is relevant.

Google Gemini receives a canonical topic and a small catalog of reviewed technical facts, not raw questions, chat history or personal stories. The model selects fact IDs; the Worker validates the selection and renders its own text and source links. This reduces the risks of disclosure and fabricated responses, but cannot guarantee every selection is relevant or complete. Do not submit private information. Gemini free-tier inputs may be used by Google to improve its products. The archive guide does not browse the web, execute tools, modify data or answer general-purpose questions.

A separate Cloudflare Worker enforces opening hours and usage quotas. The application does not store conversations; it uses temporary keyed visitor identifiers and counters. Exact common suggested questions may be cached. The static archive remains available when live service is closed or unavailable.

## AI assistance

ChatGPT assisted with project planning, implementation, testing, documentation and visual design, including the illustrative coffee workspace image. Project direction and code review are provided by Bert. Bert also approved the following disclosure for the personal stories:

> I used ChatGPT to help organize my own notes, develop drafts, and edit my writing for clarity, structure and grammar. Writing is not my forte, but the experiences, opinions and reflections in this archive are my own. I reviewed and approved the final wording before publication.

## Source and license

The source code is available under the MIT license on [GitHub](https://github.com/bertcafecito/cafecito-2026-rewind). Built with Hugo, HTML, CSS, native JavaScript and Python. The archive remains browsable without JavaScript.
