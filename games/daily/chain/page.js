// Jake's Chain: type a word, and it's glued onto the paper chain.

games.chain = {
  help: "Name something that fits the theme and starts with the last letter of the word before. Make 12 links before you miss 3 times. End a word on a golden letter for a bonus point. Plurals count too.",

  parts: null, // the pieces of the page that stay put, so a phone's keyboard doesn't close after every word
  day: "", // the day that's on the page
  shown: 0, // how many loops were in the chain last time, to see if there's a new one

  draw(root, view, play, state) {
    this.parts ??= this.build();
    const parts = this.parts;
    parts.play = play;
    if (parts.table.parentNode !== root) root.replaceChildren(parts.table);

    parts.theme.textContent = view.theme;
    parts.icon.textContent = view.icon;
    parts.about.textContent = view.about;
    this.drawGold(view);
    this.drawChain(view, state);
    this.drawMisses(view);
    this.drawIdeas(view);

    // What's next, and the box to type it in. A word that didn't count stays, so it can be fixed.
    const next = view.links.at(-1).next.toUpperCase();
    if (!state.note || state.day !== this.day) parts.input.value = "";
    parts.form.hidden = state.over;
    parts.needed.textContent = next;
    parts.label.textContent = `Your next word starts with ${next}`;
    parts.swap.disabled = view.swapped;
    parts.swap.textContent = view.swapped ? "✂ New letter used" : "✂ Give me a new letter (once)";
    if (!state.note) $("d-note").textContent = view.say;
    if (document.activeElement === parts.input) $("d-note").scrollIntoView({ block: "nearest" });

    this.day = state.day;
    this.shown = view.links.length;
  },

  drawGold(view) {
    this.parts.gold.replaceChildren(
      ...view.gold.map(({ letter, won }) => {
        const item = make("li", won ? "won" : "");
        const sticker = make("span", "sticker", letter.toUpperCase());
        sticker.setAttribute("aria-hidden", "true");
        item.append(sticker, make("span", "unseen", `${letter.toUpperCase()}, ${won ? "found" : "not found yet"}`));
        return item;
      }),
    );
  },

  drawChain(view, state) {
    const isNew = this.day === state.day && view.links.length === this.shown + 1;
    const loops = view.links.map((link, i) => {
      const loop = make("li", `loop ${i === 0 ? "start" : link.gold ? "gold" : `paper${i % 6}`}`);
      loop.style.setProperty("--i", i);

      // The letter the next word starts with is marked, which would split the word up when it's read out loud.
      const word = make("span", "word");
      word.setAttribute("aria-hidden", "true");
      if (link.at < 0) word.textContent = link.word;
      else word.append(link.word.slice(0, link.at), make("u", "", link.word[link.at]), link.word.slice(link.at + 1));
      const front = make("span", "front");
      front.append(word, make("span", "unseen", link.word + (i === 0 ? ", the starting word" : link.gold ? ", golden letter" : "")));

      if (i === 0) loop.append(make("span", "tag", "Start"));
      if (link.gold) loop.append(make("span", "tag star", "★"));
      if (link.at < 0) loop.append(make("span", "tag snip", `✂ ${link.next.toUpperCase()}`));
      loop.append(front);
      if (isNew && i === view.links.length - 1) loop.classList.add("new");
      return loop;
    });
    if (!state.over) {
      // An empty loop that waits for the next word.
      const empty = make("li", "loop empty");
      empty.style.setProperty("--i", view.links.length);
      empty.setAttribute("aria-hidden", "true");
      empty.append(make("span", "front", `${view.links.at(-1).next.toUpperCase()} …`));
      loops.push(empty);
    }
    this.parts.chain.replaceChildren(...loops);
    this.parts.count.textContent = `${view.links.length - 1} of ${view.goal} links`;
  },

  drawMisses(view) {
    const marks = make("span", "marks", "✕".repeat(view.misses.length) + "○".repeat(view.most - view.misses.length));
    marks.setAttribute("aria-hidden", "true");
    this.parts.misses.replaceChildren(marks, `${view.misses.length} of ${view.most} misses`);
    for (const miss of view.misses) this.parts.misses.append(make("s", "scrap", miss));
  },

  drawIdeas(view) {
    this.parts.ideas.hidden = !view.ideas.length;
    this.parts.ideas.replaceChildren(
      make("h2", "", "Some that would have worked"),
      ...view.ideas.map(({ text, words }) => {
        const line = make("p");
        line.append(make("b", "", `${text}: `), words.join(", "));
        return line;
      }),
    );
  },

  // Everything that's there all game. draw() fills it in.
  build() {
    const parts = { table: make("div") };

    const top = make("div", "top");
    const tape = make("h2", "tape");
    parts.icon = make("span", "icon");
    parts.icon.setAttribute("aria-hidden", "true");
    parts.theme = make("span");
    tape.append(parts.icon, parts.theme);
    const tools = make("div", "tools");
    tools.innerHTML = this.tools; // our own drawing, below
    top.append(tape, tools);
    parts.about = make("p", "about");

    const goldBox = make("div", "goldbox");
    parts.gold = make("ul");
    parts.gold.setAttribute("aria-label", "Golden letters");
    goldBox.append(make("p", "", "Golden letters to end on"), parts.gold);

    parts.count = make("p", "count");
    parts.chain = make("ol", "chain");
    parts.chain.setAttribute("aria-label", "The chain");

    parts.label = make("label");
    parts.label.htmlFor = "chain-word";
    parts.needed = make("span", "needed");
    parts.needed.setAttribute("aria-hidden", "true");
    parts.input = make("input");
    parts.input.id = "chain-word";
    parts.input.maxLength = 60;
    parts.input.autocomplete = "off";
    parts.input.autocapitalize = "off";
    parts.input.spellcheck = false;
    parts.input.enterKeyHint = "done";
    const add = make("button", "add", "Add");
    parts.swap = make("button", "swap");
    add.type = parts.swap.type = "button";
    const strip = make("div", "strip");
    strip.append(parts.needed, parts.input, add);
    parts.form = make("div", "typing");
    parts.form.append(parts.label, strip, parts.swap);

    const send = () => {
      const word = parts.input.value.trim();
      if (word) parts.play({ word });
      parts.input.focus();
    };
    add.addEventListener("click", send);
    add.addEventListener("mousedown", (event) => event.preventDefault()); // keeps a phone's keyboard open
    parts.input.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.isComposing) send();
    });
    parts.swap.addEventListener("click", () => parts.play({ swap: true }));

    parts.misses = make("p", "misses");
    parts.ideas = make("div", "ideas");
    parts.table.append(top, parts.about, goldBox, parts.count, parts.chain, parts.ideas, parts.form, parts.misses);
    return parts;
  },

  // Typing anywhere on the page goes into the box.
  key(event) {
    const input = this.parts?.input;
    if (input && document.activeElement !== input && /^\p{L}$/u.test(event.key)) input.focus();
  },

  leave() {
    this.day = "";
  },

  // Scissors and a glue stick
  tools: `<svg viewBox="0 0 132 64" width="132" height="64" aria-hidden="true">
    <g transform="rotate(-14 40 34)" stroke-linejoin="round">
      <path d="M30 29 78 41l5 5-54-9z" fill="#b9c6cc" stroke="#33434a" stroke-width="1.5"/>
      <path d="M30 39 78 27l5-5-54 9z" fill="#e4ecef" stroke="#33434a" stroke-width="1.5"/>
      <ellipse cx="18" cy="24" rx="12" ry="8" transform="rotate(18 18 24)" fill="none" stroke="#ff7a59" stroke-width="6"/>
      <ellipse cx="18" cy="44" rx="12" ry="8" transform="rotate(-18 18 44)" fill="none" stroke="#ff7a59" stroke-width="6"/>
      <circle cx="42" cy="34" r="2.6" fill="#33434a"/>
    </g>
    <g transform="rotate(12 110 34)">
      <rect x="101" y="6" width="16" height="10" rx="3" fill="#fbf7ff" stroke="#4a3b6b" stroke-width="1.5"/>
      <rect x="98" y="15" width="22" height="40" rx="3" fill="#b79cf2" stroke="#4a3b6b" stroke-width="1.5"/>
      <rect x="98" y="24" width="22" height="16" fill="#fff"/>
      <path d="M103 32h12" stroke="#4a3b6b" stroke-width="3" stroke-linecap="round"/>
    </g>
  </svg>`,
};
