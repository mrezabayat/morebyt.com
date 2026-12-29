---
title: "260 things to learn in 2027: my list, one a day"
description: My learning list for 2027: 12 themes, 52 weekly questions and 260 small daily topics in C++, systems, security, data and AI agents, with what to read for each.
date: 2026-12-29
tags: learning, systems programming, AI agents, career
---

I'm a software engineer, and an AI agent now writes a lot of the code I'd have typed myself. So the useful question has moved. It's less often "how do I write this?" and more often "is this right, and what should I have asked for?" I can only answer that about things I understand.

This is my plan for understanding more of them. Every working day in 2027 I learn one small thing and write a post about what I learned. When a post is up, its topic below becomes a link to it, so this page is both my plan and my index. You're welcome to follow along, or take the list and change it.

## How the list works

- **Each month has a theme.**
- **Each week has one question.** The five topics under it are pieces of the answer, so nothing is learned alone.
- **Each day has one topic,** small enough for a first look in 30 to 45 minutes. Weekends are for catching up.
- **From February, one week a month is about AI:** how agents and models work, and how to direct them. It's the last week of the month, except in December.
- **Every week ends with a question to ask when reviewing code,** whoever or whatever wrote it. By December they add up to my review checklist.

## How I spend a day on one topic

1. **Guess first (2 minutes).** I write down how I think it works. Being wrong here is what makes the answer stick.
2. **Get it explained (10 minutes).** I ask an AI to teach me, then to ask me questions until it finds something I can't explain.
3. **Check a real source (10 minutes).** I read the part of the week's reading that covers the topic. AI explanations are fluent even when they're wrong, so nothing goes in a post until I've seen it in a source or in my own terminal.
4. **Try it (10 minutes).** The smallest program or command that shows the thing happening. Then I break it.
5. **Write it (10 minutes).** The question, the answer in my own words, the example, and what surprised me.

This is the prompt I start with:

> Teach me [topic]. I'm a C++ engineer. First ask what I already think it is and correct me. Then explain it with one small example I can run. Then ask me three questions, one at a time, about what would break and why. Say so when you're not sure, and tell me what to look up to check you.

If a topic needs two days, it gets two days, and something else in that week gets dropped. I'd rather finish the year with 150 things I understand than 260 I've seen.

## January: C++ objects and memory

AI writes C++ that compiles. Whether it frees the right thing at the right time is still my job to check.

### Week 1, 4 January: Where objects live

*When I write `new`, what actually happens, and when does the object die?*

1. **Stack frames**: what a function call puts on the stack, and why returning a pointer to a local is a bug.
2. **The heap and `new`**: the two steps hidden in one keyword: get memory, then construct.
3. **Object lifetime**: when an object starts and stops existing, separately from its memory.
4. **Alignment and padding**: why reordering a struct's members can make it smaller.
5. **RAII**: tying a resource to a scope so cleanup can't be forgotten.

