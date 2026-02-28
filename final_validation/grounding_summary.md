# Investigation 2: Grounded Re-Classification

**Date**: 2026-02-27 12:48
**Co-occurrence cases examined**: 62

## Results

| Category | Count | % |
|---|---|---|
| STRONG CO-OCCURRENCE (both verified, at least one first-person) | 14 | 22.6% |
| DISCOURSE CO-OCCURRENCE (both verified, third-party only) | 0 | 0.0% |
| FALSE CO-OCCURRENCE (one or both unverified) | 48 | 77.4% |
| Errors | 0 | 0.0% |

## Grounded co-occurrences: 14 / 62 (22.6%)
## First-person evidence: 14 / 62 (22.6%)

## Decision Point


**BORDERLINE**: 10-19 grounded co-occurrences. Present as suggestive finding with strong methodological contribution.

## Individual Case Details

### -hYqt8M9u_M — The GenAI Maturity Curve or  You Probably Don't Need Fine Tuning: Kyle Corbitt
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > If you can get away with starting with a prompt model like GPT-4, then you're in a great spot because you can very accurately capture that input distribution, you know what your model is going to need...
- **Reasoning**: There is some evidence of context amnesia in the transcript, but it's not directly related to the speaker's own experience. The quote suggests that using a prompt model like GPT-4 can help capture the input distribution and train a model that meets those needs.

### -zzP0EUsZz4 — Hyperspace  More Nodes Is All You Need: Nicolas Schlaepfer
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=False, type=no_evidence
- **Reasoning**: Neither Phantom Environment Bug nor Context Amnesia was explicitly mentioned or described in the transcript.

### 0ZPAvzhpGjw — The Agent Native Company — Rick Blalock, Agentuity
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > So by the time I actually get to that to do for that day, I've already got a bunch of thinking around it. It might have kicked off Devon and created a couple of PRs....
- **Reasoning**: The transcript does not provide direct evidence for the Phantom Environment Bug, but there is some indirect discussion about AI agents automating tasks and improving productivity. The Context Amnesia classification is supported by a quote from the speaker describing how they use AI agents to get a head start on their day.

### 3E7VAZaTG9M — Scaling AI in Education: A Khanmigo case study: Shawn Jansepar
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > You wrote that essay. Your teacher marked it. There's some writing on it. You never probably reviewed that essay again....
- **Reasoning**: There is no direct evidence of a Phantom Environment Bug in the transcript, and only one quote related to Context Amnesia, which does not clearly indicate an AI coding agent's loss of context.

### 4Xe_iMYxBQc — Information Retrieval from the Ground Up - Philipp Krenn, Elastic
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > So we break out the individual tokens. We calculate these offsets and store them....
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but it does show an instance where the speaker is explaining how their AI coding tool handles tokenization and offset calculation. This could be related to Context Amnesia if the speaker had previously discussed this topic, but there is no clear indication that they have forgotten previous context.

### 6WQYLQB0odc — Monetizing AI — Alvaro Morales, Orb
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > And several of those were the close beta periods of AI agent products coming up to market. So these teams had a product build, they had a group of customers that they wanted to start to get feedback f...
- **Context Amnesia**: verified=False, type=no_evidence
- **Reasoning**: The transcript provides direct evidence of a Phantom Environment Bug, where teams were trying to hack ORB into figuring out the right pricing strategy for their AI agent products. However, there is no clear evidence of Context Amnesia, which would involve an AI coding agent forgetting or losing track of previously established context.

### a0NwFm5NxGo — How to Become an AI Engineer from a Fullstack Background - Reid Mayo
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So regarding the course materials, first, completely go through the OpenAI fine-tuning hands-on cookbook. After that, we'll walk through any scale's tutorial that demonstrates how to fine-tune an Open...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug. However, there is an instance where the speaker discusses forgetting or losing track of previously established context, which is related to Context Amnesia.

