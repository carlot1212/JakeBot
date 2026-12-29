// Draws Jake's Stretch. What the bot sends is described in view() in game.py.
// It's all inside { }, so the names in here can't clash with another game's.
{
  const JAKE = `
    <svg viewBox="0 0 72 92" width="72" height="92" aria-hidden="true" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="M47 62 L42 85 M46 62 L27 85" stroke="#2a1a5e" stroke-width="9"/>
      <path d="M43 88 H33 M28 88 H18" stroke="#ffffff" stroke-width="8"/>
      <path d="M52 44 L47 60" stroke="#0f8f8c" stroke-width="19"/>
      <path d="M50 42 L8 43 M50 46 L8 51" stroke="#e9a679" stroke-width="6"/>
      <path d="M51 42 L36 43 M51 47 L36 48" stroke="#0f8f8c" stroke-width="9"/>
      <circle cx="8" cy="43" r="5" fill="#e9a679"/>
      <circle cx="8" cy="51" r="5" fill="#e9a679"/>
      <circle cx="56" cy="20" r="15" fill="#f2b88d"/>
      <path d="M43 12 A15 15 0 0 1 69 12 Q64 -1 55 4 Q46 1 43 12 Z" fill="#5a2f1c"/>
      <path d="M43 13 H69" stroke="#d81b5b" stroke-width="5" stroke-linecap="butt"/>
      <g class="calm" stroke="#2a1a5e" stroke-width="2.5">
        <path d="M48 20 V22 M57 20 V22 M47 28 Q52 32 57 27"/>
      </g>
      <g class="effort" stroke="#2a1a5e" stroke-width="2">
        <path d="M46 19 L50 21 L46 23 M60 19 L56 21 L60 23"/>
        <path d="M46 26 H58 V31 H46 Z M50 26 V31 M54 26 V31" fill="#ffffff"/>
        <path d="M36 9 Q31 16 36 18 Q41 16 36 9 Z" fill="#dff4ff"/>
      </g>
    </svg>`;

  const plural = (number, word) => `${number} ${word}${number === 1 ? "" : "s"}`;
  const quoted = (names) => names.map((name) => `“${name}”`).join(" and ");

  // The same as key() in game.py, so the page counts letters the way the bot does.
  const countLetters = (text) =>
    text.normalize("NFKD").toLowerCase().replace(/&/g, " and ").replace(/^\s*(a|an|the)\s+/, "").replace(/[^a-z]/g, "").length;

  // A finished prompt: what they said, what it was worth, and what else there was.
  const finished = (result, most) => {
    const box = make("div", "result");
    const top = make("p", "soft top");
    top.append(make("span", "", `Name ${result.ask}`), make("b", "", `${result.points} of ${most}`));
    const answer = make("p", "answer", result.answer ?? "Snapped!");
    if (result.answer) answer.append(make("small", "", ` ${plural(result.letters, "letter")}`));
    box.append(top, answer);
    if (result.typed) box.append(make("p", "soft", `You typed “${result.typed}”, which counts as ${result.answer}.`));
    if (result.misses.length) box.append(make("p", "soft", `Not on the list: ${quoted(result.misses)}.`));
    box.append(make("p", "soft", result.answer ? "You could also have said:" : "You could have said:"));
    const examples = make("ul");
    for (const example of result.examples) {
      const item = make("li", "", `${example.name} `);
      item.append(make("small", "", plural(example.letters, "letter")));
      examples.append(item);
    }
    box.append(examples);
    return box;
  };

  const game = {
    help: "Name one thing for each prompt. Every letter stretches the band. If it's not on Jake's list, the band snaps. A second snap scores 0.",

    day: "", // the day the rest of these are for
    typed: "", // what's in the box
    moves: 0, // how many answers have counted, to notice when there's a new one
    seen: 0, // how many finished prompts the player has moved on from
    pull: 0, // how far the band was stretched when it was last drawn, from 0 to 1

    draw(root, view, play, state) {
      const last = view.done.at(-1);
      let moves = view.now ? view.now.misses.length : 0;
      for (const result of view.done) moves += result.misses.length + (result.answer ? 1 : 0);
      const opened = game.day !== state.day;
      const counted = !opened && moves !== game.moves;
      if (opened) Object.assign(game, { day: state.day, seen: view.done.length, pull: 0 });
      if (opened || counted) game.typed = "";
      game.moves = moves;

      const snapped = counted && (view.now?.misses.length > 0 || last?.answer === null);
      const hadFocus = root.contains(document.activeElement); // only move the focus if it was in here
      const scene = game.scene(view, state, snapped);
      let focus;
      if (!view.now) {
        root.replaceChildren(scene, game.board(view));
        focus = root.querySelector("h2");
      } else if (view.done.length > game.seen) {
        const next = () => {
          game.seen = view.done.length;
          game.draw(root, view, play, state);
        };
        root.replaceChildren(scene, game.result(last, view.most, next));
        focus = root.querySelector("button");
      } else {
        root.replaceChildren(scene, game.question(view, play, state, scene));
        focus = root.querySelector("input");
      }
      if (hadFocus) focus.focus({ preventScroll: !view.now });
    },

    // Typing goes in the box, even if it wasn't tapped first.
    key(event) {
      if (/^\p{L}$/u.test(event.key) && !event.target.closest("input, button")) $("d-game").querySelector("input")?.focus();
    },

    leave() {
      game.day = "";
    },

    // ---- the band ------------------------------------------------------------------

    scene(view, state, snapped) {
      const pull = state.score / state.max;
      const scene = make("div", "scene");
      scene.setAttribute("role", "img");
      scene.setAttribute("aria-label", `The band is stretched to ${state.score} of ${state.max}.`);
      for (let points = 0; points <= state.max; points += view.most) {
        const tick = make("span", "tick", points);
        tick.style.setProperty("--pull", points / state.max);
        scene.append(tick);
      }
      const band = make("div", "band");
      if (view.now?.misses.length) band.append(make("span", "knot"));
      const jake = make("div", pull >= 0.6 ? "jake strain" : "jake");
      jake.innerHTML = JAKE; // a fixed drawing, with nothing in it from the bot or a player
      scene.append(make("div", "post"), make("div", "band ghost"), band, jake);
      if (snapped) scene.append(make("b", "snap", "SNAP!"));

      // Start where the band was, or slack if it just snapped, and let page.css stretch it from there.
      scene.style.setProperty("--pull", snapped ? 0 : game.pull);
      requestAnimationFrame(() => {
        scene.getBoundingClientRect(); // makes the browser take in the start first
        scene.style.setProperty("--pull", pull);
      });
      game.pull = pull;
      return scene;
    },

    // ---- the cards -------------------------------------------------------------------

    question(view, play, state, scene) {
      const { ask, needs, misses } = view.now;
      const form = make("form", "card");
      const title = make("h2", "", `Name ${ask}`);
      title.id = "s-ask";
      form.append(make("p", "soft", `Prompt ${view.done.length + 1} of ${view.count}`), title);
      if (misses.length) {
        const missed = make("p", "missed", `Not on the list: ${quoted(misses)}. Check the spelling or try something else. One more snap scores 0.`);
        missed.id = "s-missed";
        form.append(missed);
      }

      const input = make("input");
      const settings = {
        type: "text", maxlength: 60, autocomplete: "off", autocapitalize: "off", autocorrect: "off", spellcheck: "false",
        enterkeyhint: "go", "aria-labelledby": "s-ask", "aria-describedby": misses.length ? "s-missed s-hint" : "s-hint",
      };
      for (const [name, value] of Object.entries(settings)) input.setAttribute(name, value);
      input.value = game.typed;
      const hint = make("p", "soft");
      hint.id = "s-hint";
      form.append(input, hint, make("button", "main", "Stretch!"));

      const half = Math.ceil(view.most / 2);
      const typing = () => {
        game.typed = input.value;
        const letters = countLetters(game.typed);
        const points = needs.filter((need) => letters >= need).length;
        hint.textContent = letters
          ? `${plural(letters, "letter")}: worth up to ${plural(points, "point")} if it's on the list.`
          : `${needs[half - 1]} letters gets ${half} points, and ${needs[view.most - 1]} or more gets all ${view.most}.`;
        // The dashed band shows how far this answer would reach.
        const ghost = scene.querySelector(".ghost");
        ghost.style.setProperty("--pull", (state.score + points) / state.max);
        ghost.classList.toggle("on", points > 0);
      };
      typing();
      input.addEventListener("input", typing);
      form.addEventListener("submit", (event) => {
        event.preventDefault();
        if (game.typed.trim()) play({ prompt: view.done.length, answer: game.typed });
        else input.focus();
      });
      return form;
    },

    result(result, most, next) {
      const card = make("div", "card");
      const details = finished(result, most);
      details.id = "s-result";
      const button = make("button", "main", "Next prompt");
      button.type = "button";
      button.setAttribute("aria-describedby", "s-result");
      const drawn = Date.now();
      button.addEventListener("click", () => {
        if (Date.now() - drawn > 400) next(); // so a double tap on Stretch! doesn't skip this
      });
      card.append(details, button);
      return card;
    },

    board(view) {
      const card = make("div", "card");
      const title = make("h2", "", "Today's stretches");
      title.tabIndex = -1; // so the focus can go here when the game ends
      const list = make("ol");
      for (const result of view.done) {
        const item = make("li");
        item.append(finished(result, view.most));
        list.append(item);
      }
      card.append(title, list);
      return card;
    },
  };

  games.stretch = game;
}
