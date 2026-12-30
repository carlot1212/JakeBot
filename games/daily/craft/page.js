// Draws Jake's Craft: the crafting table, the box for typing an item, and the guesses so far.
// The pictures of the ingredients are at the bottom.

{
  const SHOWN = 20; // items in the list under the box
  const WORDS = {
    right: ["✓", "right square"],
    near: ["↔", "in other squares"],
    wrong: ["✗", "not in it"],
    filled: ["?", "something goes here"],
    empty: ["–", "stays empty"],
  };
  // "oak door" and "red bed" find Wooden Door and Bed, because one stands for all of them.
  const VARIANTS = /^(light |dark |pale )?(oak|spruce|birch|jungle|acacia|cherry|mangrove|bamboo|crimson|warped|white|orange|magenta|blue|yellow|lime|pink|gray|cyan|purple|brown|green|red|black) /;

  // "Jack o'Lantern" -> "jack olantern", so capitals and punctuation don't matter.
  const plain = (text) =>
    text
      .toLowerCase()
      .replace(/-/g, " ")
      .replace(/[^a-z0-9 ]/g, "")
      .replace(/ +/g, " ")
      .trim();
  // Every typed word has to start a word of the text: "gold pick" finds Golden Pickaxe.
  const fits = (typed, text) => typed.split(" ").every((word) => ` ${text}`.includes(` ${word}`));

  // ["Stick", "Stick", ""] -> Map { "Stick" => 2 }
  const tally = (squares) => {
    const counts = new Map();
    for (const name of squares) if (name) counts.set(name, (counts.get(name) ?? 0) + 1);
    return counts;
  };

  // ---- the crafting table --------------------------------------------------------------

  // A picture made of paths. See PICTURES below.
  const picture = (name) => {
    const drawing = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    drawing.setAttribute("viewBox", "0 0 32 32");
    drawing.setAttribute("aria-hidden", "true");
    for (const part of PICTURES[name] ?? cube("#b48ad0")) {
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      for (const [key, value] of Object.entries(part)) path.setAttribute(key, value);
      drawing.append(path);
    }
    return drawing;
  };

  // Nine squares. A square is an ingredient, "" for empty, "?" for something, or null for no idea yet.
  const drawGrid = (squares, marks) => {
    const grid = make("div", "cr-grid");
    const words = squares.map((name, i) => {
      const mark = marks?.[i];
      const square = make("span", `cr-square ${mark ? `cr-${mark}` : ""} ${name === "?" ? "cr-filled" : ""}`);
      square.style.setProperty("--i", i);
      if (name && name !== "?") {
        square.title = name;
        square.append(picture(name));
      } else if (name === "?") square.append(make("i", "", "?"));
      else if (name === "" && !marks) square.append(make("i", "", "–"));
      if (mark) square.append(make(name ? "b" : "i", "", WORDS[mark][0]));
      grid.append(square);
      const what = name === null ? "don't know yet" : name === "?" ? "something" : name || "empty";
      return mark ? `${what} (${WORDS[mark][1]})` : what;
    });
    grid.setAttribute("role", "img");
    grid.setAttribute("aria-label", [0, 3, 6].map((at, row) => `Row ${row + 1}: ${words.slice(at, at + 3).join(", ")}`).join(". "));
    return grid;
  };

  // What the guesses so far say about the secret recipe
  const learn = (guesses) => {
    const known = { squares: Array(9).fill(null), uses: new Set(), not: new Set(), low: 1, high: Infinity };
    for (const guess of guesses) {
      guess.marks.forEach((mark, i) => {
        const name = guess.squares[i];
        if (mark === "right" || mark === "empty") known.squares[i] = name;
        else if (mark === "filled") known.squares[i] ??= "?";
        if (mark === "right" || mark === "near") known.uses.add(name);
        else if (mark === "wrong") known.not.add(name);
      });
      if (guess.secretMakes >= 0) known.low = Math.max(known.low, guess.makes + guess.secretMakes);
      if (guess.secretMakes <= 0) known.high = Math.min(known.high, guess.makes + guess.secretMakes);
    }
    return known;
  };

  const makesText = ({ low, high }) => {
    if (low === high) return `Makes ${low}`;
    if (high === Infinity) return low > 1 ? `Makes ${low} or more` : "Makes ?";
    return `Makes ${low} to ${high}`;
  };

  const drawChips = (title, names, cls) => {
    const row = make("p", `cr-chips ${cls}`);
    row.append(make("b", "", title));
    for (const name of names) {
      const chip = make("span");
      chip.title = name;
      chip.append(picture(name), make("em", "", name));
      row.append(chip, " ");
    }
    return row;
  };

  const drawHint = (title, text, wait) => {
    const hint = make("p", text ? "cr-known" : "");
    hint.append(make("span", "", title), make("b", "", text || `after ${wait} more ${wait === 1 ? "miss" : "misses"}`));
    return hint;
  };

  const drawTable = (view) => {
    const answer = view.answer;
    const known = learn(view.guesses);
    const card = make("section", "cr-table");
    if (answer) card.append(make("h2", "", view.won ? `You got it: ${answer.item}!` : `It was ${answer.item}.`));
    else card.append(make("h2", "", "The secret recipe"));

    const bench = make("div", "cr-bench");
    const arrow = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    arrow.setAttribute("viewBox", "0 0 32 24");
    arrow.setAttribute("class", "cr-arrow");
    arrow.setAttribute("aria-hidden", "true");
    const shape = document.createElementNS("http://www.w3.org/2000/svg", "path");
    shape.setAttribute("d", "M0 8H17V1L31 12L17 23V16H0z");
    arrow.append(shape);
    const result = make("div", "cr-result");
    const slot = make("span", "cr-square");
    if (answer && PICTURES[answer.item]) slot.append(picture(answer.item));
    else slot.append(make("i", "", answer ? "★" : "?"));
    result.append(slot, make("span", "", answer ? `Makes ${answer.makes}` : makesText(known)));
    bench.append(drawGrid(answer ? answer.squares : known.squares), arrow, result);
    card.append(bench);

    if (answer) {
      const list = [...tally(answer.squares)].map(([name, count]) => `${count} ${name}`).join(", ");
      card.append(make("p", "cr-recipe", `${list}${answer.any ? " (in any order)" : ""}`));
      return card;
    }
    const hints = make("div", "cr-hints");
    hints.append(drawHint("Group", view.group, view.groupIn), drawHint("First letter", view.letter, view.letterIn));
    card.append(hints);
    if (known.uses.size) card.append(drawChips("It uses", known.uses, "cr-uses"));
    if (known.not.size) card.append(drawChips("It doesn't use", known.not, "cr-not"));
    return card;
  };

  // ---- the guesses -----------------------------------------------------------------------

  const drawGuesses = (view, fresh) => {
    const box = make("section", "cr-guesses");
    if (!view.guesses.length) return box;
    const key = make("p", "cr-key");
    for (const [mark, [sign, words]] of Object.entries(WORDS)) {
      const item = make("span");
      const square = make("i", `cr-square cr-${mark}`, sign);
      square.setAttribute("aria-hidden", "true");
      item.append(square, words);
      key.append(item, " ");
    }
    const list = make("ol");
    list.setAttribute("aria-label", "Your guesses, latest first");
    list.reversed = true;
    [...view.guesses].reverse().forEach((guess, at) => {
      const item = make("li", `${guess.right ? "cr-won" : ""} ${fresh && at === 0 ? "cr-fresh" : ""}`);
      const words = make("div", "cr-words");
      words.append(make("b", "", guess.item));
      const parts = make("ul");
      for (const [name, count] of tally(guess.squares)) {
        const marks = guess.marks.filter((_, i) => guess.squares[i] === name);
        const best = ["right", "near", "wrong"].find((mark) => marks.includes(mark));
        const part = make("li");
        const sign = make("span", `cr-sign cr-${best}`, WORDS[best][0]);
        sign.setAttribute("aria-hidden", "true");
        part.append(sign, make("span", "", `${count} ${name}`));
        parts.append(part);
      }
      words.append(parts);
      if (guess.any) words.append(make("small", "", "Any order works in the game, but not here."));
      if (!guess.right) {
        const than = { "-1": "The secret item makes fewer.", 0: "So does the secret item.", 1: "The secret item makes more." }[guess.secretMakes];
        words.append(make("small", "", `Makes ${guess.makes}. ${than}`));
      }
      item.append(drawGrid(guess.squares, guess.marks), words);
      list.append(item);
    });
    box.append(key, list);
    return box;
  };

  // ---- the game ------------------------------------------------------------------------------

  games.craft = {
    help: "Guess the secret Minecraft item. Name any item, and its recipe shows how close it is to the secret one, square by square.",
    day: "",
    made: 0, // guesses the last time it was drawn, and the hints then
    group: "",
    letter: "",
    typed: "",

    draw(root, view, play, state) {
      const sameDay = this.day === state.day;
      const counted = sameDay && view.guesses.length > this.made;
      const wasTyping = root.contains(document.activeElement);
      if (!sameDay || counted) this.typed = "";
      const { group: hadGroup, letter: hadLetter } = this;
      Object.assign(this, { day: state.day, made: view.guesses.length, group: view.group, letter: view.letter });

      const table = drawTable(view);
      const guesses = drawGuesses(view, counted);
      const note = make("p", "cr-legal", "Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.");
      if (view.answer) {
        root.replaceChildren(table, guesses, note);
        if (counted) table.scrollIntoView({ block: "start" });
        return;
      }
      root.replaceChildren(table, this.drawPicker(view, play), guesses, note);
      // On a phone, leave the box alone so the keyboard doesn't cover the new guess.
      if (sameDay && wasTyping && matchMedia("(pointer: fine)").matches) $("cr-input").focus({ preventScroll: true });
      if (!counted) return;
      const last = view.guesses.at(-1);
      const uses = [...tally(last.squares).keys()].filter((name) => last.marks.some((mark, i) => last.squares[i] === name && mark !== "wrong"));
      const news = [uses.length ? `Not ${last.item}, but the secret item uses ${uses.join(" and ")} too.` : `Not ${last.item}, and it has nothing in common with the secret item.`];
      if (view.group && !hadGroup) news.push(`Hint: it's in ${view.group}.`);
      if (view.letter && !hadLetter) news.push(`Hint: it starts with ${view.letter}.`);
      $("cr-hint").textContent = news.join(" ");
      guesses.querySelector(".cr-fresh").scrollIntoView({ block: "nearest" });
    },

    drawPicker(view, play) {
      const guessed = new Set(view.guesses.map((guess) => guess.item));
      const { not } = learn(view.guesses);
      const items = view.items.map(([name, also, group, makes, squares]) => {
        const recipe = squares.map((spot) => view.ingredients[spot]);
        return {
          name,
          makes,
          recipe,
          group: view.groups[group],
          exact: [plain(name), plain(also)],
          names: plain(`${name} ${also}`),
          inside: [...tally(recipe).keys()].map(plain),
          out: guessed.has(name) ? "Already guessed" : recipe.find((part) => not.has(part)) && `Uses ${recipe.find((part) => not.has(part))}`,
        };
      });
      const find = (text) => plain(text) && items.find((item) => item.exact.includes(plain(text)));

      const matches = (text) => {
        const named = items.filter((item) => fits(text, item.names));
        const starts = named.filter((item) => item.names.startsWith(text));
        const uses = items.filter((item) => item.inside.some((part) => fits(text, part)));
        const inGroup = items.filter((item) => fits(text, plain(item.group)));
        const found = [...new Set([...starts, ...named, ...uses, ...inGroup])];
        // Ones that can't be right go last, but the one they typed the start of stays on top.
        const good = found.filter((item) => !item.out || starts.includes(item));
        return [...good, ...found.filter((item) => !good.includes(item))];
      };

      const picker = make("div", "cr-picker");
      const label = make("label", "", "What is it? ");
      label.htmlFor = "cr-input";
      label.append(make("span", "", `Guess ${view.guesses.length + 1} of ${view.max}`));
      const input = make("input");
      input.id = "cr-input";
      input.type = "text";
      input.maxLength = 60;
      input.placeholder = "Item or ingredient";
      input.autocomplete = "off";
      input.spellcheck = false;
      input.enterKeyHint = "go";
      input.setAttribute("autocorrect", "off");
      input.setAttribute("aria-describedby", "cr-hint");
      input.value = this.typed;
      const go = make("button", "main", "Guess");
      go.type = "button";
      const list = make("ul", "cr-found");
      list.setAttribute("aria-label", "Matching items");
      const hint = make("p", "cr-hint");
      hint.id = "cr-hint";
      hint.setAttribute("role", "status");

      const pick = (item) => {
        this.typed = input.value = item.name;
        list.replaceChildren();
        const parts = [...tally(item.recipe)].map(([name, count]) => `${count} ${name}`).join(", ");
        hint.textContent = guessed.has(item.name) ? `You already guessed ${item.name}.` : `${item.name}: ${parts}`;
        go.focus({ preventScroll: true });
      };

      const search = () => {
        const text = plain(input.value);
        let found = text ? matches(text) : [];
        if (text && !found.length && VARIANTS.test(text)) found = matches(text.replace(VARIANTS, ""));
        list.scrollTop = 0;
        list.replaceChildren(
          ...found.slice(0, SHOWN).map((item) => {
            const button = make("button", item.out ? "cr-out" : "");
            button.type = "button";
            const words = make("span", "cr-label");
            words.append(make("b", "", item.name), make("small", "", item.out ? `✗ ${item.out}` : item.group));
            const recipe = drawGrid(item.recipe);
            button.append(recipe, words);
            button.addEventListener("click", () => pick(item));
            const row = make("li");
            row.append(button);
            return row;
          }),
        );
        const more = found.length - SHOWN;
        if (text && !found.length) hint.textContent = "Nothing like that in this game. Try another one!";
        else hint.textContent = more > 0 ? `${more} more. Keep typing!` : "";
        return found;
      };

      const guess = () => {
        const item = find(input.value);
        if (!item) hint.textContent = input.value.trim() ? "Pick an item from the list first." : "Type an item first.";
        else if (guessed.has(item.name)) hint.textContent = `You already guessed ${item.name}.`;
        else return play({ item: item.name });
        input.focus();
      };

      input.addEventListener("input", () => {
        this.typed = input.value;
        search();
      });
      input.addEventListener("focus", () => {
        // On a phone, make room above the keyboard for the list, once the keyboard has opened.
        if (matchMedia("(pointer: coarse)").matches) setTimeout(() => picker.scrollIntoView({ block: "start" }), 300);
      });
      go.addEventListener("click", guess);
      // Tapping a button keeps the keyboard open, so nothing moves out from under the finger.
      for (const element of [go, list]) element.addEventListener("mousedown", (event) => event.preventDefault());
      picker.addEventListener("keydown", (event) => {
        const buttons = [...list.querySelectorAll("button")];
        const at = buttons.indexOf(event.target);
        if (event.key === "Enter" && event.target === input) {
          if (event.isComposing) return;
          const found = find(input.value) ? [] : search();
          found.length ? pick(found[0]) : guess();
        } else if (event.key === "ArrowDown" && event.target !== go && buttons.length) {
          (buttons[at + 1] ?? buttons[at]).focus();
        } else if (event.key === "ArrowUp" && at >= 0) {
          (buttons[at - 1] ?? input).focus();
        } else if (event.key === "Escape" && buttons.length) {
          input.focus();
          list.replaceChildren();
        } else return;
        event.preventDefault();
      });

      const box = make("div", "cr-box");
      box.append(input, go);
      picker.append(label, box, list, hint);
      return picker;
    },

    // Start typing anywhere and it goes in the box.
    key(event) {
      const input = $("cr-input");
      if (input && event.target !== input && /^\p{L}$/u.test(event.key)) input.focus();
    },
  };

  // ---- pictures ----------------------------------------------------------------------------------
  // Each is a list of shapes on a 32 by 32 square. The functions make things that look alike,
  // like cube("#7d7d7d") for a gray block, so a new ingredient is usually one short line.

  // Mixes some white or black into a color.
  const mix = (color, other, amount) =>
    `#${[1, 3, 5]
      .map((at) => Math.round(parseInt(color.slice(at, at + 2), 16) * (1 - amount) + other * amount))
      .map((value) => value.toString(16).padStart(2, "0"))
      .join("")}`;
  const light = (color, amount = 0.3) => mix(color, 255, amount);
  const dark = (color, amount = 0.25) => mix(color, 0, amount);

  const fill = (color, d) => ({ d, fill: color });
  const line = (color, width, d) => ({ d, fill: "none", stroke: color, "stroke-width": width, "stroke-linecap": "round", "stroke-linejoin": "round" });
  const dot = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0z`;

  // The sides of a cube, for drawing on: each is 10 by 10, from its top left corner.
  const SIDES = { top: "matrix(1.3 .65 -1.3 .65 16 3)", left: "matrix(1.3 .65 0 1.35 3 9.5)", right: "matrix(1.3 -.65 0 1.35 16 16)" };
  const on = (sides, ...parts) => sides.split(" ").flatMap((side) => parts.map((part) => ({ ...part, transform: SIDES[side] })));
  const ALL = "top left right";
  const FRONT = "left right";
  const cube = (color, extra = [], top = light(color, 0.18)) => [
    fill(top, "M16 3L29 9.5L16 16L3 9.5z"),
    fill(color, "M3 9.5L16 16V29.5L3 23z"),
    fill(dark(color, 0.2), "M29 9.5L16 16V29.5L29 23z"),
    ...extra,
  ];
  const slab = (color, height = 6) => {
    const y = 23 - height;
    return [
      fill(light(color, 0.18), `M16 ${y - 6.5}L29 ${y}L16 ${y + 6.5}L3 ${y}z`),
      fill(color, `M3 ${y}L16 ${y + 6.5}V29.5L3 23z`),
      fill(dark(color, 0.2), `M29 ${y}L16 ${y + 6.5}V29.5L29 23z`),
    ];
  };
  // Patterns for the sides of a cube
  const BRICKS = "M0 2.5H10M0 5H10M0 7.5H10M5 0V2.5M2 2.5V5M8 2.5V5M5 5V7.5M2 7.5V10M8 7.5V10";
  const TILES = "M0 5H10M5 0V5M2 5V10M8 5V10";
  const BOARDS = "M0 2.5H10M0 5H10M0 7.5H10M3 0V2.5M7 2.5V5M4 5V7.5M8 7.5V10";
  const STONES = "M1 1h3v2H1zM5.5 1H9v3H5.5zM1 4.5h3V7H1zM5.5 5.5h2v2h-2zM8.5 5.5h1V9h-1zM1 8.2h2v1H1zM4.5 8.5h3v1h-3z";
  const SPECKS = "M1.5 2h1.2v1H1.5zM6 1h1.2v1H6zM4 4.5h1.2v1H4zM8 4h1.2v1H8zM1 7h1.2v1H1zM6 7.5h1.2v1H6zM3.5 8.5h1.2v1H3.5z";
  const SHINE = "M1.5 5L5 1.5M1.5 8.5L4 6";

  const bar = (color) => [
    fill(light(color, 0.15), "M3 17L19 9L29 13L13 21z"),
    fill(color, "M3 17L13 21V27L3 23z"),
    fill(dark(color), "M13 21L29 13V19L13 27z"),
    fill(light(color, 0.5), "M8 16.8L19 11.3L24 13.3L13 18.8z"),
  ];
  const brick = (color) => [
    fill(light(color, 0.2), "M3 15L19 7L29 11L13 19z"),
    fill(color, "M3 15L13 19V27L3 23z"),
    fill(dark(color), "M13 19L29 11V19L13 27z"),
    fill(dark(color, 0.12), "M10 13.5l2-1 1.5.6-2 1zM18 11.5l2-1 1.5.6-2 1z"),
  ];
  const nugget = (color) => [
    fill(color, "M9 17L14 11L21 12L24 18L19 23L11 22z"),
    fill(light(color, 0.5), "M9 17L14 11L16 16L12 19z"),
    fill(dark(color), "M24 18L19 23L11 22L17 19z"),
  ];
  const dust = (color) => [
    fill(color, "M3 26Q6 17 12 15Q15 9 19 14Q26 17 29 26z"),
    fill(light(color, 0.45), `${dot(13, 18, 1.4)}${dot(18, 15, 1.2)}${dot(9, 23, 1.3)}${dot(21, 21, 1.4)}${dot(7, 13, 1.1)}`),
    fill(dark(color), `${dot(16, 23, 1.4)}${dot(24, 24, 1.3)}${dot(12, 21.5, 1)}${dot(25, 14, 1.1)}`),
  ];
  const lump = (color) => [
    fill(color, "M4 19L6 12L14 6L24 9L28 18L21 27L9 25z"),
    fill(light(color, 0.35), "M6 12L14 6L17 14L11 18z"),
    fill(dark(color, 0.35), "M21 27L9 25L11 18L20 19z"),
    fill(light(color, 0.12), "M14 6L24 9L20 19L17 14z"),
  ];
  const shard = (color) => [
    fill(color, "M20 3L26 11L14 29L7 22z"),
    fill(light(color, 0.45), "M20 3L15 21L7 22z"),
    fill(dark(color), "M26 11L14 29L15 21z"),
  ];
  const ball = (color, ...extra) => [
    fill(dark(color), dot(16, 16, 11)),
    fill(color, dot(15, 15, 10)),
    fill(light(color, 0.6), dot(11.5, 11, 2.8)),
    ...extra,
  ];
  const rod = (color) => [line(dark(color, 0.35), 5.5, "M7 26L25 6"), line(color, 3.2, "M7 26L25 6"), line(light(color, 0.4), 1, "M8 24L24 6.5")];
  const torch = (flame, stem = "#8a5a2b") => [
    line(dark(stem, 0.3), 5.5, "M16 28V14"),
    line(stem, 3.5, "M16 28V14"),
    fill(flame, "M16 2Q23 9 21 14Q19 17 16 17Q13 17 11 14Q9 9 16 2z"),
    fill(light(flame, 0.65), "M16 8Q19 11 18 14Q16 16 14 14Q13 11 16 8z"),
  ];
  const mushroom = (cap, spots) => [
    fill("#e6d9bf", "M12.5 16H19.5L20.5 28H11.5z"),
    fill(cap, "M3 18Q4 5 16 5Q28 5 29 18z"),
    fill(spots, `${dot(11, 11, 2)}${dot(19, 9.5, 1.7)}${dot(23, 14, 1.8)}${dot(15, 15, 1.3)}`),
  ];
  const bucket = (inside) => [
    line("#6b7278", 1.8, "M5 9Q16-3 27 9"),
    fill("#b9c0c5", "M5 9H27L23.5 28H8.5z"),
    fill("#8c949a", "M20 9H27L23.5 28H18z"),
    fill("#5d646a", "M5 9a11 3.5 0 0 1 22 0a11 3.5 0 0 1-22 0z"),
    fill(inside, "M7.5 9a8.5 2.3 0 0 1 17 0a8.5 2.3 0 0 1-17 0z"),
  ];
  const sac = (color, shine) => [
    fill(color, "M13 5H19L18 10Q27 14 26 22Q24 29 16 29Q8 29 6 22Q5 14 14 10z"),
    fill(shine, `${dot(12, 18, 2.2)}${dot(19, 22, 1.5)}`),
    line(dark(color, 0.4), 2, "M13 10H19"),
  ];
  const skin = (color) => [
    fill(dark(color), "M4 6L11 8H21L28 6L25 15L28 27L20 25H12L4 27L7 15z"),
    fill(color, "M6 8L11 10H21L26 8L23 15L26 25L20 23H12L6 25L9 15z"),
    line(light(color, 0.35), 1.2, "M12 13H20M12 17H18"),
  ];
  const paper = (color, ...extra) => [fill(dark(color, 0.3), "M7 3H26V29H7z"), fill(color, "M6 2.5H25V28H6z"), ...extra];
  const book = (cover, ...extra) => [
    fill(dark(cover, 0.35), "M6 4H25V28H6z"),
    fill("#f4ecd8", "M8 22H25V26H8z"),
    fill(cover, "M6 4H25V22H9Q6 22 6 25z"),
    line(light(cover, 0.45), 1.3, "M12 9H20M12 13H18"),
    ...extra,
  ];
  const scute = (color) => [
    fill(dark(color), "M16 3L27 9V21L16 29L5 21V9z"),
    fill(color, "M16 5L25 10V20L16 27L7 20V10z"),
    fill(light(color, 0.3), "M16 9L21 12V18L16 22L11 18V12z"),
  ];
  const cart = (...inside) => [
    ...inside,
    fill("#8c949a", "M3 13H29L26 25H6z"),
    fill("#b9c0c5", "M3 11H29V14.5H3z"),
    line("#6b7278", 1.2, "M11 16L12 24M16 16V24M21 16L20 24"),
    fill("#3c4247", dot(10, 27, 2.8) + dot(22, 27, 2.8)),
    fill("#a5adb3", dot(10, 27, 1) + dot(22, 27, 1)),
  ];

  // Tools and armor, for showing the answer
  const handle = (d) => [line("#5e3b19", 4.5, d), line("#9a6a37", 2.5, d)];
  const head = (color, d) => [{ ...fill(color, d), stroke: dark(color, 0.45), "stroke-width": 1.3, "stroke-linejoin": "round" }];
  const TOOLS = {
    Pickaxe: (color) => [...handle("M7 27L21 11"), ...head(color, "M8 6Q22 2 27 9Q31 15 26 25L23 24Q25 15 21 11Q17 7 8 9z")],
    Axe: (color) => [...handle("M8 28L20 8"), ...head(color, "M14 6L20 3L24 6Q29 9 28 17L22 17Q20 14 16 13z")],
    Shovel: (color) => [...handle("M6 27L18 14"), ...head(color, "M16 11Q19 4 27 5Q28 13 21 16z")],
    Hoe: (color) => [...handle("M8 28L20 9"), ...head(color, "M10 5L23 5L26 11L22 13L19 9H10z")],
    Sword: (color) => [...handle("M5 27L10 22"), ...head(color, "M10 18L25 3H29V7L14 22z"), line("#5e3b19", 3, "M8 17L15 24")],
    Spear: (color) => [...handle("M4 28L21 11"), ...head(color, "M18 9L28 4L23 14L20 13z")],
    Helmet: (color) => head(color, "M5 24V15Q5 6 16 6Q27 6 27 15V24H21V17H11V24z"),
    Chestplate: (color) => head(color, "M4 8L11 5Q16 10 21 5L28 8V15H24V27H8V15H4z"),
    Leggings: (color) => head(color, "M8 4H24L25 28H18L16 13L14 28H7z"),
    Boots: (color) => head(color, "M7 7H13V19H15V26H4V20L7 18zM19 7H25V18L28 20V26H17V19H19z"),
  };
  const METALS = { Wooden: "#b98a4e", Stone: "#8f8f8f", Copper: "#d9774f", Iron: "#dfe3e6", Golden: "#f7cf3e", Diamond: "#57dcd3" };

  const WOOD = "#b98a4e";
  const wood = (color) => cube(color, on(ALL, line(dark(color, 0.35), 0.5, BOARDS)));
  const chest = (color) => cube(color, [...on(FRONT, line(dark(color, 0.45), 0.8, "M0 4H10M.4 .4H9.6V9.6H.4z")), fill("#e9edf0", "M14.5 18.5l1.5.8 1.5-.8v4l-1.5.8-1.5-.8z")]);
  const stone = (color, d = SPECKS) => cube(color, on(ALL, fill(dark(color, 0.18), d)));
  const bricks = (color, mortar = dark(color, 0.35), d = BRICKS) => cube(color, on(ALL, line(mortar, 0.7, d)));
  const metal = (color) => cube(color, on(ALL, line(light(color, 0.55), 0.7, "M1 1H9V9H1z")));
  const ice = (color) => cube(color, on(ALL, line(light(color, 0.7), 0.7, SHINE)));

  const PICTURES = {
    // blocks
    Planks: wood(WOOD),
    Log: cube("#6d4a26", [...on(FRONT, line("#4c3115", 0.7, "M2 0V10M5 0V10M8 0V10")), ...on("top", line("#8a6233", 0.7, "M3.5 3.5H6.5V6.5H3.5zM1.5 1.5H8.5V8.5H1.5z"))], "#c79a5b"),
    "Stripped Log": cube("#bf9354", [...on(FRONT, line("#9c7238", 0.5, "M2 0V10M5 0V10M8 0V10")), ...on("top", line("#a57c42", 0.7, "M3.5 3.5H6.5V6.5H3.5zM1.5 1.5H8.5V8.5H1.5z"))], "#d8b377"),
    "Wooden Slab": slab(WOOD),
    "Stone Slab": slab("#8a8a8a"),
    "Smooth Stone Slab": [...slab("#a9a9a9"), line("#7c7c7c", 1, "M3 20L16 26.5L29 20")],
    "Stone Pressure Plate": slab("#8a8a8a", 2.5),
    Stone: stone("#8a8a8a"),
    "Smooth Stone": cube("#a9a9a9", on(ALL, line("#7c7c7c", 0.8, "M.4 .4H9.6V9.6H.4z"))),
    Cobblestone: cube("#6f6f6f", on(ALL, fill("#a0a0a0", STONES))),
    "Stone Bricks": bricks("#8a8a8a", "#565656", TILES),
    "Chiseled Stone Bricks": cube("#8a8a8a", on(ALL, line("#565656", 0.9, "M.5 .5H9.5V9.5H.5zM3 3H7V7H3z"))),
    Bricks: bricks("#a5543e", "#d9c3b5"),
    "Nether Bricks": bricks("#4a2028", "#1f0b10"),
    Diorite: cube("#d6d6d6", on(ALL, fill("#8f8f8f", SPECKS))),
    Dirt: stone("#8a5f3e"),
    Gravel: cube("#857d7a", on(ALL, fill("#b5aca8", SPECKS), fill("#5c5552", "M4 1.5h1v1H4zM8 2h1v1H8zM2 5h1v1H2zM6 5.5h1v1H6zM8.5 8h1v1h-1z"))),
    Sand: cube("#e0d29a", on(ALL, fill("#c4b377", SPECKS))),
    Sandstone: cube("#dccb8d", on(FRONT, line("#b59f5c", 0.8, "M0 2H10M0 8H10"), line("#c9b673", 0.5, "M1 5H5M6 6H9"))),
    Mud: cube("#4b4148", on(ALL, line("#6d6068", 0.8, "M1 3H4M6 5H9M2 8H5"))),
    "Packed Mud": cube("#94694a", on(ALL, line("#c69a6c", 0.6, "M1 2L3 3M6 1L8 2M3 6L5 5M7 7L9 6M1 9L3 8"))),
    "Soul Sand": cube("#5a4334", on(ALL, fill("#33241a", "M2 2h2v1.5H2zM6 2h2v1.5H6zM3.5 5.5h3V8h-3z"))),
    "End Stone": cube("#dfe0a3", on(ALL, fill("#b7b877", SPECKS))),
    Obsidian: cube("#241a38", on(ALL, line("#5a4584", 0.8, "M1 3L4 1M5 6L9 4M2 9L4 7.5"))),
    "Crying Obsidian": cube("#241a38", [...on(ALL, line("#9a3df0", 1, "M1 3L4 1M5 6L9 4M2 9L4 7.5")), fill("#c58bff", "M9 20q2 3 0 4.5q-2-1.5 0-4.5zM22 17q2 3 0 4.5q-2-1.5 0-4.5z")]),
    Glass: cube("#c4e6ee", on(ALL, line("#ffffff", 0.9, "M.5 .5H9.5V9.5H.5z"), line("#ffffff", 0.8, SHINE))),
    Glowstone: cube("#c98f3c", on(ALL, fill("#ffe48a", STONES))),
    Ice: ice("#9cc4f7"),
    "Packed Ice": ice("#6f9fe6"),
    "Snow Block": cube("#e9f3f6", on(FRONT, line("#c4d8df", 0.6, "M1 4H4M6 7H9"))),
    Terracotta: cube("#a3614a"),
    Wool: cube("#eceff0", on(ALL, line("#c3cacc", 0.8, "M1 2.5Q3 1 5 2.5T9 2.5M1 5.5Q3 4 5 5.5T9 5.5M1 8.5Q3 7 5 8.5T9 8.5"))),
    "Hay Bale": cube("#d9b02c", [...on(FRONT, line("#b3891a", 0.5, "M2 0V10M5 0V10M8 0V10"), line("#a33c22", 1.1, "M0 3H10M0 7H10")), ...on("top", line("#b3891a", 0.6, "M3 3H7V7H3zM1 1H9V9H1z"))]),
    Pumpkin: [...cube("#e08a1e", on(FRONT, line("#b3660f", 0.8, "M2.5 0V10M5 0V10M7.5 0V10"))), fill("#5f7a2a", "M14 5h4v6h-4z")],
    "Carved Pumpkin": [...cube("#e08a1e", on("right", line("#b3660f", 0.8, "M2.5 0V10M5 0V10M7.5 0V10"))), ...on("left", fill("#3b2208", "M1.5 2H4V4.5H1.5zM6 2H8.5V4.5H6zM1.5 6H8.5V8H7V7.2H5.5V8.5H4V7.2H3V8H1.5z")), fill("#5f7a2a", "M14 5h4v6h-4z")],
    "Block of Iron": metal("#d5dade"),
    "Block of Copper": metal("#cf6f47"),
    "Block of Quartz": metal("#e6dfd6"),
    "Block of Gold": metal("#f3c62f"),
    "Block of Diamond": metal("#57dcd3"),
    "Block of Emerald": metal("#2cc25e"),
    "Block of Redstone": metal("#c3200f"),
    "Block of Coal": metal("#2b2b2b"),
    "Block of Lapis Lazuli": metal("#2650b5"),
    "Block of Netherite": metal("#4c4347"),
    "Block of Amethyst": metal("#8b62c9"),

    // things that are crafted from something else first
    "Crafting Table": cube("#a06c37", [...on("top", line("#5b3a18", 0.9, "M.5 .5H9.5V9.5H.5zM3.5 .5V9.5M6.5 .5V9.5M.5 3.5H9.5M.5 6.5H9.5")), ...on("left", line("#e2e6e8", 1.2, "M3 2V7M2 2H4M7 2V7")), ...on("right", line("#5b3a18", 1.2, "M3 2V7M6 3H8V7"))]),
    Furnace: cube("#7d7d7d", [...on("left", fill("#262626", "M2 5H8V9H2z"), fill("#ff9a2e", "M3 9V7L4 8L5 6L6 8L7 7V9z"), line("#565656", 0.8, "M2 2.5H8")), ...on("right", fill("#626262", SPECKS))]),
    Dropper: cube("#7d7d7d", [...on("left", fill("#262626", "M3 3H7V7H3z"), line("#5a5a5a", 0.8, "M2 2H8V8H2z")), ...on("right", fill("#626262", SPECKS))]),
    Chest: chest("#a8742f"),
    Bookshelf: cube(WOOD, on(FRONT, fill("#5b3a18", "M1 1H9V4.5H1zM1 5.5H9V9H1z"), fill("#b03a2e", "M1.5 1.5H3V4.5H1.5zM6 6H7.5V9H6z"), fill("#2f7a4f", "M3.5 2H5V4.5H3.5zM2 6.5H3.5V9H2z"), fill("#3560a8", "M6 1.5H7.5V4.5H6zM4 6H5.5V9H4z"))),
    TNT: cube("#d33a26", [...on(FRONT, fill("#f3efe6", "M0 3.5H10V6.7H0z"), line("#262626", 0.7, "M1.5 4.2H3.3M2.4 4.2V6M4 6V4.2L6 6V4.2M6.8 4.2H8.6M7.7 4.2V6")), line("#3a3a3a", 1.5, "M16 9V4L19 2")]),
    Piston: cube("#7d7d7d", on(FRONT, fill(WOOD, "M0 0H10V3H0z"), line("#5b3a18", 0.5, "M0 3H10"), fill("#626262", "M2 5h2v1.5H2zM6 7h2v1.5H6z")), "#c99c5e"),
    Hopper: [fill("#4a4f53", "M3 6H29V14L21 20V24H18V28H14V24H11V20L3 14z"), fill("#2a2d30", "M6 6H26V9H6z"), fill("#6b7278", "M3 14L11 20H21L29 14L27 14L20 18H12L5 14z")],
    "Sculk Sensor": [...slab("#0d2c36", 9), line("#2fd4d8", 2, "M9 13Q6 9 8 4M23 13Q26 9 24 4"), fill("#2fd4d8", dot(16, 17, 1.5) + dot(10, 23, 1) + dot(22, 23, 1))],
    "Heavy Core": [fill("#4b5663", "M16 7L25 11.5L16 16L7 11.5z"), fill("#39424d", "M7 11.5L16 16V26L7 21.5z"), fill("#2a313a", "M25 11.5L16 16V26L25 21.5z"), fill("#8b9bb0", "M10 15l3 1.5v3L10 18zM22 15l-3 1.5v3l3-1.5z")],
    "Item Frame": [fill("#7a5126", "M4 4H28V28H4z"), fill("#b98a4e", "M6 6H26V26H6z"), fill("#7a5126", "M8 8H24V24H8z"), fill("#c98f5c", "M9.5 9.5H22.5V22.5H9.5z")],
    "Iron Chain": [line("#5a6370", 3, "M12 4H20V12H12zM12 20H20V28H12z"), line("#8b95a3", 3, "M16 9V23")],
    "Tripwire Hook": [fill(WOOD, "M12 3H20V29H12z"), fill("#7a5126", "M18 3H20V29H18z"), line("#8c949a", 3, "M16 13V20Q16 25 21 24Q25 23 24 19")],
    Torch: torch("#ffa726"),
    "Redstone Torch": torch("#e0281a"),
    "Soul Torch": torch("#2fc7d6"),
    "Copper Torch": torch("#4fc26b"),
    Lantern: [line("#4b535c", 2, "M12 8Q12 3 16 3Q20 3 20 8"), fill("#4b535c", "M9 8H23V11H9zM8 24H24V28H8z"), fill("#ffb52e", "M10 11H22V24H10z"), fill("#ffe9a0", "M13 14H19V21H13z")],
    Bow: [line("#5e3b19", 5, "M8 5Q28 4 27 24"), line("#a8733c", 2.8, "M8 5Q28 4 27 24"), line("#f0f0f0", 1.3, "M8 5L27 24")],
    Arrow: [...handle("M7 25L22 10"), fill("#595f64", "M20 7L28 4L25 12z"), fill("#e9edf0", "M3 25L8 20L12 24L7 29z")],
    "Fishing Rod": [...handle("M5 28L24 5"), line("#e4e4e4", 1.2, "M24 5V22"), line("#c0392b", 2.2, "M24 22V25"), line("#7b8288", 1.3, "M24 25Q24 29 20.5 27")],
    Compass: [fill("#6b7278", dot(16, 16, 13)), fill("#e8ebed", dot(16, 16, 10)), fill("#d1301f", "M16 6.5L19 16H13z"), fill("#4b535c", "M16 25.5L13 16H19z")],
    Clock: [fill("#c79312", dot(16, 16, 13)), fill("#ffe27a", dot(16, 16, 10)), line("#4a3405", 2.2, "M16 9V16L21 19")],
    Minecart: cart(),
    "Minecart with Chest": cart(fill("#a8742f", "M7 2H25V12H7z"), line("#5b3a18", 1.2, "M7 6H25"), fill("#e9edf0", "M14.5 5H17.5V9H14.5z")),
    "Minecart with Furnace": cart(fill("#7d7d7d", "M7 2H25V12H7z"), fill("#262626", "M11 5H21V12H11z"), fill("#ff9a2e", "M12 12V9L14 11L16 7L18 11L20 9V12z")),
    "Minecart with Hopper": cart(fill("#4a4f53", "M6 3H26V12H6z"), fill("#2a2d30", "M9 3H23V7H9z")),
    "Minecart with TNT": cart(fill("#d33a26", "M7 2H25V12H7z"), fill("#f3efe6", "M7 5H25V9H7z")),
    Boat: [fill("#7a5126", "M2 13L7 25H25L30 13L25 17H7z"), fill("#b98a4e", "M2 13L7 17H25L30 13L27 21H5z"), ...handle("M9 21L20 5")],
    Bowl: [fill("#7a5126", "M4 14H28Q27 26 16 26Q5 26 4 14z"), fill("#4c3115", "M4 14a12 3.5 0 0 1 24 0a12 3.5 0 0 1-24 0z"), fill("#a8733c", "M7 19Q9 24 15 25Q8 25 7 19z")],

    // metals and gems
    "Iron Ingot": bar("#c9ced2"),
    "Gold Ingot": bar("#f3c62f"),
    "Copper Ingot": bar("#d9774f"),
    "Netherite Ingot": bar("#564b50"),
    Brick: brick("#b3573f"),
    "Nether Brick": brick("#4a2028"),
    "Iron Nugget": nugget("#c9ced2"),
    "Gold Nugget": nugget("#f3c62f"),
    "Copper Nugget": nugget("#d9774f"),
    Diamond: [fill("#3fc9c1", "M8 6H24L30 13L16 28L2 13z"), fill("#a8f5ee", "M8 6L11 13H2z"), fill("#7deae2", "M8 6H24L21 13H11z"), fill("#2a9e98", "M24 6L30 13H21zM21 13L16 28L30 13z"), fill("#5fdad2", "M11 13H21L16 28z")],
    Emerald: [fill("#1f9c48", "M11 3H21L26 10V22L21 29H11L6 22V10z"), fill("#6ff09b", "M11 3H21L18 10H12zM6 10L11 3L12 10L12 22L6 22z"), fill("#2cc25e", "M12 10H20V22H12z")],
    "Lapis Lazuli": [...lump("#2650b5"), fill("#e8c95a", dot(13, 14, 0.9) + dot(19, 21, 1) + dot(22, 14, 0.8))],
    "Nether Quartz": shard("#e3d8ce"),
    "Amethyst Shard": shard("#9a6be0"),
    "Echo Shard": shard("#12525e"),
    Flint: shard("#4a4a4a"),
    "Prismarine Shard": shard("#5fa899"),
    "Prismarine Crystals": [fill("#8fd0c2", "M9 5L14 9L10 17L5 12z"), fill("#d8f5ee", "M20 9L26 12L22 20L16 16z"), fill("#5fa899", "M11 19L17 21L14 28L8 26z"), fill("#ffffff", "M9 5L10 17L5 12zM20 9L22 20L16 16z")],
    "Netherite Scrap": lump("#6b4b3c"),
    Coal: lump("#333336"),
    "Nether Star": [fill("#b9c2e6", "M16 1L20 12L31 16L20 20L16 31L12 20L1 16L12 12z"), fill("#ffffff", "M16 6L18.5 13.5L26 16L18.5 18.5L16 26L13.5 18.5L6 16L13.5 13.5z")],

    // dusts and dyes
    "Redstone Dust": dust("#cf1f10"),
    "Glowstone Dust": dust("#f2b93b"),
    Gunpowder: dust("#6d6d6d"),
    "Blaze Powder": dust("#f08a1c"),
    Sugar: dust("#e6edf2"),
    "Bone Meal": dust("#dcd8c5"),
    Dye: [...dust("#d6459a"), fill("#3b82d6", dot(9, 22, 2)), fill("#4fb04a", dot(22, 23, 2)), fill("#f2c12e", dot(16, 18, 2))],
    "Black Dye": dust("#2c2a30"),

    // from animals and monsters
    Stick: rod("#9a6a37"),
    "Blaze Rod": rod("#f5a623"),
    "Breeze Rod": rod("#8fa8e8"),
    Bone: [line("#a9a48e", 6, "M9 23L23 9"), fill("#a9a48e", dot(7, 21, 4) + dot(11, 25, 4) + dot(21, 7, 4) + dot(25, 11, 4)), line("#efebd8", 3.5, "M9 23L23 9"), fill("#efebd8", dot(7, 21, 2.8) + dot(11, 25, 2.8) + dot(21, 7, 2.8) + dot(25, 11, 2.8))],
    String: [line("#8f969b", 3.4, "M6 25Q3 15 12 16T21 10T26 5M6 25Q13 29 17 22T27 18"), line("#f4f6f7", 1.9, "M6 25Q3 15 12 16T21 10T26 5M6 25Q13 29 17 22T27 18")],
    Leather: skin("#b5652f"),
    "Rabbit Hide": skin("#c9a877"),
    Feather: [fill("#b9c2c8", "M6 27Q6 8 27 4Q27 22 10 24z"), fill("#f2f5f7", "M8 23Q9 9 27 4Q24 17 8 23z"), line("#7f8a91", 1.3, "M5 28L20 11")],
    Honeycomb: [fill("#c9760f", "M9 5H17L21 11L17 17H9L5 11z"), fill("#f5a623", "M10.5 7.5H15.5L18 11L15.5 14.5H10.5L8 11z"), fill("#c9760f", "M16 15H24L28 21L24 27H16L12 21z"), fill("#f5a623", "M17.5 17.5H22.5L25 21L22.5 24.5H17.5L15 21z")],
    "Honey Bottle": [fill("#8a5a2b", "M13 2H19V6H13z"), fill("#dcecf0", "M12 6H20V10Q26 13 26 20Q26 29 16 29Q6 29 6 20Q6 13 12 10z"), fill("#f5a623", "M8 18H24Q25 27 16 27Q7 27 8 18z")],
    "Milk Bucket": bucket("#ffffff"),
    Bucket: bucket("#7d858b"),
    Egg: [fill("#c9b98f", "M16 3Q26 12 25 20Q24 29 16 29Q8 29 7 20Q6 12 16 3z"), fill("#f0e6c8", "M15 5Q23 13 22.5 20Q21 27 15 27Q9 27 9 20Q8 12 15 5z")],
    Slimeball: ball("#7bc96a"),
    Snowball: ball("#e6f1f5"),
    "Clay Ball": ball("#9ba3b5"),
    "Ender Pearl": ball("#1f7a68", fill("#0c3d35", dot(18, 18, 3.5))),
    "Eye of Ender": ball("#4fae6d", fill("#d6f29a", "M7 16Q16 8 25 16Q16 24 7 16z"), fill("#123b26", "M16 11Q18.5 16 16 21Q13.5 16 16 11z")),
    "Magma Cream": ball("#d9772b", fill("#f7d65a", dot(19, 18, 3) + dot(12, 20, 2) + dot(19, 11, 1.7))),
    "Heart of the Sea": ball("#2e8fd6", line("#c8f0ff", 1.6, "M10 18Q13 14 16 18T22 18M11 13Q14 10 17 13T22 12")),
    "Ghast Tear": [fill("#a9bcc4", "M16 3Q26 17 25 21Q23 29 16 29Q9 29 7 21Q6 17 16 3z"), fill("#eaf4f7", "M15.5 6Q23 17 22.5 21Q21 26.5 15.5 26.5Q10 26.5 9.5 21Q9 17 15.5 6z")],
    "Spider Eye": ball("#a3223a", fill("#4d0d1a", dot(18, 17, 4)), fill("#e9708a", dot(19.5, 15.5, 1.4))),
    "Ink Sac": sac("#34303c", "#6f6880"),
    "Glow Ink Sac": sac("#1f8f8a", "#a5fff0"),
    "Nautilus Shell": [fill("#b8683c", dot(16, 16, 12)), line("#f4dcc3", 2.6, "M16 17Q18 14 15 13Q10 13 11 18Q13 24 20 21Q26 16 21 9")],
    "Shulker Shell": [fill("#6b4a6b", "M4 22Q4 6 16 6Q28 6 28 22z"), fill("#946b94", "M7 19Q8 8.5 16 8.5Q24 8.5 25 19z"), fill("#4b314b", "M4 22H28V26H4z")],
    "Turtle Scute": scute("#4caf50"),
    "Armadillo Scute": scute("#b98070"),
    "Cooked Rabbit": [fill("#7a4318", "M5 20Q5 9 16 8Q26 8 27 17Q27 26 16 26Q7 27 5 20z"), fill("#b8702f", "M8 18Q9 11 16 10.5Q24 11 24 17Q23 21 16 21Q9 22 8 18z"), line("#efe3cd", 3, "M25 11L29 7")],

    // from plants
    Wheat: [line("#a8811a", 2, "M8 29L16 14M16 29V13M24 29L17 14"), fill("#e3b92f", "M16 2Q20 6 16 13Q12 6 16 2zM8 6Q13 8 12.5 16Q7 13 8 6zM24 6Q19 8 19.5 16Q25 13 24 6z"), line("#7a4f1c", 2, "M11 23H21")],
    Paper: paper("#f3f0e6", line("#b9b3a0", 1.2, "M10 8H21M10 12H21M10 16H18M10 20H20")),
    Book: book("#8b4a2b"),
    "Book and Quill": book("#8b4a2b", fill("#f2f5f7", "M17 17Q19 6 30 3Q29 15 19 19z"), line("#59636a", 1.2, "M16 21L25 9")),
    "Sugar Cane": [line("#4d8a36", 3.6, "M10 29V7M16 29V3M22 29V9"), line("#9ad476", 1.8, "M10 29V7M16 29V3M22 29V9"), line("#4d8a36", 1.3, "M8.5 14H11.5M14.5 10H17.5M14.5 20H17.5M20.5 17H23.5")],
    Bamboo: [line("#4f7a1c", 5.5, "M12 29V4M21 29V8"), line("#8fbf3f", 3.3, "M12 29V4M21 29V8"), line("#4f7a1c", 1.5, "M9.5 12H14.5M9.5 21H14.5M18.5 16H23.5M18.5 25H23.5"), fill("#5f9a2a", "M14 8Q20 2 27 5Q20 9 14 8z")],
    Vine: [line("#3a6b22", 2, "M10 3Q7 12 11 19T9 29M21 3Q25 11 20 17T22 27"), fill("#5c9c37", "M10 7l6 1-4 4zM9 13l-6 1 5 4zM11 20l6 1-5 4zM22 8l-6 3 5 2zM21 16l7 1-6 4zM21 23l-6 1 5 3z")],
    "Dried Kelp": [fill("#33402a", "M6 6L11 3L15 6L20 3L26 7L24 14L27 20L23 28L16 26L10 29L6 24L8 16z"), line("#667a50", 1.6, "M11 8Q14 15 11 24M17 8Q20 16 17 23M22 9Q24 16 21 24")],
    Carrot: [fill("#d96f12", "M20 10L25 15Q17 25 5 28Q9 16 20 10z"), fill("#f79a3a", "M20 10L22.5 12.5Q14 21 5 28Q9 16 20 10z"), line("#4f9a35", 2.6, "M22 12L25 4M23 12L29 7M23 13L30 12")],
    Beetroot: [line("#4f9a35", 2.4, "M15 11L11 3M16 11V2M17 11L22 4"), fill("#8a1f38", "M16 10Q27 11 26 19Q24 25 18 26L16 30L14 26Q7 25 6 19Q6 11 16 10z"), fill("#c2455f", dot(12, 16, 2.5))],
    Apple: [line("#5e3b19", 2.2, "M16 10Q16 5 19 3"), fill("#c22a1e", "M16 9Q28 5 28 16Q27 28 19 29Q16 27 13 29Q5 28 4 16Q4 5 16 9z"), fill("#f2796b", dot(10.5, 14, 2.6)), fill("#4f9a35", "M19 6Q23 2 27 4Q24 8 19 6z")],
    "Melon Slice": [fill("#3f8a2e", "M3 11Q6 28 16 28Q26 28 29 11z"), fill("#d8f0b0", "M5.5 11Q8 25.5 16 25.5Q24 25.5 26.5 11z"), fill("#e2453c", "M7.5 11Q10 23 16 23Q22 23 24.5 11z"), fill("#3a1410", dot(13, 15, 1.1) + dot(19, 15, 1.1) + dot(16, 19, 1.1))],
    "Cocoa Beans": [fill("#6b3a16", "M5 14Q12 8 16 14Q16 22 8 23Q3 19 5 14z"), fill("#8f5426", "M17 17Q25 11 28 18Q27 26 19 27Q14 23 17 17z"), line("#c08a52", 1.3, "M8 15Q11 17 10 20M20 19Q23 21 22 24")],
    "Baked Potato": [fill("#8a5a22", "M5 21Q4 11 14 8Q26 5 28 14Q28 24 17 26Q7 27 5 21z"), fill("#c98d3c", "M7 20Q7 12 15 10Q25 8 26 14Q25 21 16 23Q8 24 7 20z"), fill("#ffe58a", "M12 13L21 12L20 18L13 19z")],
    "Brown Mushroom": mushroom("#9a7050", "#c4a084"),
    "Red Mushroom": mushroom("#cf2a22", "#ffffff"),
    "Warped Fungus": mushroom("#159186", "#ff9a3c"),
    "Nether Wart": [line("#5e0f18", 2.4, "M10 28V16M16 28V11M22 28V17"), fill("#b0202f", dot(10, 14, 4.5) + dot(16, 8, 5) + dot(22, 15, 4.5)), fill("#e4606c", dot(9, 13, 1.3) + dot(15, 7, 1.5) + dot(21, 14, 1.3))],
    "Popped Chorus Fruit": [fill("#7a4f7d", "M8 9L13 4L18 7L24 5L27 11L25 17L28 23L21 28L15 25L8 27L4 20L7 15z"), fill("#b98dbb", "M10 11L14 8L18 11L23 10L22 17L24 21L19 24L15 21L10 23L8 19L11 15z"), fill("#7a4f7d", dot(16, 16, 2.5))],
  };
  for (const [tool, draw] of Object.entries(TOOLS)) for (const [metal, color] of Object.entries(METALS)) PICTURES[`${metal} ${tool}`] = draw(color);
  Object.assign(PICTURES, {
    "Leather Cap": TOOLS.Helmet("#a8602f"),
    "Leather Tunic": TOOLS.Chestplate("#a8602f"),
    "Leather Pants": TOOLS.Leggings("#a8602f"),
    "Leather Boots": TOOLS.Boots("#a8602f"),
    "Turtle Shell": TOOLS.Helmet("#4caf50"),
    "Copper Chest": chest("#cf6f47"),
    "Ender Chest": chest("#1f3a3d"),
    "Trapped Chest": chest("#a8742f"),
    Candle: [fill("#efe2bf", "M12 13H20V29H12z"), fill("#cdbb8d", "M17.5 13H20V29H17.5z"), line("#3a3a3a", 1.3, "M16 13V10"), fill("#ffa726", "M16 3Q20 7 16 11Q12 7 16 3z")],
  });

  // The rest aren't in anyone's recipe, so they're only for showing the answer.
  const stairs = (color) => [
    fill(light(color, 0.18), "M3 10L9.5 6.5L22.5 13L16 16.5zM16 20L22.5 16.5L29 19.8L22.5 23.2z"),
    fill(color, "M3 10L16 16.5V29.5L3 23z"),
    fill(dark(color, 0.2), "M16 16.5L22.5 13V19.8L29 16.5V23L16 29.5z"),
  ];
  const wall = (color) => [fill(color, "M2 12H30V28H2z"), fill(light(color, 0.2), "M2 9H30V12H2z"), fill(dark(color, 0.15), "M11 7H21V28H11z"), fill(light(color, 0.1), "M11 4H21V7H11z"), line(dark(color, 0.35), 0.9, "M2 17H11M2 23H11M21 17H30M21 23H30M11 13H21M11 20H21")];
  const door = (color, knob) => [fill(dark(color, 0.35), "M8 2H24V30H8z"), fill(color, "M9.5 3.5H22.5V28.5H9.5z"), fill(dark(color, 0.3), "M11 5H15V10H11zM17 5H21V10H17zM11 12H15V16H11zM17 12H21V16H17zM11 20H21V26H11z"), fill(knob, dot(20.5, 18, 1.2))];
  const trapdoor = (color) => [fill(dark(color, 0.35), "M4 4H28V28H4z"), fill(color, "M5.5 5.5H26.5V26.5H5.5z"), fill(dark(color, 0.4), "M8 8H15V15H8zM17 8H24V15H17zM8 17H15V24H8zM17 17H24V24H17z")];
  const bars = (color) => [line(dark(color, 0.4), 3, "M5 4V28M12 4V28M20 4V28M27 4V28M3 10H29M3 22H29"), line(color, 1.6, "M5 4V28M12 4V28M20 4V28M27 4V28M3 10H29M3 22H29")];
  const rail = (metal, ...extra) => [line("#7a5126", 3, "M5 7H27M5 14H27M5 21H27M5 28H27"), line(dark(metal, 0.4), 3.4, "M9 3V30M23 3V30"), line(metal, 1.8, "M9 3V30M23 3V30"), ...extra];
  const frame = (picture) => [fill("#7a5126", "M3 5H29V27H3z"), fill("#f3efe2", "M6 8H26V24H6z"), ...picture];
  const soup = (color, bits) => [...PICTURES.Bowl, fill(color, "M6 14a10 2.6 0 0 1 20 0a10 2.6 0 0 1-20 0z"), fill(bits, dot(12, 13.8, 1.2) + dot(17, 14.6, 1.2) + dot(21, 13.4, 1))];
  const table = (top, ...front) => cube("#8a5c30", on(FRONT, line("#5b3a18", 0.6, "M0 2.5H10M0 6.2H10"), ...front), top);
  const machine = (color, ...left) => cube(color, [...on("left", ...left), ...on("right", fill(dark(color, 0.3), SPECKS))]);
  const fire = (color) => [line("#4c3115", 5, "M4 26L28 21M4 21L28 26"), line("#7a5126", 3, "M4 26L28 21M4 21L28 26"), fill(color, "M16 3Q25 11 22 18Q20 22 16 22Q12 22 10 18Q7 12 13 9Q15 7 16 3z"), fill(light(color, 0.6), "M16 11Q20 15 18.5 18.5Q16 21 13.5 18.5Q12 15 16 11z")];
  const seeds = (color) => [fill(dark(color, 0.4), "M9 6Q14 10 11 16Q6 14 9 6zM21 5Q26 9 23 15Q18 13 21 5zM15 15Q20 19 17 26Q12 23 15 15zM6 19Q10 21 9 27Q4 25 6 19zM25 18Q28 22 25 27Q21 24 25 18z"), fill(color, "M9.5 8Q12.5 11 10.8 14.5Q8 13 9.5 8zM21.5 7Q24.5 10 22.8 13.5Q20 12 21.5 7zM15.5 17Q18.5 20 16.8 24Q14 22 15.5 17zM6.5 21Q9 22.5 8.3 25.5Q5.5 24 6.5 21zM25 20Q26.8 22.5 25 25.5Q22.8 23.5 25 20z")];
  const animal = (color) => [fill(dark(color, 0.3), "M4 12L12 9H24L28 14V21H24V27H20V20H12V27H8V20L4 17z"), fill(color, "M6 12.5L12 10.5H23L26 14V19H8L6 16z")];
  const lantern = (metal, glow) => [line(metal, 2, "M12 8Q12 3 16 3Q20 3 20 8"), fill(metal, "M9 8H23V11H9zM8 24H24V28H8z"), fill(glow, "M10 11H22V24H10z"), fill(light(glow, 0.6), "M13 14H19V21H13z")];
  const OAK = "#b98a4e";
  const IRON = "#c9ced2";
  const COPPER = "#d9774f";

  Object.assign(PICTURES, {
    // tools and things to wear
    Crossbow: [...handle("M7 27L22 10"), line("#5e3b19", 4.5, "M8 9Q18 3 26 6Q29 14 23 24"), line("#b9c0c5", 2, "M8 9Q18 3 26 6Q29 14 23 24"), line("#f0f0f0", 1.2, "M8 9L16 17L23 24")],
    "Spectral Arrow": [...handle("M7 25L22 10"), fill("#f2b93b", "M20 7L28 4L25 12z"), fill("#ffe27a", "M3 25L8 20L12 24L7 29z")],
    Shield: [fill("#8c949a", "M5 4H27V17Q26 26 16 30Q6 26 5 17z"), fill(OAK, "M7 6H25V17Q24 24.5 16 28Q8 24.5 7 17z"), line("#7a5126", 1.2, "M13 6V26M19 6V26"), fill("#c9ced2", dot(16, 14, 3.5))],
    Mace: [line("#4a5f9e", 5, "M6 28L17 15"), line("#8fa8e8", 3, "M6 28L17 15"), fill("#2a313a", "M14 9L21 3L29 10L23 18z"), fill("#5b6a7d", "M16 9L21 5L26.5 10L22 15.5z")],
    "Carrot on a Stick": [...PICTURES["Fishing Rod"].slice(0, 3), fill("#f08a28", "M21 21H28L24 30z"), line("#4f9a35", 1.8, "M24.5 21L23 18M24.5 21L27 18")],
    "Warped Fungus on a Stick": [...PICTURES["Fishing Rod"].slice(0, 3), fill("#e6d9bf", "M22.5 25H26V30H22.5z"), fill("#159186", "M18.5 25Q19 19 24.2 19Q29.5 19 30 25z"), fill("#ff9a3c", dot(23, 22, 1.1) + dot(26.5, 23, 1))],
    "Flint and Steel": [line("#8c949a", 4, "M21 6Q9 4 8 13Q8 21 18 20"), line("#dfe3e6", 1.5, "M21 6Q9 4 8 13Q8 21 18 20"), fill("#4a4a4a", "M20 13L28 18L21 28L14 25z"), fill("#7d7d7d", "M20 13L20 21L14 25z")],
    Shears: [line("#5d646a", 5, "M8 4L20 20M24 4L12 20"), line("#dfe3e6", 3, "M8 4L20 20M24 4L12 20"), line("#a33c22", 2.6, "M20 20a3.5 3.5 0 1 0 5 5a3.5 3.5 0 1 0-5-5M12 20a3.5 3.5 0 1 1-5 5a3.5 3.5 0 1 1 5-5")],
    Brush: [...handle("M6 27L14 18"), line(COPPER, 6, "M15 17L18 14"), fill("#efe6d2", "M15 12L24 3L29 8L20 17z"), line("#c4b795", 1, "M18 13L25 6M20 15L27 8")],
    Spyglass: [line("#8f4526", 8, "M7 25L17 15"), line(COPPER, 5.5, "M7 25L17 15"), line("#8f4526", 6.5, "M18 14L25 7"), line("#e89a78", 4, "M18 14L25 7"), fill("#b79bf0", dot(26, 6, 2.6))],
    "Recovery Compass": [fill("#12525e", dot(16, 16, 13)), fill("#0b2f36", dot(16, 16, 10)), fill("#4fe3ea", "M16 6.5L19 16H13z"), fill("#7d8f94", "M16 25.5L13 16H19z")],
    "Empty Map": [fill("#a8925c", "M4 7L12 4L20 7L28 4V25L20 28L12 25L4 28z"), fill("#e8d9a8", "M5.5 8.2L12 5.7V23.5L5.5 26zM20 8.6L26.5 6.2V24L20 26.5z"), fill("#d6c48c", "M12 5.7L20 8.6V26.5L12 23.5z")],
    Lead: [line("#6b4a24", 4, "M20 9a5 5 0 1 0-4 5Q8 16 7 27"), line("#b98a4e", 2.2, "M20 9a5 5 0 1 0-4 5Q8 16 7 27")],
    "Leather Horse Armor": animal("#a8602f"),
    "Wolf Armor": [...animal("#b98070"), line("#e3b7aa", 1.2, "M12 11V19M17 11V19M22 11V19")],
    Saddle: [fill("#6e3a18", "M4 12Q9 8 16 12Q23 8 28 9L27 17Q22 22 16 21Q9 22 5 18z"), fill("#a8602f", "M7 13Q11 11 16 14Q22 11 26 11L25 16Q21 19 16 18.5Q10 19 7.5 17z"), line("#6e3a18", 1.6, "M12 20V25M20 20V25"), line("#c9ced2", 2, "M10 25H14V29H10zM18 25H22V29H18z")],
    Harness: [fill("#a8602f", "M4 6H28V12H4z"), fill("#d6459a", "M4 12H28V16H4z"), line("#6e3a18", 2.2, "M4 6V26M28 6V26"), line("#4b535c", 2, "M6 21H26"), fill("#a9dbe8", dot(11, 21, 4) + dot(21, 21, 4))],

    // redstone and rails
    "Sticky Piston": [...PICTURES.Piston, fill("#7bc96a", "M16 4.5L25 9L16 13.5L7 9zM21 11L23.5 9.8V14Q22 15.5 21 14z")],
    Dispenser: machine("#7d7d7d", fill("#262626", "M2.5 3H7.5V7.5H2.5z"), fill("#5a5a5a", "M4 4.3H6V6H4z")),
    Observer: machine("#6d6d6d", fill("#3a3a3a", "M1 2H9V5H1zM2 6.5H8V8H2z"), fill("#cf1f10", "M4 3H6V4.2H4z")),
    Crafter: machine("#8a8f94", fill("#262626", "M2 2H8V8H2z"), line("#c9ced2", 0.6, "M4 2V8M6 2V8M2 4H8M2 6H8"), fill("#cf1f10", "M4 .3H6V1.5H4z")),
    "Redstone Repeater": [...slab("#a9a9a9", 4), line("#cf1f10", 1.6, "M9 19L23 19"), line("#6b4522", 2.6, "M11 18V12M21 18V12"), fill("#ff5a45", dot(11, 10, 2.6) + dot(21, 10, 2.6))],
    "Redstone Comparator": [...slab("#a9a9a9", 4), line("#6b4522", 2.4, "M9 18V12M23 18V12M16 22V16"), fill("#ff5a45", dot(9, 10, 2.4) + dot(23, 10, 2.4) + dot(16, 14, 2.4)), fill("#e3d8ce", dot(16, 18.5, 1.5))],
    "Redstone Lamp": cube("#8a4a22", on(ALL, fill("#ffcf70", "M2 2H8V8H2z"), line("#8a4a22", 0.7, "M2 5H8M5 2V8"))),
    Lever: [...handle("M16 21L23 6"), fill("#6f6f6f", "M7 20H25V28H7z"), fill("#a0a0a0", "M7 20H25V22.5H7z")],
    "Stone Button": [fill("#5c5c5c", "M9 12H23V22H9z"), fill("#9a9a9a", "M9 11H23V19H9z")],
    "Wooden Button": [fill("#7a5126", "M9 12H23V22H9z"), fill(OAK, "M9 11H23V19H9z")],
    "Wooden Pressure Plate": slab(OAK, 2.5),
    "Light Weighted Pressure Plate": slab("#f3c62f", 2.5),
    "Heavy Weighted Pressure Plate": slab(IRON, 2.5),
    "Daylight Detector": [...slab(OAK, 6), fill("#dcefff", "M16 12.5L25 17L16 21.5L7 17z"), line("#7da7b5", 0.9, "M11.5 14.8L20.5 19.3M20.5 14.8L11.5 19.3")],
    Target: cube("#ece4d4", on(ALL, line("#d1301f", 1.3, "M1 1H9V9H1z"), fill("#d1301f", "M3.5 3.5H6.5V6.5H3.5z"))),
    "Note Block": cube("#7a4a2a", on(FRONT, line("#4c2c16", 0.7, "M1 1H9V9H1z"), fill("#f0c08a", "M4 2.5L7 2V3L4.7 3.5V7Q4 8.2 2.8 7.5Q2.5 6 4 6.2z"))),
    "Lightning Rod": [line("#8f4526", 5, "M16 29V9"), line(COPPER, 3, "M16 29V9"), fill("#8f4526", "M11 2H21V11H11z"), fill("#e89a78", "M12.5 3.5H19.5V9.5H12.5z")],
    "Copper Bulb": cube(COPPER, on(ALL, line("#8f4526", 0.8, "M.5 .5H9.5V9.5H.5z"), fill("#ffd98a", "M3 3H7V7H3z"))),
    "Calibrated Sculk Sensor": [...PICTURES["Sculk Sensor"], fill("#9a6be0", "M16 2L19 9L16 15L13 9z"), fill("#d3bbff", "M16 2L16 15L13 9z")],
    Rail: rail(IRON),
    "Powered Rail": rail("#f3c62f", line("#cf1f10", 2.4, "M16 3V30")),
    "Detector Rail": rail(IRON, fill("#8a8a8a", "M12 11H20V21H12z"), line("#cf1f10", 1.2, "M12 11H20V21H12z")),
    "Activator Rail": rail(IRON, line("#6b4522", 2.4, "M16 22V13"), fill("#ff5a45", dot(16, 11, 2.8))),
    "Boat with Chest": [fill("#a8742f", "M11 6H23V16H11z"), line("#5b3a18", 1.1, "M11 10H23"), fill("#e9edf0", "M16 9H18V12H16z"), ...PICTURES.Boat.slice(0, 2)],
    Ladder: [line("#5e3b19", 4.5, "M9 3V29M23 3V29M9 8H23M9 14H23M9 20H23M9 26H23"), line("#a8733c", 2.5, "M9 3V29M23 3V29M9 8H23M9 14H23M9 20H23M9 26H23")],
    Scaffolding: [line("#8a6a24", 4, "M6 6V28M26 6V28M6 17H26"), line("#dcb95a", 2.2, "M6 6V28M26 6V28M6 17H26"), fill("#dcb95a", "M3 3H29V8H3z"), line("#8a6a24", 1.1, "M10 3L7 8M17 3L14 8M24 3L21 8")],

    // workstations and storage
    "Blast Furnace": machine("#75797d", fill("#262626", "M1.5 5H8.5V9H1.5z"), fill("#ff9a2e", "M2.5 7H7.5V9H2.5z"), line("#c9ced2", 0.9, "M1 1.5H9M1 3.5H9")),
    Smoker: machine("#6d5a48", fill("#262626", "M2 4.5H8V9H2z"), fill("#ff9a2e", "M3 9V7L4 8L5 6L6 8L7 7V9z"), line("#4c3115", 1.2, "M0 1.5H10")),
    Campfire: fire("#f58a1f"),
    "Soul Campfire": fire("#22b8c8"),
    "Cartography Table": table("#e8d9a8", fill("#e8d9a8", "M2 3H8V6H2z")),
    "Fletching Table": table("#d9c08a", fill("#f3efe2", "M2 3L5 4.5L2 6zM5 4H8V5H5z")),
    "Smithing Table": table("#3f444a", fill("#c9ced2", "M3 3H7V4.5H5.5V8H4.5V4.5H3z")),
    Stonecutter: [...slab("#8a8a8a", 9), fill("#c9ced2", "M8 15L10 10L12 11L14 7.5L16 9L18.5 7.5L20 11L22 10.5L24 15z")],
    Grindstone: [fill("#7a5126", "M5 14H9V29H5zM23 14H27V29H23z"), fill("#8a8a8a", dot(16, 14, 10)), fill("#b0b0b0", dot(16, 14, 7.5)), fill("#4c3115", dot(16, 14, 2.2))],
    Loom: table("#b98a4e", line("#f4f6f7", 0.7, "M2.5 1V8M4 1V8M5.5 1V8M7 1V8")),
    Lectern: [fill("#7a5126", "M13 14H19V26H13z"), fill("#5b3a18", "M7 26H25V29H7z"), fill(OAK, "M4 11L24 4L28 9L8 17z"), fill("#f3efe2", "M9 10.5L22 6L24 8.5L11 13.5z")],
    Composter: [...cube("#8a5c30", on(FRONT, line("#5b3a18", 0.8, "M0 2.5H10M0 5H10M0 7.5H10")), "#5b3a18"), fill("#5f9a2a", "M16 5L25 9.5L16 14L7 9.5z"), fill("#8fbf3f", dot(13, 9, 1.1) + dot(19, 10, 1.1) + dot(16, 7.5, 1))],
    Cauldron: [fill("#33383d", "M4 8H28V24H24V28H20V24H12V28H8V24H4z"), fill("#4b535c", "M3 6H29V11H3z"), fill("#4a8fd6", "M6 7H26V9.5H6z")],
    "Brewing Stand": [fill("#7d7d7d", "M4 25H28V29H4z"), line("#a8620c", 4, "M16 25V5"), line("#f5a623", 2.4, "M16 25V5"), line("#8c949a", 1.5, "M16 12Q8 12 8 17M16 12Q24 12 24 17"), fill("#c9e6ee", dot(8, 20, 3) + dot(24, 20, 3)), fill("#c0458a", "M5.2 20H10.8Q10 23 8 23Q6 23 5.2 20zM21.2 20H26.8Q26 23 24 23Q22 23 21.2 20z")],
    Anvil: [fill("#33383d", "M3 7H29V14H21V20H25V27H7V20H11V14Q5 14 3 7z"), fill("#5d646a", "M3 7H29V10H4.5z")],
    "Enchanting Table": [...cube("#241a38", on(FRONT, line("#5a4584", 0.8, "M1 4L4 2M5 8L9 6")), "#a3223a"), fill("#57dcd3", "M3 9.5L6 11V14.5L3 13zM29 9.5L26 11V14.5L29 13z"), fill("#f3efe2", "M9 6L16 8L23 6V10L16 12L9 10z"), line("#8b4a2b", 1, "M16 8V12")],
    Beacon: cube("#b8e4ee", [...on(ALL, line("#ffffff", 0.9, "M.5 .5H9.5V9.5H.5z")), fill("#241a38", "M6 24L16 29L26 24L16 19.5z"), fill("#3fe0e8", "M16 10L22 13V21L16 24L10 21V13z"), fill("#d6fdff", "M16 10L22 13L16 16L10 13z")]),
    Conduit: [fill("#8a6a4a", "M6 6H26V26H6z"), fill("#c9a877", "M8 8H24V24H8z"), fill("#2e8fd6", dot(16, 16, 5.5)), fill("#c8f0ff", dot(16, 16, 2.2))],
    Lodestone: cube("#8a8a8a", [...on(FRONT, line("#565656", 0.9, "M1 1H9V9H1zM3 3H7V7H3z")), ...on("top", line("#565656", 0.9, "M1 1H9V9H1z"), fill("#33383d", "M3 3H7V7H3z"), fill("#d1301f", "M4 4H6V6H4z"))]),
    "Respawn Anchor": cube("#241a38", [...on(FRONT, line("#9a3df0", 1, "M1 3L4 1M5 9L9 7"), fill("#ffd76a", "M2 4.5H8V6H2z")), ...on("top", fill("#c58bff", "M2 2H8V8H2z"), fill("#ffffff", "M4 4H6V6H4z"))]),
    Beehive: cube("#c99c5e", [...on(FRONT, line("#8a6233", 0.7, "M0 2.5H10M0 7.5H10")), ...on("left", fill("#3b2208", "M2.5 4H7.5V6H2.5z"), fill("#f5a623", "M3.5 6H4.5V8H3.5zM6 6H7V7H6z"))]),
    Jukebox: cube("#7a4a2a", [...on(FRONT, line("#4c2c16", 0.7, "M1 1H9V9H1zM1 5H9")), ...on("top", fill("#262626", "M2 4H8V6H2z"))]),
    "Chiseled Bookshelf": cube("#a8743c", on(FRONT, fill("#5b3a18", "M.8 .8H3.3V4.5H.8zM3.9 .8H6.4V4.5H3.9zM7 .8H9.3V4.5H7zM.8 5.5H3.3V9.2H.8zM3.9 5.5H6.4V9.2H3.9zM7 5.5H9.3V9.2H7z"), fill("#b03a2e", "M4.3 1.3H6V4.5H4.3z"), fill("#3560a8", "M1.2 6H2.9V9.2H1.2z"))),
    Barrel: cube("#8a5c30", [...on(FRONT, line("#5b3a18", 0.5, "M3.3 0V10M6.6 0V10"), line("#3f444a", 1.2, "M0 2H10M0 8H10")), ...on("top", line("#5b3a18", 0.8, "M1 1H9V9H1zM4 1V9M6.5 1V9"))]),
    "Shulker Box": cube("#946b94", on(FRONT, line("#5e3d5e", 1, "M0 5.5H10"), line("#b791b7", 0.7, "M1 1.5H9"))),
    Bundle: [fill("#8f5428", "M10 9H22Q29 17 26 25Q23 29 16 29Q9 29 6 25Q3 17 10 9z"), fill("#b97440", "M12 11H20Q25 17 23 23Q20 26 16 26Q10 26 8.5 22Q8 16 12 11z"), fill("#8f5428", "M9 3H23L21 9H11z"), line("#f4f6f7", 2, "M10 9.5H22")],

    // decorations and lights
    "Soul Lantern": lantern("#4b535c", "#2fc7d6"),
    "Copper Lantern": lantern("#b35a36", "#4fc26b"),
    "End Rod": [line("#c9bccf", 5, "M16 24V4"), line("#ffffff", 3, "M16 24V4"), fill("#7a4f7d", "M10 24H22V28H10z")],
    "Jack o'Lantern": [...PICTURES["Carved Pumpkin"].slice(0, -2), ...on("left", fill("#ffe27a", "M1.5 2H4V4.5H1.5zM6 2H8.5V4.5H6zM1.5 6H8.5V8H7V7.2H5.5V8.5H4V7.2H3V8H1.5z")), fill("#5f7a2a", "M14 5h4v6h-4z")],
    "Sea Lantern": cube("#a9cfc6", on(ALL, fill("#eafaf6", "M2 2H8V8H2z"), line("#7fb3a8", 0.7, "M.5 .5H9.5V9.5H.5z"))),
    Painting: frame([fill("#8fd0ee", "M6 8H26V18H6z"), fill("#5c9c37", "M6 18L13 13L19 18L23 15L26 18V24H6z"), fill("#ffd35c", dot(21, 11.5, 2))]),
    "Glow Item Frame": [...PICTURES["Item Frame"].slice(0, 2), fill("#1f8f8a", "M8 8H24V24H8z"), fill("#a5fff0", "M9.5 9.5H22.5V22.5H9.5z")],
    "Armor Stand": [line("#5e3b19", 4, "M16 26V5M8 11H24M12 19H20"), line("#a8733c", 2.2, "M16 26V5M8 11H24M12 19H20"), fill("#8a8a8a", "M8 26H24V29H8z")],
    "Flower Pot": [fill("#8f4430", "M8 12H24L22 28H10z"), fill("#b3573f", "M6 8H26V13H6z"), fill("#4b2a1c", "M9 9.5H23V11.5H9z")],
    "Decorated Pot": [fill("#8f4430", "M12 3H20V8H12z"), fill("#b3573f", "M7 8H25L27 14L24 28H8L5 14z"), line("#f0c8a8", 1.5, "M12 14L16 11L20 14L16 17zM11 22H21")],
    Bed: [fill("#7a5126", "M3 20H29V24H3zM3 24H7V28H3zM25 24H29V28H25z"), fill("#c22a2a", "M11 13H29V20H11z"), fill("#f3efe6", "M3 13H11V20H3z")],
    Banner: [line("#7a5126", 2.6, "M7 4H25"), fill("#c22a2a", "M9 5H23V26L16 22L9 26z"), fill("#f3efe6", "M16 9L18 13L16 17L14 13z")],
    Carpet: slab("#c22a2a", 2),
    "Iron Bars": bars(IRON),
    "Copper Bars": bars(COPPER),
    "Copper Chain": [line("#8f4526", 3, "M12 4H20V12H12zM12 20H20V28H12z"), line("#e89a78", 3, "M16 9V23")],
    "Wooden Sign": [line("#5e3b19", 3.5, "M16 18V30"), fill("#7a5126", "M3 4H29V19H3z"), fill(OAK, "M4.5 5.5H27.5V17.5H4.5z"), line("#5b3a18", 1.3, "M8 9H24M8 13.5H19")],
    "Hanging Sign": [line("#5a6370", 1.8, "M8 3V12M24 3V12"), fill("#7a5126", "M3 12H29V28H3z"), fill("#d8b377", "M4.5 13.5H27.5V26.5H4.5z"), line("#5b3a18", 1.3, "M8 18H24M8 22.5H19")],
    "Wooden Shelf": [fill("#7a5126", "M3 5H29V27H3z"), fill("#4c3115", "M5 11H27V21H5z"), fill("#d8b377", "M3 5H29V10H3zM3 22H29V27H3z"), fill("#c22a1e", dot(11, 18, 3)), fill("#3560a8", "M17 13H21V21H17z")],
    "End Crystal": [fill("#4b535c", "M7 24H25V29H7z"), fill("#e9b8f0", "M16 3L26 13L16 23L6 13z"), fill("#ffffff", "M16 6L20 13L16 20L12 13z"), fill("#c04fd0", dot(16, 13, 2.6))],
    "Firework Rocket": [line("#7a5126", 2, "M16 22V30"), fill("#d33a26", "M11 11H21V24H11z"), fill("#f3efe6", "M11 15H21V18H11z"), fill("#3560a8", "M16 2L23 11H9z")],
    "Dried Ghast": cube("#a89f9a", on(FRONT, fill("#4b4441", "M1.5 4H4V5H1.5zM6 4H8.5V5H6zM3.5 7H6.5V8H3.5z"))),

    // building blocks
    "Wooden Stairs": stairs(OAK),
    "Cobblestone Stairs": stairs("#8a8a8a"),
    "Brick Stairs": stairs("#a5543e"),
    "Cobblestone Slab": slab("#7d7d7d"),
    "Brick Slab": slab("#a5543e"),
    "Cobblestone Wall": wall("#8a8a8a"),
    "Brick Wall": wall("#a5543e"),
    "Wooden Door": door(OAK, "#4b535c"),
    "Iron Door": door(IRON, "#4b535c"),
    "Copper Door": door(COPPER, "#4b2a1c"),
    "Wooden Trapdoor": trapdoor(OAK),
    "Iron Trapdoor": trapdoor(IRON),
    "Copper Trapdoor": trapdoor(COPPER),
    "Wooden Fence": [fill("#7a5126", "M5 5H10V28H5zM22 5H27V28H22z"), fill(OAK, "M5 5H8.5V28H5zM22 5H25.5V28H22zM10 10H22V13.5H10zM10 18H22V21.5H10z")],
    "Fence Gate": [fill("#7a5126", "M3 7H7V27H3zM25 7H29V27H25z"), fill(OAK, "M7 10H25V13.5H7zM7 20H25V23.5H7zM11 13H14V21H11zM18 13H21V21H18z")],
    "Mossy Cobblestone": cube("#6f6f6f", on(ALL, fill("#a0a0a0", STONES), fill("#5f8f35", "M1 1h3v1.5H1zM5.5 5.5h2v2h-2zM1 4.5h1.5V7H1zM8 2h1v2H8z"))),
    "Mossy Stone Bricks": cube("#8a8a8a", on(ALL, line("#565656", 0.7, TILES), fill("#5f8f35", "M0 0H3V1.5H0zM6 4H9V6H6zM1 8H4V10H1z"))),
    Granite: stone("#a5705a"),
    Andesite: stone("#8d9190"),
    "Mud Bricks": bricks("#94694a", "#5e4330"),
    "Coarse Dirt": cube("#7a5437", on(ALL, fill("#a39a94", SPECKS))),
    "Cut Sandstone": cube("#dccb8d", on(ALL, line("#b59f5c", 0.9, "M1 1H9V9H1z"))),
    "Concrete Powder": cube("#d6459a", on(ALL, fill("#ee86c2", SPECKS))),
    "Dyed Terracotta": cube("#a04d76"),
    "Glass Pane": [fill("#8fbecb", "M6 4H26V28H6z"), fill("#d3eff5", "M7.5 5.5H24.5V26.5H7.5z"), line("#ffffff", 1.6, "M10 15L17 8M10 21L15 16")],
    "Stained Glass": cube("#e38fc0", on(ALL, line("#ffd9ee", 0.9, "M.5 .5H9.5V9.5H.5z"), line("#ffd9ee", 0.8, SHINE))),
    "Tinted Glass": cube("#38323f", on(ALL, line("#6d6379", 0.9, "M.5 .5H9.5V9.5H.5z"), line("#6d6379", 0.8, SHINE))),
    "Nether Brick Fence": [fill("#2e1218", "M5 5H10V28H5zM22 5H27V28H22z"), fill("#5e2a34", "M5 5H8.5V28H5zM22 5H25.5V28H22zM10 10H22V13.5H10zM10 18H22V21.5H10z")],
    "Red Nether Bricks": bricks("#7a1418", "#3a0608"),
    "Quartz Pillar": cube("#e6dfd6", [...on(FRONT, line("#c4b9ac", 0.7, "M2 0V10M5 0V10M8 0V10")), ...on("top", line("#c4b9ac", 0.8, "M2 2H8V8H2z"))]),
    "Quartz Bricks": bricks("#e6dfd6", "#bfb4a7"),
    Prismarine: cube("#5fa899", on(ALL, fill("#7fc7b8", STONES))),
    "Prismarine Bricks": bricks("#5fa899", "#3a7468", TILES),
    "Dark Prismarine": bricks("#2f5c4e", "#1b3a31", TILES),
    "Purpur Block": bricks("#a67ba8", "#7a4f7d", TILES),
    "End Stone Bricks": bricks("#dfe0a3", "#a9aa6c"),
    "Cut Copper": bricks("#cf6f47", "#94482a", "M0 5H10M5 0V10"),
    "Copper Grate": cube("#cf6f47", on(ALL, fill("#5e2c18", "M1.5 1.5H4V4H1.5zM6 1.5H8.5V4H6zM1.5 6H4V8.5H1.5zM6 6H8.5V8.5H6z"))),
    Clay: cube("#9ba3b5"),
    Snow: slab("#e9f3f6", 2.5),
    "Magma Block": cube("#6b2a14", on(ALL, line("#ff9a2e", 0.9, "M1 2L4 4L3 7L6 9M6 1L8 3L6 5L9 7"))),
    "Honey Block": cube("#f0a52a", on(ALL, line("#ffd68a", 0.9, "M1.5 1.5H8.5V8.5H1.5z"))),
    "Honeycomb Block": cube("#e08f1c", on(ALL, line("#ffd07a", 0.7, "M3.5 1H6.5L8 3L6.5 5H3.5L2 3zM3.5 5L2 7L3.5 9H6.5L8 7L6.5 5"))),
    "Slime Block": cube("#8fd67e", on(ALL, fill("#5fae4f", "M2.5 2.5H7.5V7.5H2.5z"))),
    "Bone Block": cube("#e3dfc8", [...on(FRONT, line("#bdb797", 0.7, "M3 0V10M7 0V10")), ...on("top", line("#bdb797", 0.9, "M3 3H7V7H3z"))]),
    Melon: cube("#6fa52c", on(ALL, line("#3f7a1e", 1, "M2 0V10M5 0V10M8 0V10"))),
    "Dried Kelp Block": cube("#3c4a30", on(ALL, line("#667a50", 0.7, "M0 3H10M0 7H10M3 0V10M7 0V10"))),
    "Blue Ice": ice("#4a86e0"),

    // food and materials
    Bread: [fill("#8a5a22", "M4 21Q3 13 13 10Q25 6 28 13Q30 20 20 23Q7 28 4 21z"), fill("#d99a45", "M6 20Q6 14 14 12Q24 8.5 26 13.5Q27 18 19 20.5Q8 24.5 6 20z"), line("#8a5a22", 1.5, "M11 14L13 18M16.5 12L18.5 16.5M22 11L23.5 15")],
    Cookie: [fill("#9a5f24", dot(16, 16, 12)), fill("#d99a45", dot(16, 16, 10)), fill("#4c2a10", dot(12, 12, 1.8) + dot(19, 11, 1.6) + dot(21, 18, 1.8) + dot(14, 20, 1.8) + dot(9.5, 17, 1.3))],
    Cake: [fill("#b3672c", "M4 15H28V27H4z"), fill("#fbf6ea", "M4 9H28V17L25 19L22 17L18 20L14 17L10 19L7 17L4 19z"), fill("#d1301f", dot(9, 9, 1.8) + dot(16, 8.5, 1.8) + dot(23, 9, 1.8))],
    "Pumpkin Pie": [fill("#a8621f", "M3 15H29L25 25H7z"), fill("#e08a1e", "M3 15a13 5 0 0 1 26 0a13 5 0 0 1-26 0z"), fill("#fbf6ea", dot(16, 14, 3)), line("#c9771a", 1.2, "M10 20L9 24M16 20V25M22 20L23 24")],
    "Golden Apple": [line("#5e3b19", 2.2, "M16 10Q16 5 19 3"), fill("#e0a91c", "M16 9Q28 5 28 16Q27 28 19 29Q16 27 13 29Q5 28 4 16Q4 5 16 9z"), fill("#fff0a8", dot(10.5, 14, 2.6)), fill("#4f9a35", "M19 6Q23 2 27 4Q24 8 19 6z")],
    "Golden Carrot": [fill("#d99a12", "M20 10L25 15Q17 25 5 28Q9 16 20 10z"), fill("#ffdb52", "M20 10L22.5 12.5Q14 21 5 28Q9 16 20 10z"), line("#4f9a35", 2.6, "M22 12L25 4M23 12L29 7M23 13L30 12")],
    "Glistering Melon Slice": [...PICTURES["Melon Slice"].slice(0, 3), fill("#ffdb52", dot(12, 14.5, 1.5) + dot(20, 14.5, 1.5) + dot(16, 19, 1.5)), fill("#fff6c4", "M26 2L27 5L30 6L27 7L26 10L25 7L22 6L25 5z")],
    "Beetroot Soup": soup("#a3223a", "#d9667a"),
    "Rabbit Stew": soup("#c07a35", "#f08a28"),
    "Mushroom Stew": soup("#c49a78", "#cf2a22"),
    "Glass Bottle": [fill("#8a5a2b", "M13 2H19V6H13z"), fill("#a9cdd6", "M12 6H20V10Q26 13 26 20Q26 29 16 29Q6 29 6 20Q6 13 12 10z"), fill("#e6f6fa", "M13.5 7.5H18.5V11Q24 14 24 20Q24 27 16 27Q8 27 8 20Q8 14 13.5 11z")],
    "Fermented Spider Eye": ball("#8a5a4a", fill("#3a1a14", dot(18, 17, 4)), fill("#c9a08f", dot(19.5, 15.5, 1.4)), line("#5e342a", 1.2, "M8 19Q11 22 9 24M12 8L15 10")),
    "Fire Charge": ball("#3a2a24", fill("#f58a1f", "M16 7Q22 12 20 17Q18 21 15 20Q10 19 12 14Q14 12 16 7z"), fill("#ffe08a", dot(16, 16.5, 2))),
    "Wind Charge": ball("#a9bdf2", line("#ffffff", 1.8, "M9 13Q14 9 20 12Q23 15 19 17M10 19Q15 17 21 20")),
    "Melon Seeds": seeds("#4a3a2a"),
    "Pumpkin Seeds": seeds("#efe2bf"),
  });
}