### aopgVJBQC0o — Excalidraw: AI and Human Whiteboarding Partnership - Christopher Chedeau
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > And so what did I do? I'm like okay, we're going to go like one level deeper. What would it take to actually reimplement Zwibler? How hard would it be?...
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And I was very confused because a lot of people started coming to me around like oh actually Excalibur is a really good whiteboarding solution and I was like very confused because I built Excalibur fo...
- **Reasoning**: Both phantom bug and context amnesia are explicitly mentioned in the transcript, with direct quotes supporting each classification. The speaker describes their own experience with a phantom bug when trying to reimplement Zwibler, and exhibits context amnesia when confused about why Excalibur is being used for whiteboarding.

### bbq0b_FpYEY — Rust is the language of the AGI - Michael Yuan
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > You know, so in that measurements, Python is really high and Rust is not really that high, but surprisingly it's higher than go, right? You know, so you know, that's brings to the issue. Rust is a lan...
- **Context Amnesia**: verified=True, type=first_person
  > And I have to say I went through the same learning curve when I started to learn Rust. That the good news of course is once you master that it's, it become a lot easier to write correct code in Rust t...
- **Reasoning**: Both phantom bug and context amnesia are mentioned in the transcript as challenges related to Rust development. The speaker describes their own experience with a steep learning curve, which is an example of context amnesia. Additionally, they discuss how people find Rust difficult to use due to its steep learning curve, which is an example of a phantom bug.

### Bf71xMwd-Y0 — Buy Now, Maybe Pay Later: Dealing with Prompt-Tax While Staying at the Frontier - Andrew Thomspson
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > You go for a ride, you don't know how to ride a bike, and you fall over and you hurt yourself. Like to AI models, there's an incredible amount of new functionality that you can bolt into your own appl...
- **Context Amnesia**: verified=False, type=no_evidence
- **Reasoning**: The speaker explicitly mentions the 'phantom bug' of unintended consequences in AI models, but does not discuss context amnesia. The transcript does not provide direct evidence for context amnesia.

### blrovBxxN9o — Turning Fails into Features: Zapier’s Hard-Won Eval Lessons — Rafal Willinski, Vitor Balocco, Zapier
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > It also surfaces a problem with unit test evals a lot, which is different models have different ways of trying to achieve the same goal. And unit test evals are penalizing different paths, they're lik...
- **Reasoning**: The transcript mentions context amnesia as a problem with unit test evals, but there is no direct evidence of the AI coding agent forgetting or losing track of previously established context. The speaker discusses this issue in general terms.

### C1CXwRYbwuQ — Making Open Models 10x faster and better for Modern Application Innovation: Dmytro (Dima) Dzhulgakov
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > You run into complicated setup and maintenance. Right. You need to go and find GPU somewhere. You need to figure out which frameworks to run on those. You need to download the models, maybe do some pe...
- **Context Amnesia**: verified=True, type=first_person
  > You need to have contextual awareness. So if I ask it to add particular, if I asked it to add Oracle to the graph, it needs to understand what I'm referring to. And like, still keeps the previous cont...
- **Reasoning**: Both 'Phantom Environment Bug' and 'Context Amnesia' are mentioned in the transcript. The speaker describes a situation where an AI coding agent tries to fix code when the real issue is environmental, which matches the definition of 'Phantom Environment Bug'. Additionally, the speaker discusses the importance of contextual awareness in function calling, which aligns with the concept of 'Context Amnesia'.

### CiMVKnX-CNI — Form factors for your new AI coworkers — Craig Wattrus, Flatfile
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > I was doing it like I would do. Design copy right I was in my my normal instinct and when I heard her talk I realized I needed to go from controlling to being a character coach and and actually buildi...
- **Reasoning**: The speaker mentions context amnesia in their own experience, but there is no clear evidence of a phantom environment bug. The speaker does discuss potential issues with AI tools, but these are not directly related to the phantom bug classification.

