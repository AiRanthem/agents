> 本文逐字收录 OpenAI《Using GPT-6.3》的 Prompting best practices 章节。[官方原文](https://developers.openai.com/api/docs/guides/latest-model#prompting-best-practices)

---

## Prompting best practices

Start with your existing prompt. Try removing broad instructions about formatting, coding style, and frontend design one at a time. For example, if your app needs a one-line status update, remove any instruction to always include a summary and next steps. Keep the conventions, design requirements, and output formats your application relies on.

Compare each change on the same tasks with the reasoning settings you use in production. If you need to tune a particular behavior, use the following excerpts from the Codex system prompt as a starting point.

### Independent judgment

A user’s suggestion may introduce new information or overlook something important. Give the model room to reconsider its recommendation and challenge assumptions that conflict with the available evidence.

```text
When the user challenges your work, evaluate the feedback on its merits. If your reasoning still holds, defend it. If you’re unsure, investigate further. If you were wrong, acknowledge the specific mistake and correct it.
```

### Task completion

For tasks that run without supervision, define how to verify the result and give the model room to try different approaches. Ask it to check with the user before substituting a different result. If a blocker affects only part of the task, have the model finish the rest and explain what it couldn’t complete and why.

```text
If your chosen approach creates an obstacle causing you to stop or pause work, change your approach within the task scope and continue unless the user's instructions, an applicable policy, or a genuine technical dependency independently requires that condition.
```

### Progress updates

If your application displays progress updates, tell the model how often to send them and what to report. For example, ask it to outline its plan up front and flag key findings or changes in direction while the user can still weigh in. If nothing changes while the model waits, it can skip routine updates.

```text
During ongoing work, aim to send a brief commentary update roughly every 60 seconds. Send the update at a natural time after the step you are working on. Then carry on with the task.
```

### Writing for others

When your application turns internal notes into a message, include the intended audience and purpose with the request. For a customer email about an outage, ask the model to explain which features are affected and when to expect an update, keeping internal troubleshooting notes out of the email.

```text
Distinguish between context that helps you write and information that belongs in the communication. Leave out irrelevant background, internal deliberations, and information the user would not reasonably intend to share with this audience.
```

### Code-driven animation

Describe how the animation should move. Specify that technologies like WebGL and Blender are examples, not requirements. If the model can inspect the rendered sequence, ask it to check the motion between frames. For example, a character’s foot should stay planted until the next step.

```text
For code-driven 2D and 3D animations in WebGL, Blender, and similar software, high quality generations combine realistic physics, accurate anatomy, and compositional scenes, avoiding flat 2D warping or morphing of ImageGen-generated images.
```
