// Jake's Slice. The bot sends each bake as plain shapes (see game.py): a whole, maybe a hole,
// and the cuts taken out of it. This draws them as SVG, with toppings on top.

games.slice = (() => {
  const SPRINKLES = ["#e8476f", "#3fa7d6", "#f2b632", "#5cb85c", "#8e63ce", "#ffffff"];
  let pictures = 0; // so every picture's mask gets its own ID

  const svg = (tag, attributes, ...children) => {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    element.append(...children);
    return element;
  };

  // One of the bot's shapes, drawn with these colors.
  const outline = ({ circle, corners }, looks) =>
    circle
      ? svg("circle", { cx: circle[0], cy: circle[1], r: circle[2], ...looks })
      : svg("polygon", { points: corners.join(" "), "fill-rule": "evenodd", "stroke-linejoin": "round", ...looks });

  const line = (color, width, more = {}) => ({ fill: "none", stroke: color, "stroke-width": width, "stroke-linecap": "round", ...more });
  const flood = (color) => svg("rect", { x: -110, y: -110, width: 220, height: 220, fill: color });

  // ---- toppings ------------------------------------------------------------------
  // They're all placed unevenly, so nobody can count them to work out the answer.

  // Random numbers from 0 to 1 that come out the same every time a bake is drawn.
  const dice = (seed) => () => {
    seed = (seed * 16807 + 11) % 2147483647;
    return seed / 2147483647;
  };

  // Random spots that aren't too close together.
  const scatter = (random, count, apart, ok = () => true) => {
    const spots = [];
    for (let tries = 0; tries < count * 12 && spots.length < count; tries++) {
      const x = random() * 200 - 100, y = random() * 200 - 100;
      if (ok(x, y) && spots.every((s) => Math.hypot(s.x - x, s.y - y) > apart)) spots.push({ x, y });
    }
    return spots;
  };

  // A lumpy round shape.
  const blob = (random, x, y, size, lumps = 0.12, squash = 1) => {
    const a = random() * 6.3, b = random() * 6.3, points = [];
    for (let i = 0; i < 48; i++) {
      const turn = (i / 48) * 2 * Math.PI;
      const far = size * (1 + lumps * (0.6 * Math.sin(3 * turn + a) + 0.4 * Math.sin(5 * turn + b)));
      points.push([(x + far * Math.cos(turn)).toFixed(1), (y + squash * far * Math.sin(turn)).toFixed(1)]);
    }
    return points;
  };

  const dashes = (random, dash, least, most) =>
    Array.from({ length: 40 }, () => `${dash} ${(least + random() * (most - least)).toFixed(1)}`).join(" ");

  const sprinkles = (random, count, ok) =>
    scatter(random, count, 9, ok).map(({ x, y }) => {
      const turn = random() * Math.PI, dx = 3.2 * Math.cos(turn), dy = 3.2 * Math.sin(turn);
      const color = SPRINKLES[Math.floor(random() * SPRINKLES.length)];
      return svg("line", { x1: x - dx, y1: y - dy, x2: x + dx, y2: y + dy, ...line(color, 3.2) });
    });

  const dots = (spots, size, looks) => spots.map(({ x, y }) => svg("circle", { cx: x, cy: y, r: size, ...looks }));

  // For each kind of bake: what it sits on, the color of its bar, the color inside it where it's been cut,
  // and top(), which draws it whole.
  const ART = {
    pie: {
      under: "plate", bar: "#efc07a", inside: "#7d2344",
      top(whole, random) {
        const strips = (angle) => {
          const bars = [];
          for (let at = -78 + random() * 12; at < 84; at += 25 + random() * 13) {
            const place = { x1: -100, y1: at, x2: 100, y2: at + random() * 10 - 5, transform: `rotate(${angle})` };
            bars.push(svg("line", { ...place, ...line("#c98a42", 14) }), svg("line", { ...place, ...line("#f2cb8b", 10.5) }));
          }
          return bars;
        };
        const turn = random() * 90, berries = scatter(random, 90, 13);
        return [
          flood("#a52f59"),
          ...dots(berries, 7, { fill: "#8a2148" }),
          ...dots(berries.map(({ x, y }) => ({ x: x - 2, y: y - 2.5 })), 2, { fill: "#e58aa8" }),
          ...strips(turn), ...strips(turn + 78 + random() * 24),
          outline(whole, line("#c98a42", 32)),
          outline(whole, line("#f2cb8b", 27)),
          svg("circle", { cx: 0, cy: 0, r: 83, ...line("#d29a55", 9, { "stroke-linecap": "butt", "stroke-dasharray": dashes(random, 2.2, 6, 13) }) }),
        ];
      },
    },

    sheet: {
      under: "tray", bar: "#f9afc6", inside: "#f7dfa4",
      top: (whole, random) => [
        flood("#f9afc6"),
        ...scatter(random, 16, 30).map(({ x, y }) => svg("path", { d: `M${x - 13} ${y}q7 -9 13 0t13 0`, ...line("#fcd0de", 4) })),
        ...sprinkles(random, 95),
        outline(whole, line("#ef8fae", 25, { "stroke-dasharray": dashes(random, 0, 13, 19) })),
        outline(whole, line("#fffaf6", 20, { "stroke-dasharray": dashes(random, 0, 12, 18) })),
      ],
    },

    donut: {
      under: "plate", bar: "#a78be0", inside: "#f6dca4",
      top(whole, random, hole) {
        const inner = hole.circle[2];
        const icing = `M${blob(random, 0, 0, 80, 0.045).join("L")}ZM${blob(random, 0, 0, inner + 9, 0.09).join("L")}Z`;
        return [
          flood("#e5ae68"),
          outline(whole, line("#c98a42", 9)),
          outline(hole, line("#c98a42", 7)),
          svg("path", { d: icing, "fill-rule": "evenodd", fill: "#a78be0", stroke: "#8a6bcb", "stroke-width": 2 }),
          svg("path", { d: "M-62 -26A67 67 0 0 1 -26 -62", ...line("#cdbaf3", 6) }),
          ...sprinkles(random, 90, (x, y) => Math.hypot(x, y) > inner + 15 && Math.hypot(x, y) < 72),
        ];
      },
    },

    pizza: {
      under: "board", bar: "#f6cf63", inside: "#fdf0c8",
      top(whole, random) {
        const slices = scatter(random, 13, 27, (x, y) => Math.hypot(x, y) < 66);
        const leaves = scatter(random, 9, 30, (x, y) => Math.hypot(x, y) < 68);
        return [
          flood("#f6cf63"),
          ...scatter(random, 14, 28).map(({ x, y }) => svg("polygon", { points: blob(random, x, y, 9, 0.3).join(" "), fill: "#fbe39a" })),
          outline(whole, line("#cf4a2c", 35)),
          outline(whole, line("#c07f3a", 28)),
          outline(whole, line("#e2a759", 23)),
          ...slices.flatMap(({ x, y }) => [
            svg("circle", { cx: x, cy: y, r: 10.5, fill: "#c93f30", stroke: "#9c2b20", "stroke-width": 2 }),
            ...dots([{ x: x - 3, y: y - 3 }, { x: x + 4, y: y + 1 }, { x: x - 2, y: y + 5 }], 1.4, { fill: "#ee8d74" }),
          ]),
          ...leaves.map(({ x, y }) =>
            svg("path", { d: "M-8 0Q0 -7 8 0Q0 7 -8 0Z", fill: "#3f8f4c", stroke: "#2c6b37", "stroke-width": 1, transform: `translate(${x} ${y}) rotate(${random() * 360})` })),
        ];
      },
    },

    loaf: {
      under: "board", bar: "#d18f4c", inside: "#f9e3b4",
      top: (whole, random) => [
        flood("#d18f4c"),
        outline(whole, line("#a5672b", 14)),
        svg("polygon", { points: blob(random, 0, -4, 78, 0.05, 0.5).join(" "), fill: "#e0a868" }),
        svg("path", { d: `M-76 ${4 + random() * 8}Q-20 ${-30 + random() * 16} 76 ${-10 + random() * 12}`, ...line("#f8e3b8", 11) }),
        ...dots(scatter(random, 190, 6), 1.5, { fill: "#3b2a35" }),
      ],
    },

    brownies: {
      under: "tray", bar: "#7a4a31", inside: "#a86f4c",
      top: (whole, random) => [
        flood("#6b3d28"),
        ...scatter(random, 22, 24).map(({ x, y }) =>
          svg("path", { d: `M${x - 14} ${y}l9 ${random() * 12 - 6}l8 ${random() * 12 - 6}l10 ${random() * 12 - 6}`, ...line("#8a553a", 2) })),
        outline(whole, line("#4f2b1b", 9)),
        ...scatter(random, 24, 25).flatMap(({ x, y }) => [
          svg("polygon", { points: blob(random, x, y, 6.5, 0.3, 0.75).join(" "), fill: "#e0b37c", stroke: "#a97843", "stroke-width": 1.5 }),
          svg("path", { d: `M${x - 3} ${y}q3 -3 6 0`, ...line("#a97843", 1.3) }),
        ]),
      ],
    },

    heart: {
      under: "plate", bar: "#ee7488", inside: "#f7dca6",
      top: (whole, random) => [
        flood("#ee7488"),
        ...scatter(random, 26, 23).map(({ x, y }) =>
          svg("path", { d: "M0 4C-7 -1 -4 -6 0 -2.5C4 -6 7 -1 0 4Z", fill: "#fff3f5", transform: `translate(${x} ${y}) rotate(${random() * 60 - 30})` })),
        outline(whole, line("#ffd9e0", 26)),
        outline(whole, line("#e9bd7b", 20)),
        outline(whole, line("#cf9850", 5)),
      ],
    },

    star: {
      under: "plate", bar: "#8fcdea", inside: "#f7dca6",
      top: (whole, random) => [
        flood("#8fcdea"),
        ...scatter(random, 10, 34).map(({ x, y }) => svg("path", { d: `M${x - 11} ${y}q6 -8 11 0t11 0`, ...line("#b9e2f4", 4) })),
        ...dots(scatter(random, 34, 19), 3.6, { fill: "#ffffff", stroke: "#5f9fc0", "stroke-width": 1 }),
        ...dots(scatter(random, 24, 22), 2.6, { fill: "#f2b632", stroke: "#b98212", "stroke-width": 0.8 }),
        outline(whole, line("#d8f0fa", 25)),
        outline(whole, line("#e9bd7b", 19)),
        outline(whole, line("#cf9850", 5)),
      ],
    },
  };

  const UNDER = {
    plate: () => [
      svg("circle", { cx: 0, cy: 0, r: 108, fill: "#ffffff", stroke: "#e3c3cf", "stroke-width": 2 }),
      svg("circle", { cx: 0, cy: 0, r: 98, ...line("#f3dfe6", 3) }),
    ],
    board: () => [
      svg("rect", { x: -108, y: -104, width: 216, height: 208, rx: 34, fill: "#bfe5d8", stroke: "#7db3a2", "stroke-width": 2 }),
      ...[-78, -31, 22, 69].map((y) => svg("path", { d: `M-98 ${y}q50 -9 98 0t98 0`, ...line("#a8d6c7", 2) })),
    ],
    tray: () => [
      svg("rect", { x: -108, y: -104, width: 216, height: 208, rx: 16, fill: "#aebfd0", stroke: "#8298ac", "stroke-width": 2 }),
      svg("rect", { x: -101, y: -97, width: 202, height: 194, rx: 11, fill: "#e6edf4" }),
    ],
  };

  const picture = (bake) => {
    const { whole, hole, cuts } = bake, art = ART[bake.kind], id = `slice-left-${++pictures}`;
    const box = { x: -110, y: -110, width: 220, height: 220 };
    const mask = svg("mask", { id, maskUnits: "userSpaceOnUse", ...box }); // white shows, black doesn't
    mask.append(outline(whole, { fill: "#fff" }));
    const gone = hole ? [hole, ...cuts] : cuts;
    mask.append(...gone.map((shape) => outline(shape, { fill: "#000" })));

    const drawing = svg("svg", { viewBox: "-110 -110 220 220", role: "img", "aria-label": `${bake.name} with pieces missing` });
    drawing.append(
      mask,
      ...UNDER[art.under](),
      svg("g", { transform: "translate(0 4)", opacity: 0.28 }, svg("rect", { ...box, fill: "#4a2c2a", mask: `url(#${id})` })),
      outline(whole, line("#8a6470", 1.6, { "stroke-dasharray": "1 5" })), // where the whole bake was
      svg("g", { mask: `url(#${id})` },
        ...art.top(whole, dice(bake.look), hole),
        ...cuts.map((cut) => outline(cut, line(art.inside, 6))),
        ...[whole, ...gone].map((shape) => outline(shape, line("#4a2c2a", 2, { opacity: 0.45 })))), // a thin dark edge
    );
    return drawing;
  };

  // What's left, gathered up into a bar, above a bar for their guess.
  const bars = (bake) => {
    const box = make("div", "bars");
    box.style.setProperty("--bake", ART[bake.kind].bar);
    for (const [label, percent, className] of [["Left", bake.percent, "left"], ["You", bake.guess, "you"]]) {
      const bar = make("div", `bar ${className}`), fill = make("i");
      bar.setAttribute("aria-hidden", "true");
      fill.style.width = `${percent}%`;
      bar.append(fill);
      box.append(make("span", "", label), bar, make("b", "", `${percent}%`));
    }
    return box;
  };

  const points = (n) => `${n} ${n === 1 ? "point" : "points"}`;

  return {
    help: "Visitors have been at Jake's bakes! Guess how much of each one is left. You get one guess per bake, and the closer you are, the more points you get.",
    day: "",
    seen: null, // how many results they've looked at. null means the game was just opened
    guess: null, // the number they're thinking of

    leave() {
      this.day = "";
    },

    draw(root, view, play, state) {
      const done = view.bakes.filter((bake) => "percent" in bake);
      if (state.day !== this.day) {
        this.day = state.day;
        this.seen = done.length;
        this.guess = null;
      }
      if (done.length > this.seen) {
        this.guess = null;
        this.drawResult(root, view, play, state, done);
      } else if (state.over) {
        root.replaceChildren(this.list(done, view));
      } else {
        this.drawBake(root, view, play);
      }
    },

    // The top of the card: which bake it is, and the picture.
    card(bake, number, view) {
      const card = make("div", "card");
      const [emoji, words] = bake.visitor;
      const visitor = make("p", "visitor", words);
      const face = make("span", "", emoji);
      face.setAttribute("aria-hidden", "true");
      visitor.prepend(face);
      const scene = make("div", "scene");
      scene.append(picture(bake));
      card.append(make("p", "number", `Bake ${number} of ${view.total}`), make("h2", "", bake.name), visitor, scene);
      return card;
    },

    // A bake to guess.
    drawBake(root, view, play) {
      const bake = view.bakes.at(-1), number = view.bakes.length;
      const card = this.card(bake, number, view);
      card.append(make("p", "quiet hint", bake.hole ? "The dotted line shows the whole bake. The hole was always there, so it doesn't count." : "The dotted line shows the whole bake."));

      const label = make("label", "ask", "How much is left?");
      const box = make("input"), slider = make("input"), button = make("button", "main");
      box.id = label.htmlFor = "slice-number";
      box.inputMode = "numeric";
      box.autocomplete = "off";
      box.maxLength = 2;
      box.placeholder = "?";
      slider.type = "range";
      slider.min = 1;
      slider.max = 99;
      slider.value = this.guess ?? 50;
      slider.setAttribute("aria-label", "Slide to change your guess");
      button.type = "button";

      const show = () => {
        // There's only one guess, so the button waits until they've picked a number.
        button.disabled = this.guess === null;
        button.textContent = this.guess === null ? "Pick a number first" : `Guess ${this.guess}%`;
        if (this.guess !== null) slider.value = this.guess;
        slider.setAttribute("aria-valuetext", this.guess === null ? "Nothing picked yet" : `${this.guess}%`);
      };
      const slide = () => {
        this.guess = Number(slider.value);
        box.value = this.guess;
        show();
      };
      const send = () => {
        if (this.guess !== null) play({ round: number, percent: this.guess });
      };
      slider.addEventListener("input", slide);
      slider.addEventListener("click", slide); // tapping the middle picks 50, though nothing moves
      box.addEventListener("input", () => {
        box.value = box.value.replace(/\D/g, "");
        this.guess = Number(box.value) || null; // empty and 0 don't count
        show();
      });
      for (const input of [box, slider]) {
        input.addEventListener("keydown", (event) => {
          if (event.key === "Enter" && !event.repeat) send();
        });
      }
      button.addEventListener("click", send);

      const amount = make("div", "amount");
      amount.append(box, make("span", "", "%"));
      const ends = make("div", "ends quiet");
      ends.setAttribute("aria-hidden", "true");
      ends.append(make("span", "", "Crumbs"), make("span", "", "Nearly all"));
      card.append(label, amount, slider, ends, button);
      box.value = this.guess ?? "";
      show();
      root.replaceChildren(card);
    },

    // How the last guess went. After the final bake, the whole day's list is under it.
    drawResult(root, view, play, state, done) {
      const bake = done.at(-1);
      const card = this.card(bake, done.length, view);
      const words = make("p", "verdict", `${bake.words} +${points(bake.points)}`);
      words.id = "slice-verdict";
      const face = make("span", "", `${bake.emoji} `);
      face.setAttribute("aria-hidden", "true");
      words.prepend(face);
      const all = bars(bake);
      all.id = "slice-bars";
      card.append(words, all);
      if (state.over) {
        root.replaceChildren(card, this.list(done, view));
        words.tabIndex = -1;
        return words.focus();
      }
      const next = make("button", "main", "Next bake");
      next.type = "button";
      next.setAttribute("aria-describedby", "slice-verdict slice-bars"); // so screen readers say how it went
      next.addEventListener("click", () => {
        this.seen = done.length;
        this.draw(root, view, play, state);
        $("daily").scrollTop = 0;
        root.querySelector("input[type=range]").focus({ preventScroll: true });
      });
      card.append(next);
      root.replaceChildren(card);
      next.focus();
    },

    // Every bake of the day with its answer.
    list(done, view) {
      const list = make("ul", "bakes");
      list.setAttribute("aria-label", "Today's bakes");
      for (const bake of done) {
        const item = make("li"), text = make("div");
        text.append(make("h3", "", bake.name), bars(bake), make("p", "quiet", `${bake.emoji} ${bake.points} of ${view.most} points`));
        item.append(picture(bake), text);
        list.append(item);
      }
      return list;
    },
  };
})();