### D6v5rlqUIc8 — Keynote: Why people think "agent" is a buzzword but it isn't
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So, the environment is like determines the kind of actions that the model can perform. So, if you are in a game, if an agent is in the game, it can only perform the action that the game allows....
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but there are some hints about how the environment affects an agent's actions. On the other hand, the speaker mentions that the environment determines the kind of actions a model can perform, which is related to Context Amnesia.

### DId2KP8Ykz4 — Navigating RAG Optimization with an Evaluation Driven Compass: Atita Arora and Deanna Emery
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > Response generation can face challenges such as incorrect and incomplete answers to all the previously mentioned issues and the issues of string from the provided context....
- **Reasoning**: The transcript discusses various challenges in rag optimization, including response generation issues. However, there is no clear evidence of an AI coding agent trying to fix code when the real issue was environmental.

### E0k9Ppq6yXY — Stateful Agents — Full Workshop with Charles Packer of Letta and MemGPT
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And that's like a devastating error if you're trying to build like a consumer app right and it's also something that just a human would never do I think like humans something like this would get like ...
- **Reasoning**: The transcript mentions context amnesia as a problem, but it does not explicitly discuss phantom environment bugs. However, the speaker does describe a scenario where an AI makes a mistake due to lack of memory, which is related to the concept of phantom environment bugs.

### EyZiAp0pelw — Letting AI Interface with your App with MCP — Kent C Dodds
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And managing context ourselves was kind of a pain. So then we get into phase two. Where the host application is like, hey, I'm like regular code. I interface with this LLM. I could tell the LLM, hey, ...
- **Reasoning**: The transcript mentions 'context amnesia' as a problem in phase one, but the speaker does not describe their own experience with an AI coding tool. The quote from phase two suggests that managing context was a pain and that the host application can interface with the LLM to get more context.

### F_RyElT_gJk — The emerging skillset of wielding coding agents — Beyang Liu, Sourcegraph / Amp
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > My summation of that blog post is the number one mistake that people are using with coding agents right now is they're trying to use coding agents the same way they're using AI coding tools six months...
- **Context Amnesia**: verified=True, type=first_person
  > And what this will do is it has access to a set of tools I can go over here to the tool panel and see what tools it has access to some are local some are built in it's got the standard tools like read...
- **Reasoning**: Both phantom bug and context amnesia are explicitly mentioned by the speaker as issues with coding agents, and direct quotes from the transcript support both claims.

### g03m-WFEu1U — How to Improve your Vibe Coding — Ian Butler
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > When that compaction happens, the ability to detect and understand bugs reduces significantly. So it's actually on you as users in the IDE to kind of manage your context more thoroughly for these agen...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but it does discuss issues related to context management and the limitations of current AI coding agents.

### Ghc-qalQFLw — My AI Thinks I'm Eating My Feelings (and Other Nutritional Insights) - Rami Alhamad
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So, instead of really being bullish on one specific modality, I've learned that you really wanna provide your users with as many different modalities that make sense for them....
- **Reasoning**: The transcript does not contain direct evidence of a Phantom Environment Bug, and the only mention of context is in the context of providing multiple modalities for users, which is related to Context Amnesia but not directly supporting it.

### gL9kfxt6uo0 — Accelerate your AI journey with Azure AI model catalog: Sharmila Chokalingam
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > So this is just to add more context to the response and see how the model can adjust based on the requirement....
- **Reasoning**: The transcript does not contain direct evidence of a Phantom Environment Bug, but it does show an example where context is added to improve the model's response. This suggests that the speaker is aware of the importance of context in AI models.

### h5ItAJuB3Fc — Perceptual Evaluations: Evals for Aesthetics — Diego Rodriguez, Krea.ai
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > Then he thought for 17 seconds, obviously, it's all calling those Python analysis, OpenCV goes crazy....
- **Context Amnesia**: verified=True, type=first_person
  > And then I re-render the image, and I see the same. It's like, like, philosophers always tell you about, like, oh, we are limited by our senses....
