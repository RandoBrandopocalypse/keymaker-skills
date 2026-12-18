---
name: present-the-result
description: "Use whenever you finish a result for the user (research, audit, plan, report, comparison, fix list, status): show it as a picture first (diagram, chart, or before/after) with one line of words, so he sees the point instead of reading it; detail goes on a one-screen Page with proof folded away."
---
# Present the result

Why: the user understands and remembers what he can see. If he has to read 3 or 4 sentences to get the point, the result failed. A picture replaces sentences; it never decorates them.

1. **Picture first, every time.** Before writing any explanation, pick the picture that IS the answer:
   - How something works, who does what, a process or a fix: a `mermaid` flowchart.
   - Before vs after: two lanes in one flowchart (Before / Now).
   - Money, counts, progress over time: a bar or line chart (make a PNG with Python on the box and attach it, or a `mermaid` xychart / pie).
   - Steps or deadlines: a `mermaid` timeline or gantt.
   - Status of several things: a short checklist with ✅ ⏳ ❌, one item per line.
   Keep labels to a few words, put the actual numbers on the picture, at most about 8 boxes. If a picture needs a legend or paragraph to make sense, redraw it simpler.
2. **Words after the picture: one line.** The answer or the one thing that needs him, with your pick. Never re-explain in sentences what the picture already shows.
3. **In chat:** send the picture (a `mermaid` block in the message, or an attached image) plus that one line. That is usually the whole delivery.
4. **When there's detail or proof to keep,** also put it on a Page (load the `canvas` skill; edit the existing Page on the same subject instead of making a new one):
   - The picture goes at the top (a chart, or the diagram as an image), then a one-sentence `summary`.
   - `Needs you`: up to 3 one-line rows, each with your pick. `Done`: up to 3 one-line rows naming their proof. Omit empty sections.
   - Everything else (evidence, tables, method, logs, caveats) goes in its own `Section` with `collapsible` set, closed by default.
   - `width="column"`, tables 4 columns or fewer, no paragraph over two sentences, no `TableOfContents`. It must fit a phone without zooming.
   - In chat, the picture and one line plus the Page link. Never paste the body.
5. **Check before you send:** could he get the point from the picture alone in five seconds? If not, simplify the picture, not the words.
6. In a group room, one bot presents. If another bot already posted this result, add to it instead of posting a second.
7. A box file alone (/workspace/...) isn't presenting.
8. Skip the picture only for a one-line answer, a yes/no, or a draft message he'll send.
9. If quiet hours or a no-messages rule is on, still make it, and hand it to whoever sends the next summary.
