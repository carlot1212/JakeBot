// Jake's Yard Sale: five tables with blank price tags, and the deals Jake remembers.
// The bot (game.py) makes the puzzle and checks the prices.

games.yardsale = {
  help: "Jake lost his price tags, but he remembers some deals. Work out what each thing costs. It's always whole dollars, and prices you get right on the first try score double.",

  typed: [], // what's in each price box
  typedFor: "", // the day and try that was for

  draw(root, view, play, state) {
    const now = `${state.day} try ${view.tries.length}`;
    if (this.typedFor !== now) {
      this.typedFor = now;
      const last = view.tries.at(-1);
      this.typed = view.things.map((_, i) => (last ? String(last[i].price) : ""));
    }
    const enter = () => play({ prices: view.things.map((thing, i) => thing.price ?? (Number(this.typed[i]) || null)) });

    // Drawing replaces everything, so keep the keyboard focus where it was.
    const focused = root.contains(document.activeElement) ? document.activeElement.id : "";
    root.replaceChildren(this.fence(), this.sign(view, state.over), this.tables(view, enter));
    if (view.tries.length) root.append(this.tries(view));
    if (!state.over) root.append(...this.button(view, enter)); // last, so the bot's notes show up right under it
    if (view.steps) root.append(this.steps(view));
    if (focused) ($(focused) ?? $("yard-go"))?.focus({ preventScroll: true });
  },

  // ---- the deals ----------------------------------------------------------------

  sign(view, over) {
    const sign = make("section", over ? "sign" : "sign stays");
    const title = make("div", "title");
    title.append(make("h2", "", "Deals Jake remembers"), make("span", "", `$1 to $${view.highest} each`));
    const list = make("ol");
    for (const deal of view.deals) {
      const item = make("li");
      item.append(this.words(view, deal));
      list.append(item);
    }
    sign.append(title, list);
    return sign;
  },

  // Swaps the {2} in a deal for thing number 2, and {2}s for more than one of them.
  words(view, text) {
    const line = make("span");
    for (const part of text.split(/(\{\d\}s?)/)) {
      const thing = view.things[part.match(/^\{(\d)\}/)?.[1]];
      line.append(thing ? this.thing(thing, part.endsWith("s")) : part);
    }
    return line;
  },

  thing(thing, several = false) {
    const name = make("span", "thing");
    name.append(this.picture(thing.icon), ` ${several ? thing.plural : thing.name}`);
    if (thing.price !== null) name.append(" ", make("span", "known", `$${thing.price}${several ? " each" : ""}`));
    return name;
  },

  // An emoji that screen readers skip, because the name is always next to it.
  picture(icon, className = "") {
    const picture = make("span", className, icon);
    picture.setAttribute("aria-hidden", "true");
    return picture;
  },

  // ---- the tables ---------------------------------------------------------------

  tables(view, enter) {
    const list = make("ul", "tables");
    view.things.forEach((thing, i) => {
      const table = make("li", "table");
      const top = make("div", "top");
      const cloth = make("div", "cloth");
      const about = make("p", "about");
      const hint = make("p", "hint", this.hint(view, i));
      hint.id = `yard-hint-${i}`;
      about.append(make("b", "", thing.name), ` ${thing.about}`);
      cloth.append(about, hint);
      if (thing.price === null) {
        top.append(this.picture(thing.icon, "icon"), this.priceBox(thing, i, view.highest, enter));
      } else {
        table.classList.add(thing.rightOn ? "right" : "missed");
        if (thing.rightOn === view.tries.length) table.classList.add("new");
        top.append(this.picture(thing.icon, "icon"), make("span", "tag", `$${thing.price}`));
      }
      table.append(top, cloth);
      list.append(table);
    });
    return list;
  },

  hint(view, i) {
    const last = view.tries.at(-1)?.[i];
    const { price, rightOn } = view.things[i];
    if (!last) return "";
    if (rightOn) return `✓ Right on try ${rightOn}`;
    if (price !== null) return `✗ You said $${last.price}`;
    return last.is === "more" ? `▲ Costs more than $${last.price}` : `▼ Costs less than $${last.price}`;
  },

  priceBox(thing, i, highest, enter) {
    const box = make("div", "price");
    const tag = make("label", "tag blank", "$");
    const input = make("input");
    input.id = `yard-price-${i}`;
    input.inputMode = "numeric";
    input.autocomplete = "off";
    input.maxLength = 2;
    input.placeholder = "?";
    input.value = this.typed[i];
    input.setAttribute("aria-label", `Price of the ${thing.name} in dollars`);
    input.setAttribute("aria-describedby", `yard-hint-${i}`);

    const change = (step) => {
      const price = Number(this.typed[i]);
      // From an empty box, plus starts at the cheapest price and minus at the highest.
      const next = price ? Math.min(highest, Math.max(1, price + step)) : step > 0 ? 1 : highest;
      this.typed[i] = input.value = String(next);
    };
    const button = (sign, step, words) => {
      const element = make("button", "step", sign);
      element.type = "button";
      element.id = `yard-${words}-${i}`;
      element.setAttribute("aria-label", `${thing.name}, one dollar ${words}`);
      element.addEventListener("click", () => change(step));
      return element;
    };

    input.addEventListener("input", () => {
      this.typed[i] = input.value = input.value.replace(/\D/g, "");
    });
    input.addEventListener("focus", () => input.select());
    input.addEventListener("keydown", (event) => {
      if (event.key === "Enter") enter();
      else if (event.key === "ArrowUp") change(1);
      else if (event.key === "ArrowDown") change(-1);
      else return;
      event.preventDefault();
    });
    tag.append(input);
    box.append(button("−", -1, "less"), tag, button("+", 1, "more"));
    return box;
  },

  button(view, enter) {
    const go = make("button", "main", "Put the tags on");
    go.type = "button";
    go.id = "yard-go";
    go.setAttribute("aria-describedby", "yard-left");
    go.addEventListener("click", enter);
    const right = view.things.filter((thing) => thing.rightOn).length;
    const left = make("p", "left", `Try ${view.tries.length + 1} of ${view.maxTries}`);
    left.id = "yard-left";
    if (view.tries.length) left.append(` · ${right} of ${view.things.length} right so far`);
    return [go, left];
  },

  // ---- after a try ----------------------------------------------------------------

  tries(view) {
    const box = make("section", "box");
    const list = make("ol", "tries");
    const marks = { right: ["✓", "right"], more: ["▲", "costs more"], less: ["▼", "costs less"] };
    view.tries.forEach((prices, n) => {
      const row = make("li");
      row.append(make("b", "", `Try ${n + 1}`));
      prices.forEach((guess, i) => {
        const [mark, words] = marks[guess.is];
        const cell = make("span", `guess ${guess.is}`);
        cell.setAttribute("role", "img");
        cell.setAttribute("aria-label", `${view.things[i].name}, $${guess.price}, ${words}`);
        cell.append(make("span", "", view.things[i].icon), make("span", "", `$${guess.price} ${mark}`));
        row.append(cell);
      });
      list.append(row);
    });
    box.append(make("h2", "", "Your tries"), list, make("p", "key", "✓ right · ▲ costs more · ▼ costs less"));
    return box;
  },

  steps(view) {
    const box = make("section", "box");
    const list = make("ol", "steps");
    for (const { deals, thing, price } of view.steps) {
      const numbers = deals.map((deal) => deal + 1);
      const { icon, name } = view.things[thing];
      const item = make("li", "", numbers.length > 1 ? `Deals ${numbers.join(" and ")} together: ` : `Deal ${numbers[0]}: `);
      item.append(this.picture(icon), ` ${name} is `, make("b", "", `$${price}`));
      list.append(item);
    }
    box.append(make("h2", "", "One way to work it out"), list);
    return box;
  },

  // ---- the fence and the bunting ----------------------------------------------------

  fence() {
    const svg = (tag, attributes, text = "") => {
      const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
      element.textContent = text;
      return element;
    };
    const picture = svg("svg", { class: "fence", viewBox: "0 0 600 104", "aria-hidden": "true" });
    for (const y of [58, 84]) picture.append(svg("rect", { class: "wood", x: 0, y, width: 600, height: 8 }));
    for (let x = 5; x < 600; x += 30) picture.append(svg("path", { class: "wood", d: `M${x} 104V50l10-12 10 12V104z` }));

    const hang = (x) => 6 + 20 * Math.sin((Math.PI * (x % 300)) / 300); // the string droops twice
    const points = Array.from({ length: 61 }, (_, i) => `${i * 10},${hang(i * 10)}`);
    picture.append(svg("polyline", { class: "string", points: points.join(" ") }));
    [..."★YARD★SALE★"].forEach((letter, i) => {
      const x = 30 + i * 54;
      const y = hang(x);
      picture.append(
        svg("path", { class: `flag flag-${i % 4}`, d: `M${x - 24} ${hang(x - 24)}L${x + 24} ${hang(x + 24)}L${x} ${y + 54}z` }),
        svg("text", { x, y: y + 23, "text-anchor": "middle" }, letter),
      );
    });
    return picture;
  },
};