- **Reasoning**: Both phantom bug and context amnesia were directly mentioned in the transcript with clear evidence from the speaker's personal experience.

### H6MrR5NbTZA — Don’t get one-shotted: Use AI to test, review, merge, and deploy code — Tomas Reimers, Graphite
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > We were seeing within our own organization a lot of developers adopting AI tools, but we were also seeing a problem. AI can hallucinate, it can make mistakes, and almost more scarily, it can make secu...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but there is some indirect mention of AI tools causing problems. The Context Amnesia classification is verified through the speaker's discussion of their own organization's experience with AI tools.

### himhGiWJXjo — Realtime Data Connectivity for AI: Tanmai Gopal
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > But it works and it works despite the fact that it's going to two or three different places and getting data from them and it works pretty well, it handles all kinds of situations and I'm going to tal...
- **Reasoning**: The speaker mentions a specific example where their LLM is able to retrieve data from multiple sources, but they don't mention any instances of the AI losing track of context or forgetting previously established information. The only relevant quote is about asking the LLM to run Python code to fetch data, which suggests that the speaker may be using workarounds to avoid issues with context amnesia.

### huQPkrwVWwc — Design like Karpathy is watching — Zeke Sikelianos, Replicate
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > He said tired, elaborate docs pages with fancy color palettes, branding animations, transitions, dark mode, wired. One single docs mark down file and a copy to clip the board button....
- **Context Amnesia**: verified=True, type=first_person
  > The LLM's knowledge of Replicate was outdated. The docs on Replicate were out of date. There were changes in the API....
- **Reasoning**: Both phantom bug and context amnesia are mentioned as issues that Andre Carr-Pathy experienced with Replicate, and direct quotes from the transcript support both claims.

### hxFpUcvWPcU — How to build Enterprise Aware Agents - Chau Tran, Glean
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So the core agent loop is pretty simple so it receives a task or like a goal from a human and then it sort of enters this iterative loop where it plan what to do and then execute the action and then r...
- **Reasoning**: The speaker discusses context amnesia in general, describing how an agent's iterative loop can lose track of previously established context. However, there is no direct evidence of the AI experiencing context amnesia itself.

### I8fs4omN1no — Hard Won Lessons from Building Effective AI Coding Agents – Nik Pash, Cline
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > You don't really need your scaffolding anymore. Your scaffolding just gets in the way of these models....
- **Context Amnesia**: verified=True, type=first_person
  > I don't know about you guys, but we're all on Twitter, I'm on Twitter, and at this point, I just think talking about these like clever little context tricks and hacks is a little played out....
- **Reasoning**: Both phantom bug and context amnesia are mentioned in the context of AI development, with the speaker discussing how clever engineering tricks can get in the way of model performance (phantom bug) and expressing frustration with overemphasis on 'clever little context tricks' (context amnesia).

### IbJ40EwaNlM — Navigating Challenges and Technical Debt in LLMs Deployment: Ahmed Menshawy
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > it's really dumb at the core of it and it's because of the whole idea that it's autoregressive and whenever it's making a mistake this mistake really amplifies over time because the other generation o...
- **Reasoning**: The transcript does not provide direct evidence for a Phantom Environment Bug, but mentions that LLMs are 'dumb at the core' due to their autoregressive nature, which could be related to context amnesia. However, this is not a clear example of context amnesia.

### Iw_3cRf3lnM — Self Coding Agents — Colin Flaherty, Augment Code
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > We noticed the agent was pretty slow and we weren't sure why. So we asked it to profile itself and what it ended up doing using at least tools we'd given it was add some print statements to its own co...
- **Context Amnesia**: verified=True, type=first_person
  > And then it used the Google search integration which it had written previously to go look up the linear API docs and then was able to add that....
- **Reasoning**: Both phantom bug and context amnesia are verified through direct evidence in the transcript. The agent's slow performance is attributed to a code base issue, which is a classic example of a phantom bug. Additionally, the agent's inability to recall previously written code (Google search integration) demonstrates context amnesia.

