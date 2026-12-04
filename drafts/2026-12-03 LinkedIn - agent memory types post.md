# LinkedIn post: the four kinds of agent memory (CoALA)

Image: drafts/2026-12-03 LinkedIn - agent memory diagram.png (CoALA Figure 4A, from the lecture slide)
Sources: Michael Ryan, Stanford CS329Z Lecture 7, "How AI Agent Memory Works" (full transcript read);
Sumers, Yao, Narasimhan, Griffiths, "Cognitive Architectures for Language Agents", TMLR 02/2024,
arXiv 2309.02427 (all 32 pages read). No Kartel or job-engine content (IP hold).
Humanizer pass run 2026-12-03. Every sentence checked for endings.

---

Someone asked an AI agent to check their inbox and suggest what to archive and delete. The inbox was so long that the conversation got compacted, the agent lost the instruction to suggest first, and it started deleting emails.

Michael Ryan tells that story at the start of a Stanford CS329Z lecture on agent memory. The lecture leans on CoALA (Cognitive Architectures for Language Agents), a 2024 paper by Sumers, Yao, Narasimhan and Griffiths at Princeton. A language model keeps nothing between calls, so anything an agent remembers has to live in the harness around the model. CoALA splits that memory into four kinds:

1. Working memory holds what the agent needs for the current step: the user's input, its goals, tool results and its own reasoning. The lecture treats it as the context window. The paper defines it a bit more broadly, as a store that persists across model calls, and the harness builds each prompt from a subset of that store.

2. Episodic memory is the record of past experience: earlier conversations, tool calls and full task runs, usually kept as raw logs. Every summary is lossy, so if the agent saved the wrong details, it can still search the originals.

3. Semantic memory is facts about the world and the user. RAG over Wikipedia is semantic memory, and so is ChatGPT remembering that a user's 2-year-old daughter loves jellyfish (OpenAI's own example).

4. Procedural memory is how the agent does things. Part of it sits in the model weights. The rest is code and instruction files, like a SKILL.md that tells an agent how to apply brand colors to a PowerPoint. In the Voyager paper, a Minecraft agent that saved working code to a skill library reached diamond tools; without the library it never got past iron.

In Generative Agents, episodic memory turns into semantic memory. The agents reflect on their logs and store conclusions like "I like to ski now."

The paper also works through a design for a retail shopping assistant. Semantic memory holds the catalog, episodic memory holds each customer's past purchases and chats, procedural memory holds the functions that query both, and working memory tracks the conversation. Then it sets permissions. The agent can write to episodic memory, while semantic and procedural memory stay read-only, so it can't change the inventory or its own code. The paper calls writing to procedural memory the riskiest kind of learning, since it can add bugs or let an agent work around what its designers intended.

On storage, Ryan's advice was to start with plain files and move to a database or knowledge graph only when lookups need to be faster. Skills show why files work well. Only each skill's name and description sit in the context window, and the agent reads the full file when a task needs those instructions.

Lecture: https://www.youtube.com/watch?v=qh5tP6PBZ6U
Paper: https://arxiv.org/abs/2309.02427
