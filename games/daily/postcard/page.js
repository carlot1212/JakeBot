// Draws Jake's Postcard: the card, the box for typing a city, and the guesses so far.

{
  const SHOWN = 6; // cities in the list under the box
  const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];

  // "São Paulo" -> "sao paulo", so capitals, accents and punctuation don't matter. game.py does the same.
  const plain = (text) =>
    text
      .toLowerCase()
      .replace(/ł/g, "l")
      .replace(/ø/g, "o")
      .normalize("NFD")
      .replace(/-/g, " ")
      .replace(/[^a-z0-9 ]/g, "")
      .replace(/ +/g, " ")
      .trim();

  // An SVG element, like make() for HTML.
  const svg = (tag, attributes = {}, ...children) => {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    element.append(...children);
    return element;
  };

  // ---- the postcard ----------------------------------------------------------------

  // points is what a right guess is worth, written on the stamp like a price.
  const stamp = (points) => {
    const holes = { x: 0, y: 0, width: 80, height: 96, fill: "white", stroke: "black", "stroke-width": 5, "stroke-linecap": "round", "stroke-dasharray": "0 8" };
    const picture = svg("svg", { class: "pc-stamp", viewBox: "0 0 80 96", "aria-hidden": "true" });
    picture.append(
      svg("mask", { id: "pc-holes" }, svg("rect", holes)),
      svg(
        "g",
        { mask: "url(#pc-holes)" },
        svg("rect", { width: 80, height: 96, fill: "#ffffff" }),
        svg("rect", { x: 8, y: 8, width: 64, height: 80, fill: "#ffb03b" }),
        svg("circle", { cx: 26, cy: 44, r: 13, fill: "#fff3c4" }),
        svg("path", { d: "M8 62q8-6 16 0t16 0t16 0t16 0V88H8z", fill: "#12808c" }),
        svg("path", { d: "M8 72q8-6 16 0t16 0t16 0t16 0V88H8z", fill: "#0b5f73" }),
        svg("path", { d: "M34 40L68 25L55 53L48 44z", fill: "#ffffff" }), // a paper plane
        svg("path", { d: "M48 44L68 25L45 41l1 11z", fill: "#c5d6e6" }),
        svg("text", { x: 40, y: 20, "text-anchor": "middle", "font-size": 9, "font-weight": 700, fill: "#12304f" }, "JAKE POST"),
        svg("text", { x: 66, y: 84, "text-anchor": "end", "font-size": 18, "font-weight": 800, fill: "#ffffff" }, `${points}`),
        svg("text", { x: 14, y: 83, "font-size": 8, "font-weight": 700, fill: "#ffffff" }, "POINTS"),
      ),
    );
    return picture;
  };

  // day looks like "2027-01-04"
  const postmark = (day) => {
    const [year, month, date] = day.split("-");
    const words = (y, size, text) => svg("text", { x: 36, y, "text-anchor": "middle", "font-size": size, "font-weight": 700 }, text);
    const picture = svg("svg", { class: "pc-postmark", viewBox: "0 0 150 72", "aria-hidden": "true" });
    picture.append(
      svg("circle", { class: "pc-line", cx: 36, cy: 36, r: 33 }),
      svg("circle", { class: "pc-line", cx: 36, cy: 36, r: 29 }),
      words(23, 8, "AIR MAIL"),
      words(41, 14, `${MONTHS[month - 1]} ${Number(date)}`),
      words(55, 10, year),
    );
    for (const y of [16, 28, 40, 52]) {
      picture.append(svg("path", { class: "pc-line", d: `M70 ${y}q10-7 20 0t20 0t20 0t18 0` }));
    }
    return picture;
  };

  // Ink that somebody's thumb went over. It looks the same whatever is under it.
  const smudge = (length) => {
    let scribble = "";
    for (let i = 0; i < length; i++) {
      const up = [9, 15, 7, 18, 11, 8, 16][i % 7];
      scribble += i % 6 === 5 ? "m12 0" : `q3-${up} 6 0t6 0`; // a gap now and then, like between words
    }
    const picture = svg("svg", { class: "pc-smudge", viewBox: `0 0 ${length * 12 + 8} 24`, preserveAspectRatio: "none", "aria-hidden": "true" });
    picture.append(svg("path", { class: "pc-blot", d: `M8 13H${length * 12}` }), svg("path", { class: "pc-scribble", d: `M4 13${scribble}` }));
    return picture;
  };

  const drawCard = (view, state, fresh) => {
    const card = make("div", `pc-card ${view.answer ? "pc-open" : ""}`);
    const paper = make("div", "pc-paper");

    const from = make("h2", "pc-from", "Greetings from ");
    const city = make("span", "pc-city");
    if (view.answer) {
      city.textContent = `${view.answer[0]}!`;
      const country = make("small", "", view.answer[0] === view.answer[1] ? "" : view.answer[1]);
      from.append(city, country);
    } else {
      city.append(view.letter, smudge(view.letter ? 8 : 10), make("span", "pc-hidden", view.letter ? " and then a smudge" : "a smudge"));
      from.append(city);
    }

    const side = make("div", "pc-side");
    const post = make("div", "pc-post");
    const points = view.answer ? state.score : view.max - view.guesses.length;
    post.append(stamp(points), postmark(state.day));
    const address = make("div", "pc-address");
    address.setAttribute("aria-hidden", "true");
    address.append(...["To: You", "The Group Chat", "Planet Earth"].map((line) => make("span", "", line)));
    side.append(post, address);

    const text = make("div", "pc-text");
    const lines = make("ol");
    lines.setAttribute("aria-label", "What Jake wrote");
    view.lines.forEach((line, i) => lines.append(make("li", i >= fresh ? "pc-fresh" : "", line)));
    for (let i = 0; i < view.smudged; i++) {
      const line = make("li", "pc-blurry");
      line.append(smudge([24, 21, 26, 23][i % 4]), make("span", "pc-hidden", "Smudged"));
      lines.append(line);
    }
    text.append(lines, make("p", "pc-sign", view.answer ? (view.won ? "You found me! — Jake" : "I waited at the airport all day. — Jake") : "— Jake"));

    paper.append(side, from, text);
    card.append(paper);
    return card;
  };

  // ---- the guesses -------------------------------------------------------------------

  const arrow = (turn) => {
    const picture = svg("svg", { class: "pc-arrow", viewBox: "0 0 24 24", "aria-hidden": "true" });
    picture.append(svg("path", { d: "M12 2l8 9h-5v11H9V11H4z", transform: `rotate(${turn} 12 12)` }));
    return picture;
  };

  const drawGuesses = (view) => {
    const list = make("ol", "pc-guesses");
    list.setAttribute("aria-label", "Your guesses, latest first");
    list.reversed = true;
    for (const guess of [...view.guesses].reverse()) {
      const item = make("li", guess.right ? "pc-right" : "");
      const mark = make("span", "pc-mark", guess.mark);
      mark.setAttribute("aria-hidden", "true");
      const words = make("span", "pc-words");
      words.append(make("b", "", guess.city === guess.country ? guess.city : `${guess.city}, ${guess.country}`));
      if (guess.right) {
        words.append(make("span", "", "That's where Jake is!"));
        item.append(mark, words);
      } else {
        words.append(make("span", "", `${guess.words}: ${guess.km} km / ${guess.miles} mi, go ${guess.way}`));
        item.append(mark, words, arrow(guess.turn));
      }
      list.append(item);
    }
    return list;
  };

  // ---- the game ------------------------------------------------------------------------

  games.postcard = {
    help: "Jake mailed a postcard, then smudged it. Read what's left and guess his city. Each wrong guess clears up another line and points the way for the shortest flight.",
    day: "",
    made: 0, // guesses the last time it was drawn
    typed: "",

    draw(root, view, play, state) {
      const sameDay = this.day === state.day;
      const counted = sameDay && view.guesses.length > this.made;
      const wasTyping = root.contains(document.activeElement);
      const clear = view.lines.length;
      const fresh = counted ? Math.min(clear, this.made + 1) : clear; // lines from here on have just cleared up
      if (!sameDay || counted) this.typed = "";
      this.day = state.day;
      this.made = view.guesses.length;

      const card = drawCard(view, state, fresh);
      if (view.answer) {
        root.replaceChildren(card, drawGuesses(view));
        if (counted) card.scrollIntoView({ block: "start" });
        return;
      }
      const picker = this.drawPicker(view, play);
      root.replaceChildren(card, picker, drawGuesses(view));
      // On a phone, leave the box alone so the keyboard doesn't cover the new line.
      if (sameDay && wasTyping && matchMedia("(pointer: fine)").matches) $("pc-input").focus({ preventScroll: true });
      if (!counted) return;
      $("pc-hint").textContent = view.lines.length > fresh ? "Not there, but another line cleared up!" : "Not there, but now you can read the first letter!";
      (card.querySelector(".pc-fresh") ?? card).scrollIntoView({ block: "nearest" });
    },

    drawPicker(view, play) {
      const guessed = new Set(view.guesses.map((guess) => guess.city));
      const cities = view.cities.map(([name, country, ...also]) => {
        const label = name === country ? name : `${name}, ${country}`;
        const typed = [label, ...also].map(plain); // what the start of the typed text can match
        return { name, country, label, typed, exact: [plain(name), ...typed], words: ` ${plain([name, ...also, country].join(" "))}` };
      });
      const find = (text) => cities.find((city) => city.exact.includes(plain(text)));

      const picker = make("div", "pc-picker");
      const label = make("label", "", "Where is Jake? ");
      label.htmlFor = "pc-input";
      label.append(make("span", "", `Guess ${view.guesses.length + 1} of ${view.max}`));
      const input = make("input");
      input.id = "pc-input";
      input.type = "text";
      input.maxLength = 60;
      input.placeholder = "Type a city";
      input.autocomplete = "off";
      input.spellcheck = false;
      input.enterKeyHint = "go";
      input.setAttribute("autocorrect", "off");
      input.setAttribute("aria-describedby", "pc-hint");
      input.value = this.typed;
      const go = make("button", "main", "Guess");
      go.type = "button";
      const list = make("ul", "pc-found");
      list.setAttribute("aria-label", "Matching cities");
      const hint = make("p", "pc-hint");
      hint.id = "pc-hint";
      hint.setAttribute("role", "status");

      const pick = (city) => {
        this.typed = input.value = city.label;
        list.replaceChildren();
        hint.textContent = guessed.has(city.name) ? `You already guessed ${city.name}.` : "";
        go.focus();
      };

      const search = () => {
        const text = plain(input.value);
        const starts = cities.filter((city) => city.typed.some((typed) => typed.startsWith(text)));
        const inside = cities.filter((city) => !starts.includes(city) && city.words.includes(` ${text}`));
        const found = text ? [...starts, ...inside] : [];
        list.replaceChildren(
          ...found.slice(0, SHOWN).map((city) => {
            const button = make("button");
            button.type = "button";
            button.append(make("b", "", city.name), make("span", "", guessed.has(city.name) ? "already guessed" : city.country));
            button.addEventListener("click", () => pick(city));
            const item = make("li");
            item.append(button);
            return item;
          }),
        );
        const more = found.length - SHOWN;
        if (text && !found.length) hint.textContent = "No city like that. Try another one!";
        else hint.textContent = more > 0 ? `${more} more. Keep typing!` : "";
        return found;
      };

      const guess = () => {
        const city = find(input.value);
        if (!city) hint.textContent = input.value.trim() ? "Pick a city from the list first." : "Type a city first.";
        else if (guessed.has(city.name)) hint.textContent = `You already guessed ${city.name}.`;
        else return play({ city: city.name });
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

      const box = make("div", "pc-box");
      box.append(input, go);
      picker.append(label, box, list, hint);
      return picker;
    },

    // Start typing anywhere and it goes in the box.
    key(event) {
      const input = $("pc-input");
      if (input && event.target !== input && /^\p{L}$/u.test(event.key)) input.focus();
    },
  };
}
