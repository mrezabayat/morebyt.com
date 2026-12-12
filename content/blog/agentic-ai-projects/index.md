---
title: 10 agentic AI projects that teach you the engineering
description: Ten projects for software engineers who want to understand AI agents properly: the loop, tools, sandboxes, evals, tracing and security, built without a framework.
date: 2026-12-12
tags: projects, AI agents, career
---

Most agent tutorials teach you a framework. You install it, wire up three classes and get a demo. Then something breaks and you have no idea why.

An agent is a small program. It is a loop that calls a model, runs the tools the model asks for, and feeds the results back. Everything hard about agents sits around that loop: what the tools are allowed to do, what goes into the context, how you know it works, and what happens when someone attacks it. That part is ordinary software engineering, and it's what employers are hiring for.

So these projects skip the frameworks. Build each piece yourself once. Use any language you like. Each one comes with what it teaches, where to start, and a line you could put on your CV once it's done. Replace the brackets with your real numbers. A number you measured beats any adjective.

If you want classic systems projects instead, see [27 projects every senior engineer should build once](/blog/projects-for-senior-engineers/).

## Read these first

Two small codebases show the whole idea in an evening.

- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent): a coding agent of about 100 lines of Python. Its only tool is bash. Its authors report over 74% on SWE-bench Verified with it. Read it to see how little the loop needs.
- Thorsten Ball's [How to Build an Agent](https://ampcode.com/how-to-build-an-agent): a coding agent in under 400 lines of Go, with three tools: read a file, list files, edit a file.

Then read Anthropic's [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Its main advice: start with the simplest thing that works, and add complexity only when you need it. Often a fixed workflow does the job better than an agent.

## The core

1. **A coding agent from scratch.** Call a model's API directly. Give it tools to read files, edit files and run commands. Loop until it says it's done. You learn how tool calls really work: a JSON schema in, a JSON request out, your code doing the actual work. You also learn how often the model asks for something silly. Start from the two codebases above, then close them and write your own.
   *CV line:* "Built a coding agent from scratch in [language], [N] lines, no framework."

2. **An MCP server without the SDK.** The [Model Context Protocol](https://modelcontextprotocol.io/specification/latest) is how agents connect to tools today. Write a server that speaks JSON-RPC over stdio, exposes two or three tools, and works with a real client. Then add the Streamable HTTP transport. The latest revision (2026-07-28) made the protocol stateless and removed the initial handshake, so read the [changelog](https://modelcontextprotocol.io/specification/latest/changelog) before older tutorials.
   *CV line:* "Implemented an MCP server from the spec, used by [client]."

3. **A sandbox for agent commands.** Your agent runs shell commands written by a model. Stop it from deleting your home folder or sending your keys somewhere. Limit file access to one folder. Send all network traffic through a proxy that only allows listed domains. Anthropic's post on [Claude Code's sandbox](https://www.anthropic.com/engineering/claude-code-sandboxing) explains this exact design with bubblewrap on Linux and Seatbelt on macOS. This is the most systems-heavy project here, and the one fewest candidates can show.
   *CV line:* "Built a sandbox for agent tool calls with filesystem and network isolation."

4. **Context management for long tasks.** Make your agent run for an hour without forgetting the goal. Add compaction: summarise the conversation when it gets close to the limit. Add a notes file the agent writes and rereads. Hand big searches to a sub-agent with its own context. Anthropic's [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) covers all three.
   *CV line:* "Extended agent task length from [X] to [Y] steps with compaction and persistent notes."

## Proving it works

5. **An eval harness.** This is the project that matters most. Take 50 tasks from [SWE-bench Verified](https://www.swebench.com/) and run your agent on each one in a fresh container. Record pass or fail, tokens, cost and time. Then change one thing, such as a tool description or the system prompt, and run it again. Without this, every change you make is a guess. [Terminal-Bench](https://www.tbench.ai/) is a good second set, with harder tasks in a real terminal.
   *CV line:* "Built an eval harness; raised my agent from [X] to [Y] of 50 SWE-bench Verified tasks at [Z] cost per task."

6. **Tracing.** Record every model call and every tool call as a span, with timings, tokens and cost. Use the [OpenTelemetry GenAI conventions](https://github.com/open-telemetry/semantic-conventions-genai) so any tracing backend can read it. Then use the traces to find the step that costs the most, and fix it.
   *CV line:* "Instrumented an agent with OpenTelemetry; cut cost per task by [X]% using the traces."

7. **A simulated user test.** Build a support agent with a written policy, such as "refunds only within 30 days". Test it against a second model playing a difficult customer. Count how often the agent breaks the policy. [τ²-bench](https://github.com/sierra-research/tau2-bench) does exactly this for airline, retail, telecom and banking, and its code shows how to build the simulator.
   *CV line:* "Measured policy violations of a support agent against [N] simulated conversations."

## Making it safe

8. **Attack your own agent.** Give it the three things Simon Willison calls the [lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/): private data, untrusted content and a way to send data out. Then hide instructions in a web page or an issue and get it to leak a secret. Once it does, add defences and measure how many attacks still get through. Prompt injection is number one on the [OWASP Top 10 for LLM applications](https://genai.owasp.org/llm-top-10/), and OWASP has a separate [list for agentic applications](https://genai.owasp.org/top-10-for-agentic-applications-2026/).
   *CV line:* "Red-teamed an agent with [N] prompt-injection attacks; blocked [X]% after adding [defence]."

## Going further

9. **Orchestrator and workers.** One agent splits a task and hands the parts to other agents, then merges the results. Build it only after project 5. Run the same tasks with one agent and with several, and compare quality and cost. Often the single agent wins. That is a fine result if you have the numbers to show it.
   *CV line:* "Compared single-agent and multi-agent designs on [N] tasks: [result]."

10. **An agent people actually use.** Take everything above and ship one small tool. A pull request reviewer that runs in CI on your own repos is a good choice. It has real users (you, at least), real failures and a clear measure: how many of its comments were worth reading. Keep a log of what went wrong.
    *CV line:* "Built and ran a code review agent in CI on [N] pull requests; [X]% of comments acted on."

## Where to start

Do 1, then 5, in that order. The loop is a weekend. The eval harness turns everything after it from guessing into engineering.

Put each project on GitHub with a README that shows the numbers: the task set, the score before and after, and the cost per task.