### JbyictbPFV0 — We accidentally made an AI platform: Jamie Turner
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=False, type=no_evidence
- **Reasoning**: Neither a Phantom Environment Bug nor Context Amnesia is explicitly mentioned or described in the transcript.

### joHR2pmxDQE — OpenAI for VP's of AI + Advice for Building Agents
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > We generally recommend starting with a single agent that's purpose-built for a single task. Put that into production with a limited set of users and observe how it performs....
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but there is some discussion about the importance of understanding constraints and failure points in agent development. The quote provided for Context Amnesia suggests that teams should start with simple systems and incrementally add complexity, which implies a lack of context or memory retention.

### JVuNPL5QO8Q — Windsurf everywhere, doing everything, all at once - Kevin Hou, Windsurf
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And so this doesn't mean just write code. This means interacting with third-party services, provisioning API keys, writing design docs, PRDs, wire framing, testing, and the list could go on and on and...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but it does discuss how Windsorff's AI agent interacts with various external services and tools, which is related to Context Amnesia.

### kQmXtrmQ5Zg — Building Agents with Model Context Protocol - Full Workshop with Mahesh Murag of Anthropic
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > One team would kind of create this AI app that hooks into their context with this custom implementation that has its own custom prompt logic with different ways of bringing in tools and data and then ...
- **Reasoning**: The transcript does not provide direct evidence for a Phantom Environment Bug. The only mention of an AI app creating its own custom implementation is in the context of describing fragmentation and lack of standardization, rather than an AI agent trying to fix code when the real issue was environmental.

### L6_NiGIEXZQ — Production software keeps breaking and it will only get worse — Anish Agarwal, Traversal.ai
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > They don't send the inner workings of the code. They don't have all the context in their minds, right....
- **Context Amnesia**: verified=True, type=third_party_discourse
  > The problem is if any of you have actually tried these techniques in production systems, it leads to too many false positives. Your system is too complex, too dynamic....
- **Reasoning**: Both 'phantom bug' and 'context amnesia' are mentioned in the transcript as potential issues with AI software engineering tools. The speaker describes how humans will have less context about what happened, which is a clear example of 'context amnesia'. Additionally, the speaker mentions that troubleshooting is getting more complex due to the increasing complexity of systems, which can lead to 'phantom bug' situations where the real issue is environmental rather than code-related.

### Lcqat4iP_lE — The State of MCP observability: Observable.tools — Alex Volkov and Benjamin Eckel, W&B and Dylibso
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > I wanted to share this with everybody and look at the MCP story. Yeah, so I used Cloud Oppos 4 that just came out to weaveify your agent that you built and to add this MCP observability, and W and B W...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug. However, it does contain a first-person account of an AI coding agent experiencing context amnesia, where the agent discovers and uses a support bot to fix an issue without human intervention.

### LLuKshphGOE — Context Engineering: Connecting the Dots with Graphs — Stephen Chin, Neo4j
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So we need to give them the right information in the context window and kind of limit and give it moving up as high as possible....
- **Reasoning**: The transcript does not provide direct evidence for a Phantom Environment Bug, but mentions the importance of giving AI models the right information in the context window. However, this is more related to Context Amnesia than a Phantom Environment Bug.

### Lqq_LcBaJCc — How agents will unlock the $500B promise of AI - Donald Hruska, Retool
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > You have a lot of things at a real enterprise company that you're probably concerned with here. Things like single sign on, roll-based access control, integrating with external services in a secure wa...
- **Context Amnesia**: verified=True, type=third_party_discourse
  > You have a lot of things at a real enterprise company that you're probably concerned with here. Things like single sign on, roll-based access control, integrating with external services in a secure wa...
- **Reasoning**: Both phantom bug and context amnesia were mentioned in the same passage, indicating that the speaker is aware of both issues. The speaker also provides specific examples of how these issues can arise, further supporting the verification.

