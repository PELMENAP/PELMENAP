<div align="center">

<img src="assets/hero.svg" width="100%" alt="PELMENAP. Unity, .NET, TypeScript: worlds, engines, tools. A ravine with stone walls where colonies of creatures wander on their own.">

</div>

<br>

Three public projects in progress: an artificial-life sandbox where humans and AI share one set of rules, a book engine that keeps its reading log on the reader's device, and an educational SIEM that runs on one PC. I like systems that can surprise their author, and software that does not promise what it cannot deliver.

## Projects

<a href="https://github.com/PELMENAP/TheRavine"><img src="assets/card-ravine.svg" width="100%" alt="The Ravine: an open-source artificial-life sandbox in Unity 6 where humans and AI agents live in one world under the same rules."></a>

<a href="https://github.com/PELMENAP/Gamified-book-engine"><img src="assets/card-book.svg" width="49%" alt="Gamified Book Engine: one plain-text source builds a PWA, mobile apps, EPUB and print. The book notices how it is read and keeps that on the reader's device."></a>
<a href="https://github.com/PELMENAP/LocalSIEM"><img src="assets/card-siem.svg" width="49%" alt="LocalSIEM: an educational SIEM on ASP.NET Core, PostgreSQL and React that runs on a single PC."></a>

| Project | State |
|---|---|
| [The Ravine](https://github.com/PELMENAP/TheRavine) | in development; one neural brain per colony; an observation and action API for external AI agents is planned, not available yet; [home page](https://pelmenap.github.io/TheRavine/) |
| [Gamified Book Engine](https://github.com/PELMENAP/Gamified-book-engine) | stage 0: data schemas, encrypted pack format, device probe; device measurements pending |
| [LocalSIEM](https://github.com/PELMENAP/LocalSIEM) | full loop from event to incident: Detection Engine, SignalR hub for live alerts, Windows event collector |

## Philosophy

> *"The Ravine is a place where nobody is in charge, and the world lives even when nobody is looking at it."*

> *"The book reads the reader back, but it keeps the secret on the reader's own device."*

The same rules show up in everything I make:

1. **Do not script what can emerge by itself.** Behaviour comes from adaptation and learning, not from roles written in advance.
2. **Do not single anyone out.** The player is one creature among others; every rule applies equally to everyone, host included.
3. **Rules are data.** Constants live in one place and can be changed, by me or by the world.
4. **Performance is a condition of freedom.** Many living creatures are only possible with cheap simulation. Image over volume.
5. **Do not interrupt what matters.** In a book, that is reading. A mechanic that tires the reader is cut.
6. **The author writes every word.** The engine arranges text and never invents it.
7. **Private data stays with its owner.** No analytics, no tracking, no required server.
8. **Do not promise protection that does not exist.** Encryption keeps files closed until display, and the book says so.

Full texts: [The Ravine](https://github.com/PELMENAP/TheRavine/blob/main/PHILOSOPHY.md), [Gamified Book Engine](https://github.com/PELMENAP/Gamified-book-engine/blob/main/PHILOSOPHY.md)

## Stack

<img src="assets/stack.svg" width="100%" alt="World: Unity 6, C#, URP, Netcode, Burst, Jobs, UniTask, R3, MemoryPack, LSTM, online RL, Wave Function Collapse, local LLM. Backend: .NET 10, ASP.NET Core, EF Core, PostgreSQL, SignalR, Docker, Testcontainers. Web: TypeScript, React, Vite, Tailwind, PWA, Capacitor, Node.js, pnpm. Tooling: Python, Typst, EPUB, Git, Markdown.">

<details>
<summary><b>More repositories</b></summary>
<br>

- [Algorithms-Library](https://github.com/PELMENAP/Algorithms-Library): *«Пусть алгоритм работает долго — ALGO!»*
- [Summer-Practice](https://github.com/PELMENAP/Summer-Practice), [Gentelmens-Bank](https://github.com/PELMENAP/Gentelmens-Bank), [web](https://github.com/PELMENAP/web): smaller side projects
- [OSACN-labs](https://github.com/PELMENAP/OSACN-labs), [ABC-labs](https://github.com/PELMENAP/ABC-labs), [bfu_ads_labs](https://github.com/PELMENAP/bfu_ads_labs): course labs, including algorithms and data structures

</details>

<!--
Add your own contact links here, for example:

- Contact: ...
- Ask me about: artificial life, game architecture, ...
-->

<br>

<div align="center"><sub>The only things that move are alive: creatures in the world and the signal in the pipeline. Motion stops for visitors who prefer reduced motion. No external services, nothing tracks you. Source: <a href="tools/build_assets.py"><code>tools/build_assets.py</code></a></sub></div>
