// Draws Jake's Critter. The rules are in game.py. The bot works out who's ruled out, so
// this page never knows more about the animals than the player does.

games.critter = {
  help: "An animal is hiding in Jake's bushes. Tap a question to ask it. When you think you know, tap the animal. The fewer questions you need, the more points you get.",

  picked: null, // the number of the animal tapped but not guessed yet
  turn: "", // the day and turn drawn last, to notice when something changed
  out: null, // true for each animal that was ruled out then, so the new ones can fade away
  last: null, // what draw() was last called with

  draw(root, view, play, state) {
    const game = games.critter;
    const turn = `${state.day} ${view.turns.length}`;
    const moved = game.last !== null && game.turn !== turn;
    if (game.turn !== turn) game.picked = null;
    if (game.turn.split(" ")[0] !== state.day) game.out = null;
    game.turn = turn;
    game.last = [root, view, play, state];

    const focused = root.contains(document.activeElement) ? document.activeElement.dataset.key : null;
    const status = game.status(view);
    const scene = game.scene(view, state.over);
    root.replaceChildren(scene, state.over ? game.reveal(view) : status);
    root.append(game.animals(view, play, state.over), game.questions(view, play, state.over));
    if (game.picked !== null) root.append(game.confirm(view, play));
    game.out = view.animals.map((animal) => animal.out);

    // Everything is new, so put the keyboard and screen reader back where they were.
    if (state.over && moved) {
      root.querySelector(".reveal h2").focus({ preventScroll: true });
      scene.scrollIntoView({ block: "start" });
    } else if (focused) {
      const same = root.querySelector(`[data-key="${focused}"]:not(:disabled)`);
      (same ?? status.querySelector(".news")).focus({ preventScroll: true });
    }
  },

  key(event) {
    if (event.key === "Escape" && games.critter.picked !== null) games.critter.pick(null);
  },

  leave() {
    Object.assign(games.critter, { picked: null, turn: "", out: null, last: null });
  },

  pick(number) {
    games.critter.picked = number;
    games.critter.draw(...games.critter.last);
  },

  // ---- the parts of the page --------------------------------------------------------

  // Animals left, points and misses, and what the last turn did. Stays at the top while scrolling.
  status(view) {
    const box = make("div", "status");
    const left = view.animals.filter((animal) => !animal.out).length;
    const counts = make("ul", "counts");
    for (const [number, label] of [
      [left, left === 1 ? "animal left" : "animals left"],
      [view.points, view.points === 1 ? "point to win" : "points to win"],
      [view.wrong_left, view.wrong_left === 1 ? "miss left" : "misses left"],
    ]) {
      const item = make("li");
      item.append(make("b", "", number), " ", make("span", "", label));
      counts.append(item);
    }
    const news = make("p", "news", games.critter.news(view, left));
    news.tabIndex = -1;
    box.append(counts, news);
    return box;
  },

  news(view, left) {
    const turn = view.turns.at(-1);
    if (!turn) return "Something's rustling in the bushes…";
    const answer = "guess" in turn ? `${view.animals[turn.guess].name}? Nope!` : turn.yes ? "Yes!" : "No!";
    if (left === 1) return `${answer} Only one animal is left. Tap it!`;
    if ("guess" in turn) return answer;
    return `${answer} ${turn.out ? `That rules out ${turn.out}.` : "But that doesn't rule anyone out."}`;
  },

  animals(view, play, over) {
    const game = games.critter;
    const box = make("section", "animals");
    const tiles = make("div", "tiles");
    const wrong = new Set(view.turns.filter((turn) => turn.right === false).map((turn) => turn.guess));
    view.animals.forEach((animal, i) => {
      const tile = make("button", "tile");
      tile.type = "button";
      tile.dataset.key = `animal-${i}`;
      const icon = make("span", "icon", animal.icon);
      icon.setAttribute("aria-hidden", "true");
      tile.append(icon, make("span", "name", animal.name));
      if (over && view.critter.number === i) {
        tile.classList.add("it");
        tile.setAttribute("aria-label", `${animal.name}, the hidden animal`);
      } else if (wrong.has(i)) {
        tile.classList.add("out", "wrong");
        tile.setAttribute("aria-label", `${animal.name}, wrong guess`);
      } else if (animal.out) {
        tile.classList.add("out");
        tile.setAttribute("aria-label", `${animal.name}, ruled out`);
      } else if (!over) {
        tile.setAttribute("aria-pressed", game.picked === i);
      }
      if (animal.out && game.out && !game.out[i]) tile.classList.add("leaving");
      tile.disabled = over || animal.out;
      tile.addEventListener("click", (event) => {
        game.pick(game.picked === i ? null : i);
        // With a keyboard, go on to the buttons that just appeared.
        if (event.detail === 0) $("d-game").querySelector("[data-key=cancel]")?.focus();
      });
      tiles.append(tile);
    });
    box.append(make("h2", "", over ? "Today's animals" : "Who's hiding?"), tiles);
    return box;
  },

  questions(view, play, over) {
    const box = make("section", "questions");
    const asked = new Map(view.turns.filter((turn) => "ask" in turn).map((turn) => [turn.ask, turn]));
    const onlyOne = view.animals.filter((animal) => !animal.out).length === 1;
    const list = make("ul");
    view.questions.forEach((question, i) => {
      const item = make("li");
      const turn = asked.get(i);
      if (turn) {
        item.className = `asked ${turn.yes ? "yes" : "no"}`;
        item.dataset.key = `question-${i}`;
        item.tabIndex = -1;
        const answer = make("span", "answer");
        answer.append(make("b", "", turn.yes ? "✓ Yes" : "✗ No"), " ", make("small", "", `${turn.out} ruled out`));
        item.append(make("span", "", question), " ", answer);
      } else if (over) {
        return; // only show what they asked
      } else {
        const button = make("button", "ask", question);
        button.type = "button";
        button.dataset.key = `question-${i}`;
        button.disabled = onlyOne;
        button.addEventListener("click", () => play({ ask: i }));
        item.append(button);
      }
      list.append(item);
    });
    if (over && !asked.size) return box;
    box.append(make("h2", "", over ? "What you asked" : "Ask a question"));
    if (!over) {
      let cost = "Each question now costs a point.";
      if (view.free) cost = `${view.free} free ${view.free === 1 ? "question" : "questions"} left.`;
      else if (view.points === 1) cost = "Your points can't go any lower, so ask away.";
      if (onlyOne) cost = "No need to ask any more.";
      box.append(make("p", "quiet", cost));
    }
    box.append(list);
    return box;
  },

  // "Final answer: Lion?" at the bottom of the screen, so one slip of the finger isn't a guess.
  confirm(view, play) {
    const game = games.critter;
    const number = game.picked;
    const animal = view.animals[number];
    const cost = view.points - view.points_if_wrong;
    let risk = "You won't lose any points if it's wrong.";
    if (cost) risk = `A wrong guess costs ${cost} ${cost === 1 ? "point" : "points"}.`;
    if (!view.wrong_left) risk = "One more wrong guess ends the game.";

    const bar = make("div", "confirm");
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", `Guess ${animal.name}?`);
    const text = make("p");
    text.append(make("b", "", `Final answer: ${animal.name}?`), " ", make("small", "", risk));
    const guess = make("button", "guess", "Guess");
    guess.dataset.key = "guess";
    guess.addEventListener("click", () => play({ guess: number }));
    const cancel = make("button", "cancel", "Not yet");
    cancel.dataset.key = "cancel";
    cancel.addEventListener("click", (event) => {
      game.pick(null);
      if (event.detail === 0) $("d-game").querySelector(`[data-key="animal-${number}"]`)?.focus();
    });
    guess.type = cancel.type = "button";
    bar.append(text, guess, cancel);
    return bar;
  },

  reveal(view) {
    const animal = view.animals[view.critter.number];
    const box = make("section", "reveal");
    const title = make("h2", "", animal.name);
    title.tabIndex = -1;
    box.append(make("p", "", view.found ? "You found it! It was the" : "It got away! It was the"), title);
    const facts = make("ul");
    for (const fact of view.critter.facts) facts.append(make("li", "", fact));
    box.append(facts);
    return box;
  },

  // ---- the garden ---------------------------------------------------------------------

  // Every point still to win is a lit firefly, and every animal still in is a pair of eyes in the bushes.
  scene(view, over) {
    const { svg, FIREFLIES, EYES, BUSHES } = games.critter;
    const box = make("div", "scene");
    box.setAttribute("aria-hidden", "true"); // the same numbers are written below it
    const art = svg("svg", { viewBox: "0 0 360 120" });
    art.append(
      svg("circle", { class: "glow", cx: 302, cy: 27, r: 22 }),
      svg("circle", { class: "moon", cx: 302, cy: 27, r: 13 }),
      svg("circle", { class: "crater", cx: 298, cy: 23, r: 2.6 }),
      svg("circle", { class: "crater", cx: 306, cy: 31, r: 3.4 }),
      svg("path", { class: "hills", d: "M0 74 Q45 46 96 66 T190 60 T282 64 T360 52 V120 H0 Z" }),
    );
    for (const [layer, bushes] of BUSHES.entries()) {
      const group = svg("g", { class: `bush b${layer}` });
      for (const [cx, cy, r] of bushes) group.append(svg("circle", { cx, cy, r }));
      art.append(group);
    }

    const left = over ? 0 : view.animals.filter((animal) => !animal.out).length;
    EYES.slice(0, left).forEach(([x, y], i) => {
      const eyes = svg("g", { class: "eyes" });
      eyes.style.setProperty("--i", i);
      for (const side of [-3.6, 3.6]) {
        const cx = x + side;
        eyes.append(svg("ellipse", { cx, cy: y, rx: 2.7, ry: 3.1 }), svg("circle", { cx, cy: y + 0.4, r: 1.3 }));
      }
      art.append(eyes);
    });
    art.append(svg("path", { class: "grass", d: "M0 113 Q30 107 60 112 T120 111 T180 113 T240 110 T300 113 T360 110 V120 H0 Z" }));

    const lit = over && !view.found ? 0 : view.points;
    FIREFLIES.forEach(([cx, cy], i) => {
      const fly = svg("g", { class: i < lit ? "firefly lit" : "firefly" });
      fly.style.setProperty("--i", i);
      if (i < lit) fly.append(svg("circle", { class: "halo", cx, cy, r: 5.5 }));
      fly.append(svg("circle", { cx, cy, r: i < lit ? 2 : 1.3 }));
      art.append(fly);
    });
    box.append(art);
    if (over) box.append(make("span", "critter", view.animals[view.critter.number].icon));
    return box;
  },

  svg(tag, attributes) {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    return element;
  },

  // [x, y] in a picture that's 360 wide and 120 high. Circles also have a size.
  FIREFLIES: [[180, 22], [62, 30], [246, 16], [118, 14], [212, 44], [28, 14], [150, 44], [268, 46], [90, 48], [338, 56]],
  EYES: [
    [180, 84], [58, 92], [296, 90], [120, 98], [236, 97], [24, 84], [334, 86], [152, 102], [206, 104], [88, 78],
    [268, 78], [40, 105], [318, 105], [100, 106], [258, 105], [150, 74], [212, 74], [72, 106], [286, 106], [180, 101],
  ],
  BUSHES: [
    [[10, 84, 24], [46, 76, 22], [90, 74, 24], [134, 78, 22], [172, 70, 24], [214, 74, 22], [262, 74, 25], [304, 78, 22], [346, 74, 25]],
    [[24, 102, 26], [64, 96, 24], [108, 104, 26], [150, 98, 24], [190, 104, 27], [234, 98, 25], [276, 104, 26], [318, 97, 25], [352, 104, 24]],
  ],
};
