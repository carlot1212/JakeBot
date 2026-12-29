// Jake's Shelf. Players tap an object, then a spot, until the shelf is full, and then check it.
// Arranging only happens here. The bot just hears about checks.
{
  const SPOTS = ["Top left", "Top middle", "Top right", "Middle left", "Center", "Middle right", "Bottom left", "Bottom middle", "Bottom right"];

  // The cat on top of the shelf. It opens its eyes when they win.
  const CAT = `
    <svg viewBox="0 0 132 50" aria-hidden="true">
      <path class="tail" d="M104 45c20 2 24-16 11-18"/>
      <path class="body" d="M22 50C20 26 46 15 70 17c25 2 41 15 41 33z"/>
      <path class="stripe" d="M66 18c3 4 4 8 3 12M79 19c3 4 4 8 3 12M91 24c2 3 3 6 2 10"/>
      <path class="head" d="M14 32 16 12l11 8q6-2 12 0l11-8 2 20c1 11-8 17-19 17s-20-6-19-17z"/>
      <path class="ear" d="M19 24l1-6 5 4zM47 24l-1-6-5 4z"/>
      <path class="shut" d="M20 32q4 4 8 0M38 32q4 4 8 0"/>
      <g class="open"><circle cx="24" cy="31" r="4"/><circle cx="42" cy="31" r="4"/><path d="M24 28v6M42 28v6"/></g>
      <path class="nose" d="M31 37h4l-2 2.5z"/>
      <path class="mouth" d="M33 39.5q-2 3-4 1.5M33 39.5q2 3 4 1.5"/>
    </svg>`;

  games.shelf = {
    help:
      "Use the clues to work out where everything goes. Tap an object, then a spot. Tap one on the shelf to move or swap it. " +
      "“Directly above” means one shelf up. An object with no clue gets the spot that's left.",

    day: "",
    checks: 0, // how many checks had been used when we last drew
    placed: [], // the number of the object in each spot, or null
    held: null, // the number of the object they've picked up
    landed: null, // the spot they just put something in
    crossed: new Set(), // the clues they've crossed off

    draw(root, view, play, state) {
      const last = view.tries.at(-1);
      const newDay = state.day !== this.day;
      const checked = !newDay && view.tries.length > this.checks;
      if (newDay) this.crossed.clear();
      if (newDay || view.tries.length !== this.checks) {
        this.placed = last ? [...last.placed] : SPOTS.map(() => null);
        this.held = null;
        for (const clue of last?.broken ?? []) this.crossed.delete(clue);
      }
      this.day = state.day;
      this.checks = view.tries.length;
      this.paint(root, view, play);
      if (checked) {
        root.querySelector(".wall").scrollIntoView({ block: "nearest" });
        root.querySelector(".news").focus({ preventScroll: true }); // so screen readers read it out
      }
    },

    // Draws everything again, after a tap or a check. focus is the data-key of the button to go back to.
    paint(root, view, play, focus) {
      const change = (key) => this.paint(root, view, play, key);
      root.replaceChildren(
        view.answer ? this.finishedShelf(view) : this.shelf(view, change),
        ...(view.answer ? [] : [this.box(view, change)]),
        this.clues(view, change),
        ...(view.answer ? [] : [this.checkButton(view, play)]),
      );
      this.landed = null;
      if (focus) root.querySelector(`[data-key="${focus}"]`)?.focus({ preventScroll: true });
    },

    // ---- the shelf -------------------------------------------------------------

    shelf(view, change) {
      const wall = this.wall(view, "playing");
      SPOTS.forEach((where, spot) => {
        const thing = this.placed[spot];
        const object = view.objects[thing];
        const held = object && thing === this.held;
        const button = this.spot("button", object);
        button.type = "button";
        button.dataset.key = `spot-${spot}`;
        button.classList.toggle("held", Boolean(held));
        button.classList.toggle("landed", spot === this.landed);
        button.classList.toggle("open", !object && this.held !== null);
        button.setAttribute("aria-pressed", Boolean(held));
        button.setAttribute("aria-label", `${where}: ${object ? object.name : "empty"}`);
        button.addEventListener("click", () => {
          this.tapSpot(spot);
          change(`spot-${spot}`);
        });
        wall.querySelector(".case").append(button);
      });
      return wall;
    },

    tapSpot(spot) {
      const here = this.placed[spot];
      if (this.held === null || this.held === here) {
        this.held = this.held === null ? here : null; // pick it up, or put it back down
        return;
      }
      const from = this.placed.indexOf(this.held);
      if (from >= 0) this.placed[from] = here; // swap them
      this.placed[spot] = this.held;
      this.landed = spot;
      this.held = null;
    },

    finishedShelf(view) {
      const won = view.tries.at(-1).right === SPOTS.length;
      const wall = this.wall(view, won ? "won" : "lost");
      view.answer.forEach((thing, spot) => {
        const object = view.objects[thing];
        const cell = this.spot("div", object);
        const right = this.placed[spot] === thing;
        cell.setAttribute("role", "img");
        cell.setAttribute("aria-label", `${SPOTS[spot]}: ${object.name}${right && !won ? ", you had this right" : ""}`);
        if (right && !won) cell.append(make("span", "tick", "✓"));
        wall.querySelector(".case").append(cell);
      });
      return wall;
    },

    // The cat, an empty shelf, and a line about how it's going.
    wall(view, className) {
      const wall = make("div", `wall ${className}`);
      const cat = make("div", "cat");
      cat.innerHTML = CAT;
      const news = make("p", "news", this.news(view));
      news.tabIndex = -1;
      wall.append(cat, make("div", "case"), news);
      return wall;
    },

    spot(tag, object) {
      const spot = make(tag, "spot");
      spot.append(make("span", "nook", object?.icon), make("span", "plate", object?.name));
      return spot;
    },

    news(view) {
      const used = view.tries.length;
      const left = view.checks - used;
      const checks = `${left} ${left === 1 ? "check" : "checks"} left.`;
      if (!used) return checks;
      const { right, broken } = view.tries[used - 1];
      if (right === SPOTS.length) return used === 1 ? "Perfect on the first check!" : "Everything's in its place!";
      if (view.answer) return `You had ${right} of 9 right at the end${right ? ", marked ✓" : ""}. This is where everything goes.`;
      const clues = `${broken.length} ${broken.length === 1 ? "clue is" : "clues are"} broken`;
      return `Last check: ${right} of 9 in the right spot, and ${clues}. ${checks}`;
    },

    // ---- the box of objects that aren't on the shelf yet -------------------------

    box(view, change) {
      const box = make("div", "box");
      const list = make("div", "things");
      view.objects.forEach((object, thing) => {
        if (this.placed.includes(thing)) return;
        const button = make("button", "thing");
        button.type = "button";
        button.dataset.key = `thing-${thing}`;
        button.setAttribute("aria-pressed", this.held === thing);
        const icon = make("span", "icon", object.icon);
        icon.setAttribute("aria-hidden", "true");
        button.append(icon, make("span", "", object.name));
        button.addEventListener("click", () => {
          this.held = this.held === thing ? null : thing;
          change(`thing-${thing}`);
        });
        list.append(button);
      });
      const count = list.childElementCount;
      box.append(make("p", "quiet", count ? `In the box: ${count} to put away` : "The box is empty. Does the shelf fit every clue?"));
      if (count) box.append(list);

      const from = this.held === null ? -1 : this.placed.indexOf(this.held);
      if (from >= 0) {
        const { held } = this;
        const back = make("button", "back", `Put the ${view.objects[held].name} back in the box`);
        back.type = "button";
        back.addEventListener("click", () => {
          this.placed[from] = null;
          this.held = null;
          change(`thing-${held}`);
        });
        box.append(back);
      }
      return box;
    },

    // ---- the clues ---------------------------------------------------------------

    clues(view, change) {
      const section = make("div", "clues");
      const list = make("ul");
      const broken = (!view.answer && view.tries.at(-1)?.broken) || [];
      section.append(make("h2", "", "Clues"));
      if (!view.answer) section.append(make("p", "quiet", "Tap one to cross it off."));
      view.clues.forEach((clue, number) => {
        const row = make(view.answer ? "div" : "button", "clue");
        const icons = make("span", "icons", clue.who.map((thing) => view.objects[thing].icon).join(" "));
        icons.setAttribute("aria-hidden", "true");
        row.append(icons, make("span", "text", clue.text));
        if (broken.includes(number)) {
          row.classList.add("broken");
          row.append(make("b", "", "✗ Broken"));
        }
        if (!view.answer) {
          row.type = "button";
          row.dataset.key = `clue-${number}`;
          row.classList.toggle("about", clue.who.includes(this.held)); // it's about the object they're holding
          row.setAttribute("aria-pressed", this.crossed.has(number));
          row.addEventListener("click", () => {
            if (!this.crossed.delete(number)) this.crossed.add(number);
            change(`clue-${number}`);
          });
        }
        const item = make("li");
        item.append(row);
        list.append(item);
      });
      section.append(list);
      return section;
    },

    // ---- checking ------------------------------------------------------------------

    checkButton(view, play) {
      const full = !this.placed.includes(null);
      const again = view.tries.some((past) => past.placed.every((thing, spot) => thing === this.placed[spot]));
      const text = !full ? "Fill the shelf to check it" : again ? "Move something to check again" : "Check the shelf";
      const button = make("button", "main", text);
      button.type = "button";
      button.disabled = !full || again;
      button.addEventListener("click", () => play({ placed: this.placed }));
      return button;
    },
  };
}
