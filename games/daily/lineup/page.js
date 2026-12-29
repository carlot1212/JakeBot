// Draws Jake's Line-Up: a school photo on top, and the line itself as a list to put in order.
// Cards are numbers from 0 to 7, and `order` is the line as the player has it now.
{
  const PLACES = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"];
  const calm = matchMedia("(prefers-reduced-motion: reduce)");

  const button = (className, text, label, action) => {
    const element = make("button", className, text);
    element.type = "button";
    if (label) element.setAttribute("aria-label", label);
    element.addEventListener("click", action);
    return element;
  };

  games.lineup = {
    help: "Tap a card, then tap where it goes, or use the arrows. A photo checks the line: cards in the right place stay put. The sooner they're right, the more points they're worth.",

    day: "", // which day `order` belongs to
    taken: 0, // photos taken so far
    order: [],
    picked: null, // the card that's being moved

    leave() {
      this.picked = null;
    },

    draw(root, view, play, state) {
      const last = view.photos.at(-1);
      const sameDay = state.day === this.day;
      const flash = sameDay && view.photos.length > this.taken; // not when the game is reopened
      if (!sameDay || view.photos.length !== this.taken) {
        this.order = last ? [...last.order] : view.cards.map((_, card) => card);
        this.picked = null;
      }
      this.day = state.day;
      this.taken = view.photos.length;
      const pressed = document.activeElement?.matches("#d-game .main");
      this.view = view;
      this.locked = new Set(last?.right);

      this.stage = make("div", "stage");
      this.stage.setAttribute("aria-hidden", "true"); // the list says the same in words
      this.tip = make("p", "tip", this.news());
      this.tip.setAttribute("role", "status");
      this.tip.tabIndex = -1;
      this.list = make("ol", "line");
      root.replaceChildren(
        this.stage,
        make("h2", "", view.title),
        this.tip,
        make("p", "end first", view.first),
        this.list,
        make("p", "end last", view.last),
      );
      this.drawStage();
      if (view.answer) {
        this.drawAnswer();
      } else {
        this.drawLine();
        const left = view.max - view.photos.length;
        const go = button("main", "📸 Take the photo", "", () => play({ order: this.order }));
        go.append(make("small", "", left === 1 ? "This is the last one" : `${left} left`));
        root.append(go);
        if (pressed && !flash) go.focus({ preventScroll: true }); // the photo didn't count, so let them press it again
      }
      if (flash) {
        this.stage.append(make("div", "flash"));
        // The button was at the bottom, so go back up to the photo. The focus gets the news read out.
        this.tip.focus({ preventScroll: true });
        this.stage.scrollIntoView({ block: "nearest" });
      }
    },

    news() {
      const { photos, cards, max, answer } = this.view;
      const right = this.locked.size;
      if (answer) return right === cards.length ? "Everyone's in place. What a photo!" : "Out of photos! Here's how they should stand.";
      const worth = max - photos.length;
      const points = `Cards you get right on this photo are worth ${worth} point${worth === 1 ? "" : "s"} each.`;
      if (!photos.length) return points;
      return `${right ? `${right} of ${cards.length} in place!` : "Nobody's in place yet."} ${points}`;
    },

    // ---- moving cards -----------------------------------------------------------

    // Put a card in another one's place. The cards in between move along, around the ones that are locked.
    put(card, target) {
      const line = this.order.filter((c) => !this.locked.has(c));
      const place = line.indexOf(target);
      line.splice(line.indexOf(card), 1);
      line.splice(place, 0, card);
      this.order = this.order.map((c) => (this.locked.has(c) ? c : line.shift()));
      this.picked = null;
      this.tip.textContent = `${this.view.cards[card].name} is now ${PLACES[this.order.indexOf(card)]}.`;
      this.drawStage();
      this.drawLine(true);
    },

    tap(card) {
      if (this.picked !== null && this.picked !== card) {
        const moved = this.picked;
        this.put(moved, card);
        this.focus(moved, "card");
        return;
      }
      this.picked = this.picked === null ? card : null;
      const { name } = this.view.cards[card];
      this.tip.textContent = this.picked === null ? `${name} stays ${PLACES[this.order.indexOf(card)]}.` : `Where does ${name} go? Tap a place.`;
      this.drawLine();
      this.focus(card, "card");
    },

    step(card, by) {
      const line = this.order.filter((c) => !this.locked.has(c));
      this.put(card, line[line.indexOf(card) + by]);
      this.focus(card, by < 0 ? "up" : "down");
    },

    // Drawing the line again makes new buttons, so give the focus back.
    focus(card, which) {
      const row = this.list.children[this.order.indexOf(card)];
      const element = row.querySelector(`.${which}`);
      (element.disabled ? row.querySelector(".card") : element).focus();
    },

    // ---- drawing ------------------------------------------------------------------

    drawStage() {
      const { cards, answer } = this.view;
      const order = answer ? answer.map((right) => right.card) : this.order;
      const spots = order.map((card, i) => {
        const right = this.locked.has(card);
        const spot = make("div", `spot ${right ? "right" : answer ? "wrong" : ""}`);
        spot.style.setProperty("--i", i);
        spot.append(make("span", "head", cards[card].picture), make("span", "body", right ? "✓" : answer ? "✕" : ""), make("span", "step", i + 1));
        return spot;
      });
      const group = make("div", "group");
      group.append(...spots);
      this.stage.replaceChildren(group);
    },

    drawLine(slide = false) {
      const before = slide ? new Map([...this.list.children].map((row) => [row.dataset.card, row.offsetTop])) : null;
      const free = this.order.filter((card) => !this.locked.has(card));
      this.list.replaceChildren(
        ...this.order.map((card, i) => {
          const { picture, name } = this.view.cards[card];
          const row = make("li", "row");
          row.dataset.card = card;
          row.append(make("span", "place", i + 1));
          if (this.locked.has(card)) {
            row.classList.add("locked");
            row.append(this.face(make("div", "card"), picture, name, "✓ In place"));
            return row;
          }

          const picking = this.picked !== null;
          const mine = this.picked === card;
          const tried = this.view.photos.some((photo) => photo.order[i] === card);
          const note = mine ? "Moving…" : picking ? "Put it here" : tried ? "✕ Not here" : "";
          const label = picking && !mine ? `Put ${this.view.cards[this.picked].name} here, ${PLACES[i]}, where ${name} is` : `${name}, ${PLACES[i]}${tried ? ", not right here" : ""}. Move it`;
          const face = this.face(button("card", "", label, () => this.tap(card)), picture, name, note);
          face.setAttribute("aria-pressed", mine);
          row.classList.toggle("picked", mine);
          row.classList.toggle("target", picking && !mine);

          const up = button("up", "▲", `Move ${name} up`, () => this.step(card, -1));
          const down = button("down", "▼", `Move ${name} down`, () => this.step(card, 1));
          up.disabled = card === free[0];
          down.disabled = card === free.at(-1);
          row.append(face, up, down);
          return row;
        }),
      );
      if (!slide || calm.matches) return;
      for (const row of this.list.children) {
        const by = before.get(row.dataset.card) - row.offsetTop;
        if (by) row.animate([{ transform: `translateY(${by}px)` }, { transform: "none" }], { duration: 180, easing: "ease-out" });
      }
    },

    // The right order, with the real values and how the player did.
    drawAnswer() {
      const { cards, photos, answer } = this.view;
      this.list.replaceChildren(
        ...answer.map(({ card, value }, i) => {
          const photo = photos.findIndex((taken) => taken.right.includes(card));
          const row = make("li", `row ${photo < 0 ? "missed" : "locked"}`);
          const face = this.face(make("div", "card"), cards[card].picture, cards[card].name, value);
          const how = photo < 0 ? `✕ You had it ${PLACES[photos.at(-1).order.indexOf(card)]}` : `✓ Photo ${photo + 1}`;
          face.append(make("span", "how", how));
          row.append(make("span", "place", i + 1), face);
          return row;
        }),
      );
    },

    // Fill a card: the picture, the name, and a line under it.
    face(card, picture, name, note) {
      const image = make("span", "picture", picture);
      image.setAttribute("aria-hidden", "true");
      const text = make("span", "text");
      text.append(make("b", "", name));
      if (note) text.append(make("small", "", note));
      card.append(image, text);
      return card;
    },
  };
}