### LU9KgcZDRfY — Small Bets, Big Impact Building GenBI at a Fortune 100 – Asaf Bord, Northwestern Mutual
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > We know that building POC's and demos is so easy but the gap from POC to production is so broad, especially in this GNI space. Especially because we don't know upfront how to design the system, what w...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug. However, there is some indirect evidence in the form of discussion about the challenges of moving from POC to production, which could be related to environmental issues.

### m0dxZ-NDKHo — Multi Agent AI and Network Knowledge Graphs for Change — Ola Mabadeje, Cisco
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > So we decided that for immediate results we were going to fine tune it. So we did some fine tuning of this agent with some schema information as well as example queries....
- **Reasoning**: The transcript does not provide direct evidence for a Phantom Environment Bug, but it mentions an attempt to use RAG to query the knowledge graph that was not working out well. For Context Amnesia, there is a clear example of fine-tuning an agent with schema information and example queries after realizing the initial approach was not effective.

### M6Vbaig1TsM — Why We Don’t Need More Data Centers - Dr. Jasper Zhang, Hyperbolic
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > According to Deloitte, GPU sit idle 80% of the time for enterprises and companies....
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug. The speaker discusses AI-related challenges, but they are focused on data centers and GPU utilization rather than environmental issues.

### MDxEXKkxf2Q — Supabase Vector: The Postgres Vector database: Paul Copplestone
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So, I thought about this for an hour and I did a little proof of concept for him just using Postgres....
- **Reasoning**: The transcript does not contain direct evidence of a Phantom Environment Bug, but it does mention a situation where the speaker had to think about a problem for an hour and then did a proof of concept using Postgres. This could be interpreted as context amnesia if the speaker was expected to remember or recall previous knowledge or solutions.

### nxuTVd7v7dg — Full Workshop: Realtime Voice AI — Mark Backman, Daily
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > So when we set this one above, I think that just says hello, that's going to pass that into, basically push that into the pipeline, which then it will make it to Gemini to initialize the conversation....
- **Reasoning**: The transcript contains evidence of context amnesia in a first-person account from the speaker. However, there is no direct evidence of a phantom environment bug.

### nZEaxaKmTG0 — Copilots Everywhere: Thomas Dohmke and Eugene Yan
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > And I remember saying, don't believe this, like telemetry is wrong, please go back and validate that and turned out, you know, that was actually right....
- **Context Amnesia**: verified=True, type=third_party_discourse
  > You mentioned a great point. You're trying to meet the developer where they are. So for now, we've been bringing the AI to the IDE. Can you, are we going to try to bring the developer the IDE closer t...
- **Reasoning**: Both phantom bug and context amnesia were mentioned in the same context of discussing GitHub co-pilot's development journey, indicating a high likelihood that both issues occurred.

### PAy_GHUAICw — Climbing the Ladder of Abstraction: Amelia Wattenberger
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So in the future, we can easily imagine having this table aggregated automatically or writing the formulas for us and having all this work done helps augment us in our greater goal of analyzing and un...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but it does contain an example where automation is used to augment human capabilities. However, the context in which this example is presented suggests that the speaker is discussing general principles rather than their own personal experience with AI coding tools.

### PHBGhUKAM-w — Building Protected MCP Servers — Den Delimarsky and Julia Kasper, MCP Steering Committee & Microsoft
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > Now, if you're building MCP servers and remote MCP servers specifically, one of the things that you're connecting to are likely third party APIs, whether it's your own or somebody else's, and that API...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug. However, there is some indirect discussion about the importance of considering environmental factors when building MCP servers.

### pijYURicI1Y — Building efficient hybrid context query for LLM grounding: Simrat Hanspal
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > Large language models are great, but they're frozen in time and they cannot solve task on data they have not seen before....
- **Reasoning**: There is no direct evidence of a Phantom Environment Bug in the transcript, but there is an indirect mention of large language models being 'frozen in time' which could be related to context amnesia.

