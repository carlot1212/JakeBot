// Jake's Leftovers: a fridge full of containers with a word on each. Tap four that
// belong together and pack them in a lunchbox. Two words are left on the shelf at the end.

games.leftovers = {
  help: "Pick four words that belong together and pack them in a lunchbox. There are three boxes to fill, and two leftovers that don't fit in any of them. Four mistakes and it's over.",

  day: "",
  turns: 0, // moves that counted, to notice when there's a new one
  packed: 0, // boxes packed, for the same reason
  order: [], // the words the way they're shown. "Mix them up" only changes this
  picked: [], // the words they've tapped
  choice: null, // the answer they've tapped for the last question

  draw(root, view, play, state) {
    const turns = view.packed.length + view.wrong.length + (view.choice === null ? 0 : 1);
    const newDay = state.day !== this.day;
    const moved = !newDay && turns !== this.turns;
    if (newDay) this.order = [];
    if (newDay || moved) {
      this.picked = [];
      this.choice = null;
    }
    this.day = state.day;
    this.turns = turns;
    this.order = this.order.filter((word) => view.shelf.includes(word));
    this.order.push(...view.shelf.filter((word) => !this.order.includes(word)));

    const justPacked = moved && view.packed.length > this.packed;
    this.packed = view.packed.length;

    // Drawing replaces the buttons, so remember which one the keyboard was on.
    const focused = root.contains(document.activeElement) ? document.activeElement.textContent : null;
    const parts = [this.fridge(root, view, justPacked)];
    if (view.answers) parts.push(this.ending(view));
    else if (view.choices.length) parts.push(this.question(root, view, play));
    else parts.push(this.counter(root, view, play));
    if (view.wrong.length && !view.choices.length) parts.push(...this.tried(view));
    root.replaceChildren(...parts);
    if (!view.answers) this.showPicked(root);

    if (focused !== null) {
      const buttons = [...root.querySelectorAll("button:not(:disabled)")];
      (buttons.find((button) => button.textContent === focused) ?? buttons[0])?.focus({ preventScroll: true });
    }
    if (moved && !state.over) $("d-note").textContent = this.comment(view, justPacked);
  },

  comment(view, justPacked) {
    if (view.choices.length) return "All packed! Now for the leftovers.";
    if (justPacked) return view.packed.length === 1 ? "Packed! Two boxes to go." : "Packed! One box to go.";
    const { together } = view.wrong.at(-1);
    if (together === 3) return "So close! Three of those go in the same box.";
    return together === 2 ? "Not quite. At most two of those go in the same box." : "Nope. No two of those go in the same box.";
  },

  // ---- the fridge ------------------------------------------------------------------

  fridge(root, view, justPacked) {
    const fridge = make("div", "fridge");
    const boxes = make("ul", "boxes");
    const missed = view.answers?.missed ?? [];
    [...view.packed, ...missed].forEach((box, i) => {
      const packed = i < view.packed.length;
      const isNew = justPacked && i === view.packed.length - 1;
      const item = make("li", `lunchbox box${i} ${packed ? "" : "missed"} ${isNew ? "new" : ""}`);
      const lid = make("div", "lid");
      lid.append(make("h3", "tape", box.label));
      item.append(lid, make("p", "", box.words.join(" · ")));
      if (!packed) item.append(make("small", "", "You didn't pack this one"));
      boxes.append(item);
    });
    if (boxes.children.length) fridge.append(boxes);

    const done = view.answers || view.choices.length;
    const shelves = make("ul", `shelves ${done ? "two" : ""}`);
    for (const word of view.answers?.leftovers ?? this.order) {
      const spot = make("li");
      spot.style.setProperty("--letters", word.length);
      spot.append(this.container(root, word, !done));
      shelves.append(spot);
    }
    fridge.append(shelves);
    if (view.answers) {
      const link = make("p", "link");
      link.append(make("b", "", "The leftovers: "), view.answers.link);
      fridge.append(link);
    }

    // The ice drawer: a cube melts with every mistake.
    const left = view.mistakes - view.wrong.length;
    const drawer = make("div", "drawer");
    const ice = make("span", "ice");
    ice.setAttribute("aria-hidden", "true");
    for (let i = 0; i < view.mistakes; i++) ice.append(make("i", i < left ? "" : "melted"));
    drawer.append(ice, make("span", "", left === 1 ? "1 mistake left" : `${left || "No"} mistakes left`));
    fridge.append(drawer);
    return fridge;
  },

  container(root, word, canPick) {
    // Which container it's in only depends on the letters, so it says nothing about the answer.
    const kind = [...word].reduce((sum, letter) => sum + letter.charCodeAt(0), 0) % 5;
    const tub = make(canPick ? "button" : "div", `tub kind${kind}`);
    tub.append(make("span", "tape", word));
    if (canPick) {
      tub.type = "button";
      tub.addEventListener("click", () => {
        const picked = this.picked.includes(word);
        const full = !picked && this.picked.length === 4;
        if (picked) this.picked = this.picked.filter((other) => other !== word);
        else if (!full) this.picked.push(word);
        $("d-note").textContent = full ? "The box only holds four. Put one back first." : "";
        this.showPicked(root);
      });
    }
    return tub;
  },

  // ---- packing a box ------------------------------------------------------------------

  counter(root, view, play) {
    const counter = make("div", "counter");
    const tray = make("div", `tray box${view.packed.length}`);
    tray.setAttribute("aria-hidden", "true"); // the buttons already say which ones are picked
    for (let i = 0; i < 4; i++) tray.append(make("span"));

    const mix = this.button("Mix them up", () => {
      for (let i = this.order.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [this.order[i], this.order[j]] = [this.order[j], this.order[i]];
      }
      const shelves = root.querySelector(".shelves");
      const spots = [...shelves.children];
      shelves.append(...this.order.map((word) => spots.find((spot) => spot.textContent === word)));
    });
    const clear = this.button("Put them back", () => {
      this.picked = [];
      this.showPicked(root);
    });
    const tools = make("div", "tools");
    tools.append(mix, clear);
    const pack = this.button("Pack the box", () => play({ pack: this.picked }), "main");
    counter.append(make("h2", "", `Lunchbox ${view.packed.length + 1} of 3`), tray, tools, pack);
    return counter;
  },

  // Shows what's been tapped, without drawing everything again.
  showPicked(root) {
    for (const tub of root.querySelectorAll("button.tub")) {
      tub.setAttribute("aria-pressed", this.picked.includes(tub.textContent));
    }
    root.querySelectorAll(".tray span").forEach((spot, i) => {
      spot.textContent = this.picked[i] ?? "";
    });
    root.querySelectorAll(".choice").forEach((button, i) => button.setAttribute("aria-pressed", this.choice === i));
    root.querySelector(".main").disabled = root.querySelector(".tray") ? this.picked.length < 4 : this.choice === null;
  },

  tried(view) {
    const list = make("ul", "tried");
    for (const { words, together } of view.wrong) {
      const item = make("li");
      item.append(make("b", "", together === 1 ? "None together" : `${together} together`), ` ${words.join(", ")}`);
      list.append(item);
    }
    return [make("h3", "tried-title", "Already tried"), list];
  },

  // ---- the leftovers ------------------------------------------------------------------

  question(root, view, play) {
    const question = make("div", "counter");
    question.append(make("h2", "", `What links ${view.shelf.join(" and ")}?`), make("p", "quiet", "You only get one try at this."));
    view.choices.forEach((choice, i) => {
      question.append(
        this.button(choice, () => {
          this.choice = i;
          this.showPicked(root);
        }, "choice"),
      );
    });
    question.append(this.button("That's the link", () => play({ link: this.choice }), "main"));
    return question;
  },

  ending(view) {
    if (view.choice === null) return make("p", "verdict", "That was the last mistake, so the rest stays unpacked.");
    const said = view.choices[view.choice];
    const right = said === view.answers.link;
    return make("p", "verdict", right ? "✓ You worked out the leftovers too!" : `✗ For the leftovers, you said: ${said}`);
  },

  button(text, press, className = "") {
    const button = make("button", className, text);
    button.type = "button";
    button.addEventListener("click", press);
    return button;
  },
};