**Read:** [Object lifetime](https://en.cppreference.com/w/cpp/language/lifetime) and [RAII](https://en.cppreference.com/w/cpp/language/raii) on cppreference.

**Ask when reviewing:** For every resource, can I point at the line that releases it, including when an exception is thrown?

### Week 2, 11 January: Copy and move

*When does C++ copy my object, and how would I notice?*

6. **Lvalues and rvalues**: what the words mean and why the compiler cares.
7. **Copy constructor and copy assignment**: what the compiler writes for me, and when it's wrong.
8. **`std::move`**: a cast that moves nothing by itself.
9. **Copy elision**: the copies that never happen.
10. **Rule of zero, rule of five**: when to write none of them and when to write all.

**Read:** [Value categories](https://en.cppreference.com/w/cpp/language/value_category) and [the rule of three/five/zero](https://en.cppreference.com/w/cpp/language/rule_of_three).

**Ask when reviewing:** Is there a copy in a hot loop, or a class with a destructor and no thought about copying?

### Week 3, 18 January: Who owns it

*How can I tell from a function signature who has to clean up?*

11. **`unique_ptr`**: one owner, and what it costs compared with a raw pointer.
12. **`shared_ptr`**: the control block, the atomic counter and the bill.
13. **`weak_ptr`**: how two objects keep each other alive forever, and the fix.
14. **`string_view` and `span`**: fast views that dangle easily.
15. **Iterator invalidation**: what `push_back` does to the pointers I already hold.

**Read:** the resource management section of the [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-resource).

**Ask when reviewing:** Why is this a `shared_ptr`? If nobody can say, nobody decided who owns it.

### Week 4, 25 January: Undefined behaviour

*Why does the wrong program sometimes print the right answer?*

16. **What undefined behaviour allows**: how the optimiser uses a promise I didn't know I made.
17. **Signed integer overflow**: the overflow check the compiler is allowed to delete.
18. **Strict aliasing**: reading a `float` as an `int`, wrongly and correctly.
19. **Uninitialised reads**: why the bug disappears in the debugger.
20. **ASan and UBSan**: breaking code on purpose and reading the report.

**Read:** [What every C programmer should know about undefined behavior](https://blog.llvm.org/2011/05/what-every-c-programmer-should-know.html) and the [AddressSanitizer wiki](https://github.com/google/sanitizers/wiki/AddressSanitizer).

**Ask when reviewing:** Did the tests run with sanitizers on? "It passed" means much less without them.

## February: From source code to a running program

Build errors, strange crashes and "it works on my machine" live here, and an agent guesses at them badly when I can't steer it.

### Week 5, 1 February: Compiling and linking

*What does each step of the build actually produce?*

21. **Translation units**: what `#include` really does.
22. **Object files and symbols**: reading one with `nm` and `objdump`.
23. **Static linking**: how separate files become one program, and what "undefined reference" means.
24. **The one definition rule**: and what `inline` really means today.
25. **Name mangling and ABI**: why two compilers may not agree.

**Read:** Ian Lance Taylor's [series on linkers](https://www.airs.com/blog/archives/38).

**Ask when reviewing:** Did the agent fix the cause of the linker error, or move code around until it went away?

### Week 6, 8 February: Before `main`

*What runs before my first line does?*

26. **The ELF file**: the parts of a Linux program on disk.
27. **The dynamic linker**: who finds the shared libraries.
28. **PLT and GOT**: how a call reaches a function whose address isn't known yet.
29. **Static initialisation**: the order problem between files.
30. **From power button to kernel**: firmware, bootloader and the first kernel code.

**Read:** the [ELF](https://man7.org/linux/man-pages/man5/elf.5.html) and [ld.so](https://man7.org/linux/man-pages/man8/ld.so.8.html) manual pages.

**Ask when reviewing:** Does a global object depend on another global in a different file?

### Week 7, 15 February: Reading assembly

*Can I tell what the compiler did with my code?*

31. **Registers and the common instructions**: the small set that covers most code.
32. **Calling conventions**: where arguments and return values go.
33. **Loops and branches**: recognising an `if` and a `for` in assembly.
34. **What `-O2` changes**: the same function before and after.
35. **Inlining**: why small functions are often free.

**Read:** [Compiler Explorer](https://godbolt.org) with the [x86 instruction reference](https://www.felixcloutier.com/x86/) open next to it.

**Ask when reviewing:** Is this "optimisation" different in the compiled output, or only harder to read?

### Week 8, 22 February: AI: the agent loop

*What is a coding agent, once I take the magic away?*

36. **Tokens**: what the model really reads, and why it matters for cost.
37. **Tool calling**: a JSON request that my own code has to carry out.
38. **The loop**: call the model, run the tool, feed the result back.
39. **The context window**: what fits, and what gets lost.
40. **A small agent of my own**: read a file, edit a file, run a command.

**Read:** [How to build an agent](https://ampcode.com/how-to-build-an-agent) and [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents).

**Ask when reviewing:** When my agent goes wrong, was it the instructions, the context, or a tool that gave it a poor answer?

## March: Knowing that code works

This is the month that helps most with AI. If I can't check the result, more code only means more risk.

### Week 9, 1 March: Tests worth having

*Would this test fail if the code were wrong?*

41. **Testing behaviour**: and why tests tied to the implementation get in the way.
42. **Edge cases**: empty, one, many, huge, negative, twice.
43. **Fakes, stubs and mocks**: and how too many mocks end up testing nothing.
44. **Integration tests**: the bugs that only live between the parts.
45. **Coverage**: what 90% does and doesn't tell me.

**Read:** the [unit testing chapter](https://abseil.io/resources/swe-book/html/ch12.html) of *Software Engineering at Google*.

**Ask when reviewing:** If I break the code on purpose, does one of the agent's tests go red?

### Week 10, 8 March: Finding what I didn't think of

*How do I test cases I can't imagine?*

46. **Property-based testing**: stating a rule and letting the machine look for a counterexample.
47. **Fuzzing**: running libFuzzer on a small parser.
48. **Mutation testing**: testing the tests.
49. **Flaky tests**: where they come from and why rerunning isn't a fix.
50. **Static analysis**: what clang-tidy catches without running anything.

**Read:** [What is property-based testing?](https://hypothesis.works/articles/what-is-property-based-testing/) and the [libFuzzer docs](https://llvm.org/docs/LibFuzzer.html).

**Ask when reviewing:** Did the agent weaken or delete a test to get to green?

### Week 11, 15 March: Debugging

*How do I find the cause without guessing?*

51. **Breakpoints and watchpoints**: asking gdb who changed this variable.
52. **Core dumps**: examining a program after it died.
53. **`strace`**: watching a program talk to the kernel.
54. **`git bisect`**: finding the commit that broke it in a few steps.
55. **How a debugger works**: the one-byte trick behind a breakpoint.

**Read:** [How debuggers work](https://eli.thegreenplace.net/2011/01/27/how-debuggers-work-part-2-breakpoints) and the [`git bisect` docs](https://git-scm.com/docs/git-bisect).

**Ask when reviewing:** Can the agent show me the cause, or only a change after which the symptom stopped?

### Week 12, 22 March: Reviewing code I didn't write

*How do I review a big change without just skimming it?*

56. **Reading order**: where to start in a diff.
57. **Needless abstraction**: layers that are there for a future that won't come.
58. **Error paths**: reviewing what happens when things fail.
59. **Duplicated logic**: the helper that already existed.
60. **Safe refactoring**: small steps with the behaviour pinned down.

**Read:** Google's [guide for reviewers](https://google.github.io/eng-practices/review/reviewer/) and the [code review chapter](https://abseil.io/resources/swe-book/html/ch09.html).

**Ask when reviewing:** Could I explain this change to a colleague without opening it again?

### Week 13, 29 March: AI: evals

*How do I know a new prompt or model is better, and not just different?*

61. **What an eval is**: a task, a run and a grade.
62. **Building a task set**: taking real cases from my own work.
63. **Grading with code**: versus grading with another model.
64. **Noise**: why one good run proves nothing.
65. **A tiny eval of my own**: ten tasks, two prompts, one table.

**Read:** [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).

**Ask when reviewing:** Am I judging this setup on a measured set of tasks or on the last answer I liked?

## April: Concurrency

Generated threading code often looks right and passes its tests. These bugs show up later, on someone else's machine.

### Week 14, 5 April: Processes and threads

*What does the computer do when two things run "at once"?*

66. **Process and thread**: what is shared and what isn't.
67. **Context switches**: what gets saved, and what it costs.
68. **The scheduler**: who runs next, and why.
69. **What a thread costs**: its stack, its creation, and why thousands hurt.
70. **Interrupts and timers**: how the kernel takes the CPU back.

**Read:** the virtualisation and concurrency parts of [*Operating Systems: Three Easy Pieces*](https://pages.cs.wisc.edu/~remzi/OSTEP/).

**Ask when reviewing:** Does this need threads at all?

### Week 15, 12 April: Locks

*Why does adding a lock sometimes make things worse?*

71. **Data race and race condition**: two different bugs with similar names.
72. **Mutexes**: what they protect: data, not code.
73. **Futexes**: how a lock avoids the kernel when nobody is waiting.
74. **Deadlock**: and why lock order fixes it.
75. **Condition variables**: and why they wake up for no reason.

**Read:** the lock chapters of [*Three Easy Pieces*](https://pages.cs.wisc.edu/~remzi/OSTEP/) and [futex(7)](https://man7.org/linux/man-pages/man7/futex.7.html).

**Ask when reviewing:** For each piece of shared data, which lock protects it, and is that written down?

### Week 16, 19 April: Atomics

*Why can another thread see my writes in a different order?*

76. **Atomic operations**: what they promise and what they don't.
77. **Acquire and release**: handing data from one thread to another.
78. **False sharing**: two variables, one cache line, slow code.
79. **ThreadSanitizer**: finding a race I planted.
80. **A bounded queue**: putting the month together.

**Read:** [Acquire and release semantics](https://preshing.com/20120913/acquire-and-release-semantics/) and the [ThreadSanitizer manual](https://github.com/google/sanitizers/wiki/ThreadSanitizerCppManual).

**Ask when reviewing:** If I see `memory_order_relaxed`, is there a reason next to it that I can follow?

### Week 17, 26 April: AI: tools and MCP

*How do I give an agent a tool it uses well?*

81. **Describing a tool**: names, schemas and the text the model reads.
82. **Error messages for a model**: telling it what to try next.
83. **What MCP is**: hosts, clients and servers.
84. **A small MCP server**: one useful tool from my own work.
85. **How many tools**: why adding more can make an agent worse.

**Read:** [Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) and the [MCP specification](https://modelcontextprotocol.io/specification/latest).

**Ask when reviewing:** If the agent keeps misusing a tool, have I read the description the way a stranger would?

## May: Virtual memory and security

The first half explains what a pointer really is. The second half is about code that works perfectly for the user and also for the attacker.

### Week 18, 3 May: What a pointer points to

*Is that address real?*

86. **Page tables**: turning my address into a real one.
87. **The TLB**: the cache that makes this bearable.
88. **Page faults**: measuring the first touch of new memory.
89. **`mmap`**: a file that looks like an array.
90. **Copy-on-write**: how `fork` copies a process without copying it.

**Read:** the paging chapters of [*Three Easy Pieces*](https://pages.cs.wisc.edu/~remzi/OSTEP/) and [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html).

**Ask when reviewing:** Is memory allocated and touched once, or again and again inside the loop?

### Week 19, 10 May: When memory runs out

*Why does the system say I'm using far more memory than I am?*

91. **Virtual size and resident size**: reading memory numbers correctly.
92. **`/proc/self/maps`**: a map of my own process.
93. **The page cache**: why the second read is fast.
94. **Swap and the OOM killer**: who gets killed, and why.
95. **Huge pages**: when bigger is faster.

**Read:** the kernel's [memory management concepts](https://www.kernel.org/doc/html/latest/admin-guide/mm/concepts.html).

**Ask when reviewing:** What happens to this code when the input is a hundred times bigger?

### Week 20, 17 May: Memory attacks

*How does a small mistake become a break-in?*

96. **Buffer overflow**: overwriting a return address in a test program.
97. **Use-after-free**: when someone else moves into the freed memory.
98. **Stack canaries and non-executable memory**: the first two defences.
99. **ASLR**: why addresses change on every run.
100. **Return-oriented programming**: how attackers got around all that.

**Read:** [Smashing the stack for fun and profit](https://phrack.org/issues/49/14), then the defences that came after it.

**Ask when reviewing:** Does any length or index come from outside, and where is it checked?

### Week 21, 24 May: Application security

*What does working but insecure code look like?*

101. **Injection**: SQL and shell commands built from strings.
102. **Authentication and authorisation**: who you are, and what you may do.
103. **Password storage**: why a fast hash is the wrong hash.
104. **Secrets**: keeping keys out of code, logs and prompts.
105. **Dependencies**: what I'm trusting when I add a package.

**Read:** the [OWASP Top 10](https://owasp.org/www-project-top-ten/) and the matching [cheat sheets](https://cheatsheetseries.owasp.org/).

**Ask when reviewing:** Does the server check permission on this request, or does it trust the button being hidden?

### Week 22, 31 May: AI: prompt injection

*What if the web page my agent reads is talking to my agent?*

106. **Direct and indirect injection**: who is giving the orders.
107. **The lethal trifecta**: private data, untrusted content, a way out.
108. **Invented packages**: installing a name the model made up.
109. **Least privilege for agents**: giving it only what this task needs.
110. **Attacking my own agent**: and writing down what got through.

**Read:** [The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) and the [OWASP Top 10 for LLM applications](https://genai.owasp.org/llm-top-10/).

**Ask when reviewing:** What's the worst thing this agent could do with the access it has right now?

## June: Linux underneath

Containers, shells and agent sandboxes are all built from the same few kernel features.

### Week 23, 7 June: System calls

*How does my program ask the kernel for anything?*

111. **What a system call is**: crossing the line, and what it costs.
112. **`fork`**: one call that returns twice.
113. **`exec`**: becoming a different program.
114. **File descriptors**: the small numbers behind files, sockets and pipes.
115. **Pipes and redirection**: building `ls | wc` by hand.

**Read:** [syscalls(2)](https://man7.org/linux/man-pages/man2/syscalls.2.html) and the process chapters of [*Three Easy Pieces*](https://pages.cs.wisc.edu/~remzi/OSTEP/).

**Ask when reviewing:** Is every return value checked, and every descriptor closed?

### Week 24, 14 June: Signals and files

*If `write` succeeded, is my data safe?*

116. **Signals**: and how little is allowed inside a handler.
117. **Zombies**: processes nobody waited for.
118. **Inodes**: what a file is once you take its name away.
119. **`fsync`**: the difference between written and saved.
120. **Journaling**: how a filesystem survives a power cut.

**Read:** [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html) and Dan Luu's [Files are hard](https://danluu.com/file-consistency/).

**Ask when reviewing:** If the power goes at this line, what does the user find afterwards?

### Week 25, 21 June: What a container is

*What is Docker actually doing?*

121. **Namespaces**: giving a process its own view of the system.
122. **Control groups**: limiting CPU and memory.
123. **Capabilities**: root, cut into pieces.
124. **Seccomp**: choosing which system calls are allowed.
125. **A container by hand**: a few commands, no Docker.

**Read:** [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html) and [cgroups(7)](https://man7.org/linux/man-pages/man7/cgroups.7.html).

**Ask when reviewing:** Does this container run as root because it has to, or because nobody asked?

### Week 26, 28 June: AI: sandboxing an agent

*How do I let an agent run commands without worrying?*

126. **A threat model**: what I'm afraid of, written down.
127. **Limiting files**: one folder and nothing else.
128. **Limiting the network**: an allowlist and a proxy.
129. **Worktrees**: giving each agent its own copy of the repo.
130. **Approvals**: which actions should always wait for me.

**Read:** [Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing).

**Ask when reviewing:** Am I approving commands because I read them, or because I'm tired of the question?

## July: Performance

"I made it faster" is a claim. This month is about asking for the number.

### Week 27, 5 July: What the CPU likes

*Why can the same loop run several times slower?*

131. **Cache lines**: the CPU never reads one byte.
132. **Locality**: rows first, columns first.
133. **Arrays of structs, structs of arrays**: laying data out for how it's used.
134. **Branch prediction**: sorted data and the famous surprise.
135. **SIMD**: one instruction, many numbers.

**Read:** [What every programmer should know about memory](https://people.freebsd.org/~lstewart/articles/cpumemory.pdf), the cache sections.

**Ask when reviewing:** Does the data layout fit the loop that uses it most?

### Week 28, 12 July: Allocators

*Where does `malloc` get its memory?*

136. **What `malloc` does**: and why it isn't one system call per call.
137. **Free lists**: a tiny allocator of my own.
138. **Fragmentation**: plenty free, nothing usable.
139. **Arenas**: freeing everything at once.
140. **`std::pmr`**: changing the allocator without changing the container.

**Read:** glibc's [malloc internals](https://sourceware.org/glibc/wiki/MallocInternals).

**Ask when reviewing:** How many allocations happen per request, and has anyone counted?

### Week 29, 19 July: Measuring

*How do I measure without fooling myself?*

141. **Microbenchmarks**: and how the compiler deletes them.
142. **`perf`**: where the time goes.
143. **Flame graphs**: reading one properly.
144. **Percentiles**: why the average hides the pain.
145. **Amdahl's law**: when making a part faster doesn't matter.

**Read:** Brendan Gregg on [perf](https://www.brendangregg.com/perf.html) and [flame graphs](https://www.brendangregg.com/flamegraphs.html), plus the [Google Benchmark guide](https://github.com/google/benchmark/blob/main/docs/user_guide.md).

**Ask when reviewing:** Where's the before and after, on the same machine, with a realistic input?

### Week 30, 26 July: AI: how the model works

*What happens between my prompt and the next word?*

146. **Embeddings**: words as positions.
147. **Attention**: how each token looks at the others.
148. **The transformer block**: the piece that gets repeated.
149. **Sampling**: temperature, and why the same prompt gives different answers.
150. **Training**: loss and gradient descent, in one small example.

**Read:** [The illustrated transformer](https://jalammar.github.io/illustrated-transformer/) and [nanoGPT](https://github.com/karpathy/nanoGPT).

**Ask when reviewing:** Is the model giving me something it can know, or something that only sounds likely?

## August: Languages and compilers

A compiler is a good place to practise design: clear stages, clear data between them.

### Week 31, 2 August: From text to a tree

*How does a computer read code?*

151. **A lexer**: turning characters into tokens.
152. **Grammars**: writing the rules down.
153. **Recursive descent**: one function per rule.
154. **Operator precedence**: why `2 + 3 * 4` is 14.
155. **The syntax tree**: choosing the types that hold it.

**Read:** [*Crafting Interpreters*](https://craftinginterpreters.com/contents.html), the scanning and parsing chapters.

**Ask when reviewing:** Is this parser doing something a regular expression can't, or the other way round?

### Week 32, 9 August: Giving code a meaning

*How does the compiler know I made a mistake?*

156. **Scopes and symbol tables**: which `x` do I mean?
157. **Type checking**: rejecting nonsense early.
158. **Type inference**: what `auto` works out.
159. **A tree-walking interpreter**: the simplest thing that runs.
160. **Closures**: where a captured variable lives.

**Read:** [*Crafting Interpreters*](https://craftinginterpreters.com/contents.html), from evaluating expressions to resolving and binding.

**Ask when reviewing:** Could a stronger type have made this bug impossible to write?

### Week 33, 16 August: Making it fast

*How does a tree become machine code?*

161. **Bytecode and a small VM**: a CPU made of a `switch`.
162. **Intermediate representation**: and what SSA is for.
163. **Optimisation passes**: constant folding and dead code.
164. **Register allocation**: too many values, too few registers.
165. **JIT compilation**: compiling while running.

**Read:** the [LLVM tutorial](https://llvm.org/docs/tutorial/).

**Ask when reviewing:** Is this hand optimisation something the compiler already does?

### Week 34, 23 August: Runtimes

*What is my language doing behind my back?*

166. **Reference counting**: and its cycles.
167. **Mark and sweep**: finding garbage by finding everything else.
168. **Generational collection**: most objects die young.
169. **Exceptions**: what unwinding does and costs.
170. **Coroutines**: a function that can pause.

**Read:** the garbage collection chapter of [*Crafting Interpreters*](https://craftinginterpreters.com/garbage-collection.html).

**Ask when reviewing:** Which hidden costs does this code have in the language it's written in?

### Week 35, 30 August: AI: giving it the right context

*Why does the same agent do well in one repo and badly in another?*

171. **Instruction files**: what belongs in AGENTS.md and what doesn't.
172. **Search or embeddings**: two ways to find the right file.
173. **Chunking and reranking**: what RAG does before the model sees anything.
174. **Compaction**: what a summary loses on a long task.
175. **A repo that's easy for agents**: one command to build, one to test.

**Read:** [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval) and [agents.md](https://agents.md/).

**Ask when reviewing:** What did the agent not know that I assumed it knew?

## September: Networks

Generated network code tends to assume the network works. It's worth knowing all the ways it doesn't.

### Week 36, 6 September: Moving bytes

*How do lost packets become a reliable stream?*

176. **IP and routing**: how a packet finds its way.
177. **The TCP handshake**: three messages before any data.
178. **Retransmission and flow control**: noticing loss, and not flooding the receiver.
179. **Congestion control**: being polite to everyone else.
180. **UDP**: when nothing is better.

**Read:** the TCP and UDP chapters of [*High Performance Browser Networking*](https://hpbn.co/).

**Ask when reviewing:** Does the code treat a `read` as a whole message? TCP doesn't promise that.

### Week 37, 13 September: From a name to a page

*What happens after I press Enter?*

181. **DNS**: who knows the address, and for how long.
182. **The TLS handshake**: agreeing on a secret in public.
183. **Certificates**: why my browser trusts a stranger.
184. **HTTP/1.1 and HTTP/2**: one request at a time, or many.
185. **HTTP/3 and QUIC**: leaving TCP behind.

**Read:** [The illustrated TLS 1.3 connection](https://tls13.xargs.org/) and the HTTP chapters of [*High Performance Browser Networking*](https://hpbn.co/).

**Ask when reviewing:** Has anyone turned off certificate checks "just to make it work"?

### Week 38, 20 September: Many clients at once

*How does one server handle ten thousand connections?*

186. **Sockets**: a small echo server.
187. **Blocking and non-blocking I/O**: waiting, or asking again later.
188. **`epoll`**: being told who's ready.
189. **`io_uring`**: sharing a queue with the kernel.
190. **Backpressure**: what to do when the client is slow.

**Read:** [Beej's guide to network programming](https://beej.us/guide/bgnet/) and [epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html).

**Ask when reviewing:** Is there a limit on every queue, buffer and connection count?

### Week 39, 27 September: AI: agents in production

*What changes when other people depend on the agent?*

191. **Structured output**: and checking it anyway.
192. **Streaming**: making a slow answer feel fast.
193. **Prompt caching**: paying less for the part that repeats.
194. **Tracing an agent**: every model call and tool call, with its cost.
195. **Failure**: what the user sees when the model is wrong or down.

**Read:** [OpenTelemetry on traces](https://opentelemetry.io/docs/concepts/signals/traces/) and the prompt caching docs of the model I use.

**Ask when reviewing:** If a user reports a bad answer, can I see exactly what the model saw?

## October: Data

Bad code can be redeployed. Bad data stays.

### Week 40, 4 October: How a database stores things

*Where does a row go when I insert it?*

196. **Pages and the buffer pool**: a database thinks in blocks.
197. **B-trees**: why a lookup needs only a few reads.
198. **LSM trees**: making writes cheap and paying later.
199. **The write-ahead log**: how it survives a crash.
200. **Indexes**: what they speed up and what they slow down.

**Read:** [Use the index, Luke](https://use-the-index-luke.com/) and PostgreSQL on [write-ahead logging](https://www.postgresql.org/docs/current/wal-intro.html).

**Ask when reviewing:** Which index does this new query use?

### Week 41, 11 October: Transactions

*What can go wrong when two users click at once?*

201. **ACID**: four promises, in plain words.
202. **Isolation levels**: and the strange results each one allows.
203. **MVCC**: readers and writers not waiting for each other.
204. **Locks and deadlocks**: in the database this time.
205. **Safe migrations**: changing a table while people use it.

**Read:** PostgreSQL on [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

**Ask when reviewing:** Is there a read, a decision and a write that should be one transaction?

### Week 42, 18 October: Queries

*Why is this query slow only in production?*

206. **The query planner**: reading `EXPLAIN`.
207. **Join algorithms**: nested loop, hash, merge.
208. **The N+1 problem**: a hundred queries hidden in a loop.
209. **Connection pools**: why opening a connection is expensive.
210. **Column stores**: why analytics databases look different.

**Read:** PostgreSQL on [using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html).

**Ask when reviewing:** How many queries does this page run, and does it grow with the data?

### Week 43, 25 October: AI: making models fast

*Where does the time go when a model answers?*

211. **Prefill and decode**: two phases with different limits.
212. **The KV cache**: remembering instead of recomputing.
213. **Batching**: sharing one GPU between many users.
214. **Quantisation**: smaller numbers, and what they cost in quality.
215. **Running a model locally**: llama.cpp, with measured numbers.

**Read:** [llama.cpp](https://github.com/ggml-org/llama.cpp) and the [vLLM paper](https://arxiv.org/abs/2309.06180).

**Ask when reviewing:** Does this task need the biggest model, and have I measured a smaller one?

## November: Systems that fail in parts

On one machine, things work or they don't. Across several, they also half work.

### Week 44, 1 November: Expecting failure

*What should happen when the other side doesn't answer?*

216. **Timeouts**: choosing a number on purpose.
217. **Retries, backoff and jitter**: helping without making it worse.
218. **Idempotency**: making it safe to do twice.
219. **Circuit breakers**: knowing when to stop asking.
220. **Rate limiting**: protecting a service from its friends.

**Read:** Amazon on [timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/).

**Ask when reviewing:** Is it safe to retry this call, or could we charge someone twice?

### Week 45, 8 November: Data in many places

*Which copy is right?*

221. **Replication**: leaders, followers and lag.
222. **Partitioning**: splitting data, and the hot key.
223. **Consistency models**: what a reader is allowed to see.
224. **The CAP theorem**: what it says and what it doesn't.
225. **Caching**: and the hard part, throwing things away.

**Read:** [Jepsen's map of consistency models](https://jepsen.io/consistency).

**Ask when reviewing:** How old can this cached value be, and who decided that was fine?

### Week 46, 15 November: Agreeing

*How do machines agree when any of them can disappear?*

226. **Clocks**: why timestamps can't order events across machines.
227. **Leader election**: choosing one, and only one.
228. **Raft**: replicating a log, step by step.
229. **Distributed locks**: and why they need a fencing token.
230. **Sagas and the outbox**: when one transaction can't cover it all.

**Read:** the [Raft site](https://raft.github.io/) and Martin Kleppmann on [distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html).

**Ask when reviewing:** Is this using wall-clock time to decide who wins?

### Week 47, 22 November: Running it

*How do I find out before my users tell me?*

231. **Logs, metrics and traces**: which one answers which question.
232. **Service level objectives**: how good is good enough.
233. **Message queues**: at most once, at least once, and the myth of exactly once.
234. **Rollouts and rollbacks**: making a mistake cheap.
235. **Postmortems**: learning from it without blaming anyone.

**Read:** Google's [*Site Reliability Engineering*](https://sre.google/sre-book/table-of-contents/), the monitoring, SLO and postmortem chapters.

**Ask when reviewing:** When this breaks at night, what will the logs tell me?

### Week 48, 29 November: AI: more than one agent

*When do several agents beat one?*

236. **Splitting work**: tasks that are truly independent.
237. **Orchestrator and workers**: and what gets lost between them.
238. **A separate reviewer**: why the author shouldn't grade its own work.
239. **Parallel changes**: merging what three agents did.
240. **One agent or many**: the same tasks both ways, with cost and quality.

**Read:** [How Anthropic built its multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system).

**Ask when reviewing:** Did more agents give a better result, or only more to read?

## December: Design, and directing the work

When the typing is cheap, deciding what to build and where the edges go is most of the job.

### Week 49, 6 December: Drawing the boundaries

*What makes a design easy to change?*

241. **Requirements**: finding the real problem behind the request.
242. **Deep modules**: small interface, a lot behind it.
243. **Coupling**: what has to change together.
244. **Interfaces that are hard to misuse**: making the wrong call not compile.
245. **Decision records**: writing down why, on one page.

**Read:** John Ousterhout's [*A Philosophy of Software Design*](https://web.stanford.edu/~ouster/cgi-bin/book.php) and [architecture decision records](https://adr.github.io/).

**Ask when reviewing:** If I deleted this layer, what would get worse?

### Week 50, 13 December: Code that lasts

*How do I change old code without breaking it?*

246. **One error policy**: exceptions, return values, and not both at random.
247. **Compatibility**: changing an API people already use.
248. **Legacy code**: finding a place to put the first test.
249. **Technical debt**: which part of it actually costs me.
250. **Deleting code**: the most underrated change.

**Read:** [Semantic versioning](https://semver.org/) and Michael Feathers' *Working Effectively with Legacy Code*.

**Ask when reviewing:** Does this change fit the codebase, or is it the way the agent always does it?

### Week 51, 20 December: Directing an agent

*What does a good instruction look like?*

251. **Writing a spec**: the goal, the limits, and what not to touch.
252. **Acceptance criteria**: how we both know it's done.
253. **Plan first**: catching the wrong idea before it becomes code.
254. **My review checklist**: built from this year's weekly checks.
255. **What I don't hand over**: and why.

**Read:** the [Claude Code best practices](https://code.claude.com/docs/en/best-practices), or the same guide for the agent I'm using by then.

**Ask when reviewing:** Could a new colleague do this task from what I wrote, without asking me anything?

### Week 52, 27 December: Looking back

*What do I know now that I didn't in January?*

256. **The ten questions I still can't answer**: picked by going through the list with the page closed.
257. **The explanation I got wrong**: and what fixed it.
258. **The bug this year helped me catch**: the full story.
259. **Where AI taught me something false**: and how I noticed.
260. **What I'd change in this list**: and what next year's looks like.

**Read:** my own posts from this year.

**Ask when reviewing:** Am I better at saying "this is wrong, and here's why"?