### pzmbleiOfCM — Voice Agents: the good, the bad, and the ugly
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > Very quickly once we started playing with this and actually using this in practice over and over again we found that the LLM had a real tendency to go down these rabbit holes where you know now that w...
- **Context Amnesia**: verified=True, type=first_person
  > So something we introduced here was let's just ask one question at a time, put that one question into the prompt that we're sending to the LLM and then introduce some tool use here where we give the L...
- **Reasoning**: Both phantom bug and context amnesia are explicitly mentioned in the transcript, with direct quotes supporting each classification. The speaker describes their own experience with an AI coding tool (context amnesia) and discusses a general failure mode of LLMs (phantom bug).

### q8zoXAbmJdI — Rethinking Team Building: how a 30-person Startup serves 50 Million Users — Grant Lee, Gamma
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > I almost wish like in hindsight we could have like really just taken our time to appreciate how much things are changing and evolving before going to like full steam ahead like let's just build build ...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug, but there is some indirect discussion about the importance of taking time to appreciate how much things are changing and evolving before moving too quickly. This could be related to context amnesia, where an AI coding agent forgets or loses track of previously established context.

### ro5HkZvzfiQ — The LLM Triangle: Engineering Principles for Robust AI Applications - Almog Baku:
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > It only gets a single text prompt. So when we use OpenAI or clone APIs, we provide it with a system prompt and a user prompt and another system prompt....
- **Reasoning**: The speaker mentions that the model only gets a single text prompt, which suggests that they are aware of this limitation. However, there is no direct evidence of context amnesia in action.

### rT2Del5pwg4 — Developer Experience in the Age of AI Coding Agents – Max Kanat-Alexander, Capital One
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > You probably should not do that. You probably should undo that and try to go back to the way the outside world does software development because then you are not fighting the training set....
- **Context Amnesia**: verified=True, type=first_person
  > They will write a test that says hey boss I push the button and the button pushed successfully test passed. Like so there is a sort of a larger problem that a lot of enterprises have in particular whi...
- **Reasoning**: Both classifications are verified through direct evidence from the transcript, and they co-occur as the speaker discusses how agents struggle with legacy code bases that lack proper testing and structure.

### sl3icG-IjHo — How to Build Planning Agents without losing control - Yogendra Miraje, Factset
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And in case of enterprises, often it means that it does not have knowledge of enterprise-specific workflows....
- **Reasoning**: The transcript mentions context amnesia as a general issue with AI applications in enterprises, but there is no direct evidence of the speaker experiencing or describing an instance where they forgot previously established context.

### sXXl3YMU7ZI — Building Reliable Support Agents Using the Effect Typescript Library - Michael Fester
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > It's easy to accidentally catch errors somewhere upstream or outside, and silently lose important failures if you're not careful....
- **Reasoning**: The transcript mentions the challenges of using effect, including accidentally catching errors upstream or outside, which is a form of context amnesia. However, there is no direct evidence of a phantom environment bug.

### Th5e4h-oVmc — Real AI Agents Need Planning, Not Just Prompting - Yuval Belfer
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And really even for simple tasks such as instruction following, LLMs alone are no longer enough....
- **Reasoning**: The speaker discusses the limitations of using language models (LLMs) alone for simple tasks like instruction following, but does not provide direct evidence of context amnesia. The quote provided is a general statement about LLMs, rather than a specific example of an AI agent forgetting context.

### utxVvGJ4bcg — Supercharging developer workflow with Amazon Q Developer - Vikash Agrawal
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > One thing I forgot and check this out. One thing I forgot is look, it's putting it inside just my regular folder. I actually wanted to move the whole thing into my development folder....
- **Reasoning**: The transcript contains evidence of context amnesia, but not phantom environment bug. The speaker explicitly mentions forgetting something and correcting it later.

### wNH3q9pqn0U — Real-time Experiments with an AI Co-Scientist - Stefania Druga, fmr. Google Deepmind
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=first_person
  > And then I also played with different samples. So I had samples that I would put in the fridge and in the room and like a different temperature. So I could also measure and have like control groups fo...
- **Reasoning**: The transcript does not contain direct evidence of a Phantom Environment Bug, but it does show an instance where the speaker forgot or lost track of previously established context (context amnesia).

### XNneh6-eyPg — Practical GraphRAG: Making LLMs smarter with Knowledge Graphs — Michael, Jesus, and Stephen, Neo4j
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And then in the next phase what you can do is you can run graph algorithms for enrichment which then for instance can do clustering on the entity graph and then you generate something like communities...
- **Reasoning**: There is no direct evidence of a Phantom Environment Bug in the transcript, and while there are mentions of environmental factors affecting AI performance, they do not relate to an AI coding agent trying to fix code when the real issue was environmental. The only mention of context amnesia is in the third-party discourse section where it discusses graph algorithms for enrichment and clustering on entity graphs.

### xzXdLRUyjUg — Lets Build An Agent from Scratch
- **Category**: STRONG_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=third_party_discourse
  > It looks like we failed there due to validation constraint on the location parameter. It doesn't take just any string, it takes a specific set of strings....
- **Context Amnesia**: verified=True, type=first_person
  > So I feel like this is pretty decent. Where I've started to see some real interest in this LLM or this agent that I built is doing some things like, I am planning a date with my life this Saturday and...
- **Reasoning**: Both phantom bug and context amnesia are evident in the transcript. The speaker describes a specific failure due to a validation constraint, which is indicative of a phantom bug. Additionally, the speaker's agent appears to have forgotten previously established context when planning a date, indicating context amnesia.

### y6L5RkEqQ8g — ChatGPT is poorly designed. So I fixed it
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=True, type=first_person
  > There's two things I want to change about chat GPT today, allowing voice and text at the same time, and smartly choosing the right model depending on your ask....
- **Context Amnesia**: verified=False, type=no_evidence
- **Reasoning**: The speaker explicitly mentions wanting to change chat GPT's functionality, which suggests they are aware of its limitations and want to improve it. However, there is no direct evidence of context amnesia in the transcript.

### ypyvj_56sBU — Top Ten Challenges to Reach AGI — Stephen Chin, Andreas Kollegger
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=False, type=no_evidence
- **Reasoning**: Neither Phantom Environment Bug nor Context Amnesia is explicitly mentioned or described in the transcript.

### zK9lYrLbjSg — AI Engineering with the Google Gemini 2.5 Model Family - Philipp Schmid, Google DeepMind
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And that's how we can calculate the total cost of a request, where we use the input token price, and then our candidate tokens, and the thought tokens....
- **Reasoning**: There is no direct evidence of a Phantom Environment Bug in the transcript. However, there is an instance where the speaker discusses how to calculate the total cost of a request, which implies that they are aware of the context and can recall it.

### Zqu0VaJw3vo — How to Hire AI Engineers when EVERYONE is cheating with AI — Beth Glenfield, DevDay
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > So, instead of measuring how they can code, we're actually measuring them on skills that matter. How do they collaborate with AI? How do they handle ambiguity? How do they communicate these technical ...
- **Reasoning**: The transcript does not provide direct evidence of a Phantom Environment Bug. However, it mentions the importance of collaboration with AI and handling ambiguity, which suggests that context is being considered in the hiring process.

### _IzZWeuTx7I — RL Environments at Scale – Will Brown, Prime Intellect
- **Category**: FALSE_CO_OCCURRENCE
- **Phantom Bug**: verified=False, type=no_evidence
- **Context Amnesia**: verified=True, type=third_party_discourse
  > And so, actually, nine months ago, I was right here in this room and it just released a library called Verifiers, which I'm still working on today. It's come a long way, but it's a toolkit for buildin...
- **Reasoning**: There is no direct evidence of a Phantom Environment Bug in the transcript. However, there is an instance where the speaker discusses their own experience with a library called Verifiers, which they are still working on, indicating that they may have forgotten or lost track of previously established context.

