// Draws Jake's Tune and makes its sounds. The rules are in game.py.
{
  // ---- Settings: change these to taste ----
  const VOLUME = 0.25; // from 0 to 1
  // Each bar's sound is a few pure tones on top of each other, like a real wooden bar:
  // [times the note's pitch, how loud, seconds until it fades out]
  const TONES = [[1, 0.5, 1.1], [4, 0.09, 0.25], [10, 0.025, 0.07]];

  const SAYS = { right: ["✓", "right"], high: ["▲", "too high"], low: ["▼", "too low"] };

  // A shelf in Jake's music room: a lamp, a framed note, a metronome, some books and a plant.
  const SHELF = `
    <svg viewBox="0 0 600 84">
      <circle cx="92" cy="34" r="34" fill="#ffd98a" opacity=".16"/>
      <circle cx="92" cy="34" r="22" fill="#ffd98a" opacity=".2"/>
      <path d="M89 44h6v26h-6z" fill="#b98545"/><path d="M76 70h32v4H76z" fill="#b98545"/>
      <path d="M80 20h24l11 26H69z" fill="#ffdf9c"/>
      <g fill="none" stroke="#b98545" stroke-width="4"><path fill="#f6e7cd" d="M196 14h44v44h-44z"/></g>
      <path d="M213 46a6 5 0 1 1-1-4V24l15-4v20a6 5 0 1 1-2-3V27l-12 3z" fill="#7a3b2e"/>
      <path d="M300 14h20l12 60h-44z" fill="#8a5230"/><path d="M304 22h12l7 38h-26z" fill="#f6e7cd"/>
      <path d="M310 60l15-46" stroke="#3a2214" stroke-width="3"/><path d="M314 29l11 4-3 9-11-4z" fill="#f3b74f"/>
      <path d="M388 30h12v44h-12z" fill="#e0705a"/><path d="M402 24h10v50h-10z" fill="#f2c84b"/>
      <path d="M414 34h14v40h-14z" fill="#7dbb6a"/><path d="M431 36l11-4 14 40-11 4z" fill="#6db1da"/>
      <g fill="#7dbb6a"><path d="M519 54c-26-4-34-20-32-34 18 2 32 14 32 34z"/><path d="M521 54c26-6 32-24 28-40-18 4-30 20-28 40z"/><path d="M516 54c-6-20-2-36 6-46 10 14 8 32 2 46z" fill="#98cf84"/></g>
      <path d="M502 52h36l-5 22h-26z" fill="#d98a5b"/>
      <path d="M20 74h560v8H20z" fill="#8a5230"/><path d="M20 74h560v2H20z" fill="#b98545"/>
    </svg>`;

  const button = (className, text, action) => {
    const element = make("button", className, text);
    element.type = "button";
    element.addEventListener("click", action);
    return element;
  };

  const tune = (games.tune = {
    help: "Jake hums a tune he just made up. Listen, then tap the bars to play it back. The notes you get right stay put.",

    // ---- what they've put in so far -------------------------------------------
    day: "",
    tries: 0,
    mine: [], // the bar in each slot, or null
    at: 0, // the slot the next note goes in, or null if they're all full
    undos: [], // earlier copies of mine and at
    watching: false,
    muted: false,
    sent: false, // waiting for the result of a check

    // From the last draw()
    view: null,
    state: null,
    play: null,
    parts: {},

    isRight(i) {
      return tune.view.tries.at(-1)?.marks[i] === "right";
    },

    // The first empty slot, looking from this one on and then from the start.
    nextEmpty(from) {
      const order = tune.mine.map((_, i) => (from + i) % tune.mine.length);
      return order.find((i) => tune.mine[i] === null) ?? null;
    },

    tap(bar) {
      tune.stop();
      tune.strike(bar);
      tune.wobble(bar);
      if (tune.state.over || tune.at === null) return; // just playing around
      tune.undos.push({ mine: [...tune.mine], at: tune.at });
      tune.parts.spoken.textContent = `Bar ${bar + 1} for note ${tune.at + 1}`;
      tune.mine[tune.at] = bar;
      tune.at = tune.nextEmpty(tune.at);
      tune.fill();
    },

    pick(i) {
      tune.at = i;
      tune.fill();
    },

    undo() {
      if (!tune.undos.length) return;
      tune.stop();
      Object.assign(tune, tune.undos.pop());
      tune.parts.spoken.textContent = "Undone";
      tune.fill();
    },

    clear() {
      tune.stop();
      tune.undos.push({ mine: [...tune.mine], at: tune.at });
      tune.mine = tune.mine.map((bar, i) => (tune.isRight(i) ? bar : null));
      tune.at = tune.nextEmpty(0);
      tune.parts.spoken.textContent = "Cleared";
      tune.fill();
    },

    check() {
      if (tune.mine.includes(null)) {
        tune.parts.status.textContent = `Fill all ${tune.mine.length} slots first.`;
        return;
      }
      tune.stop();
      tune.sent = true;
      tune.play({ notes: tune.mine });
    },

    key(event) {
      const number = /^[1-9]$/.test(event.key) ? Number(event.key) : 0;
      if (event.key === "Enter" && !event.target.closest?.("button")) {
        if (!event.repeat) tune.check();
      } else if (event.key === "Backspace") tune.undo();
      else if (number && number <= tune.view.bars.length) {
        if (!event.repeat) tune.tap(number - 1);
      } else return;
      event.preventDefault();
    },

    // ---- sound -------------------------------------------------------------------
    audio: null, // made at the first tap, because browsers don't allow sound before that
    volume: null, // everything goes through this, so muting is one switch
    playing: null, // the tune that's playing goes through this too, so it can be cut short
    timers: [],

    startAudio() {
      if (!tune.audio) {
        tune.audio = new (window.AudioContext ?? window.webkitAudioContext)();
        tune.volume = tune.audio.createGain();
        tune.volume.gain.value = tune.muted ? 0 : VOLUME;
        tune.volume.connect(tune.audio.destination);
      }
      if (tune.audio.state !== "running") tune.audio.resume().catch(() => {});
    },

    // Play one bar, now or some seconds from now.
    strike(bar, wait = 0, output = null) {
      tune.startAudio();
      const pitch = 440 * 2 ** ((tune.view.bars[bar] - 69) / 12);
      const start = tune.audio.currentTime + wait;
      for (const [times, loud, fade] of TONES) {
        const tone = tune.audio.createOscillator(); // a pure sine tone
        const shape = tune.audio.createGain();
        tone.frequency.value = pitch * times;
        // Up fast but not instantly, which would click, then a slow fade.
        shape.gain.setValueAtTime(0, start);
        shape.gain.linearRampToValueAtTime(loud, start + 0.008);
        shape.gain.exponentialRampToValueAtTime(0.0005, start + fade);
        tone.connect(shape).connect(output ?? tune.volume);
        tone.start(start);
        tone.stop(start + fade);
      }
    },

    // Play a row of notes; null is a silent one. showBars also wobbles the bars, so not for Jake's tune.
    hear(notes, showBars) {
      tune.stop();
      tune.startAudio();
      tune.playing = tune.audio.createGain();
      tune.playing.connect(tune.volume);
      let wait = 0.1;
      notes.forEach((bar, i) => {
        if (bar !== null) tune.strike(bar, wait, tune.playing);
        tune.timers.push(setTimeout(() => {
          tune.light(i, bar);
          if (showBars && bar !== null) tune.wobble(bar);
        }, wait * 1000));
        wait += tune.view.beats[i] * tune.view.speed;
      });
      tune.timers.push(setTimeout(() => tune.light(null, null), wait * 1000));
    },

    hearJake() {
      tune.hear(tune.view.tune, tune.state.over);
    },

    stop() {
      tune.timers.forEach(clearTimeout);
      tune.timers = [];
      if (tune.playing) tune.playing.gain.setTargetAtTime(0, tune.audio.currentTime, 0.02); // a quick fade
      tune.playing = null;
      if (tune.parts.slots) tune.light(null, null);
    },

    leave() {
      tune.stop();
      tune.audio?.close();
      tune.audio = null;
      tune.sent = false;
    },

    mute() {
      tune.muted = !tune.muted;
      if (tune.audio) tune.volume.gain.setTargetAtTime(tune.muted ? 0 : VOLUME, tune.audio.currentTime, 0.02);
      tune.drawSwitches();
    },

    watch() {
      tune.watching = !tune.watching;
      tune.drawSwitches();
      if (tune.watching) tune.hearJake();
    },

    // ---- moving things -------------------------------------------------------------

    wobble(bar) {
      const element = tune.parts.bars[bar];
      element.classList.remove("struck");
      void element.offsetWidth; // restarts the animation
      element.classList.add("struck");
    },

    // Show which slot is playing, and move the dot. i is null when nothing is.
    light(i, bar) {
      const { slots, dot } = tune.parts;
      slots.forEach((slot, s) => slot.classList.toggle("lit", s === i));
      dot.hidden = bar === null;
      if (bar === null) return;
      const { bars } = tune.view;
      const height = (bars[bar] - bars[0]) / (bars.at(-1) - bars[0]);
      dot.style.left = `${8 + (84 * i) / (slots.length - 1)}%`;
      dot.style.bottom = `${12 + 76 * height}%`;
    },

    // ---- drawing -----------------------------------------------------------------------

    draw(root, view, play, state) {
      tune.stop();
      const hadFocus = root.contains(document.activeElement);
      Object.assign(tune, { view, play, state });
      const counted = state.day !== tune.day || view.tries.length !== tune.tries;
      if (counted) {
        tune.day = state.day;
        tune.tries = view.tries.length;
        tune.mine = view.tune.map((bar, i) => (tune.isRight(i) ? bar : null));
        tune.at = tune.nextEmpty(0);
        tune.undos = [];
      }

      const room = make("div", "room");
      // Clicking shouldn't select a button, or the Enter key would press it again instead of checking.
      room.addEventListener("mousedown", (event) => event.preventDefault());
      const shelf = make("div", "shelf");
      shelf.setAttribute("aria-hidden", "true");
      shelf.innerHTML = SHELF; // only ever the drawing above

      const status = make("p", "status");
      status.tabIndex = -1;
      const spoken = make("p", "spoken"); // for screen readers
      spoken.setAttribute("role", "status");
      tune.parts = { status, spoken };

      room.append(shelf, status, spoken, tune.drawListen(), tune.drawBox(), tune.drawSlots(), tune.drawBars());
      if (!state.over) room.append(tune.drawButtons());
      if (view.tries.length) room.append(...tune.drawTries());
      root.replaceChildren(room);
      tune.drawSwitches();
      tune.fill();

      // The button they pressed is gone, so take keyboard and screen reader users to the result.
      if (hadFocus) status.focus({ preventScroll: true });
      else if (counted && tune.sent) setTimeout(() => { spoken.textContent = status.textContent; }, 200); // read out only once it's on the page
      if (state.over && tune.sent) tune.hearJake(); // they just finished, so play it one more time
      tune.sent = false;
    },

    drawListen() {
      const { parts } = tune;
      const listen = make("div", "listen");
      listen.append(button("jake", "▶\uFE0E Hear Jake", tune.hearJake));
      if (!tune.state.over) {
        parts.hearMine = button("", "▶\uFE0E Hear mine", () => tune.hear(tune.mine, true));
        listen.append(parts.hearMine);
      }
      parts.watch = button("", "", tune.watch);
      parts.mute = button("", "", tune.mute);
      listen.append(parts.watch, parts.mute);
      return listen;
    },

    drawBox() {
      const { parts } = tune;
      parts.box = make("div", "box");
      const stage = make("div", "stage");
      stage.setAttribute("role", "img");
      stage.setAttribute("aria-label", "A dot that moves with the tune");
      parts.dot = make("div", "dot");
      parts.dot.hidden = true;
      stage.append(parts.dot);
      const about = "The higher the dot, the higher the note.";
      parts.box.append(stage, make("p", "", tune.state.over ? about : `${about} Hear mine moves it too, so you can compare.`));
      return parts.box;
    },

    // What the Watch and Sound buttons say, and whether the box is open.
    drawSwitches() {
      const { box, watch, mute } = tune.parts;
      box.hidden = !tune.watching;
      watch.textContent = tune.watching ? "👀 Stop watching" : "👀 Watch it";
      mute.textContent = tune.muted ? "🔇 Sound is off" : "🔊 Sound is on";
    },

    drawSlots() {
      const { view, state, parts } = tune;
      const slots = make("div", "slots");
      slots.setAttribute("role", "group");
      slots.setAttribute("aria-label", state.over ? "Jake's tune" : "Your tune");
      slots.style.setProperty("--notes", view.tune.length);
      slots.style.setProperty("--half", Math.ceil(view.tune.length / 2));
      const last = view.tries.at(-1);
      parts.slots = view.tune.map((_, i) => {
        // Slots with a right note can't be changed, so they aren't buttons.
        const fixed = state.over || tune.isRight(i);
        const slot = fixed ? make("div", "slot fixed") : button("slot", "", () => tune.pick(i));
        if (fixed) slot.setAttribute("role", "img");
        slot.append(make("span", `length ${view.beats[i] > 1 ? "long" : ""}`), make("span", "note"));
        if (last) {
          const [sign, words] = SAYS[last.marks[i]];
          let text = `${sign} ${last.notes[i] + 1}\n${words}`;
          if (tune.isRight(i)) text = `${sign}\n${words}`;
          else if (state.over) text = "✗\nmissed";
          slot.append(make("span", "says", text));
        }
        return slot;
      });
      slots.append(...parts.slots);
      const key = make("p", "lengths");
      key.append(make("span", "length"), "short note", make("span", "length long"), "long note");
      const all = make("div");
      all.append(slots, key);
      return all;
    },

    drawBars() {
      const { view, state, parts } = tune;
      const bars = make("div", "bars");
      bars.setAttribute("role", "group");
      bars.setAttribute("aria-label", "Bars, lowest first");
      parts.bars = view.bars.map((_, i) => {
        const bar = button(`bar paint${i + 1}`, "", () => tune.tap(i));
        bar.setAttribute("aria-label", `Bar ${i + 1}`);
        bar.style.setProperty("--tall", 100 - i * 7); // low bars are longer, like on a real one
        bar.append(make("span", "", i + 1));
        return bar;
      });
      bars.append(...parts.bars);
      const all = make("div");
      const keys = `Keys: 1 to ${view.bars.length} play the bars, Backspace undoes, Enter checks.`;
      all.append(bars, state.over ? make("p", "along", "Tap the bars to play along.") : make("p", "keys", keys));
      return all;
    },

    drawButtons() {
      const { parts } = tune;
      parts.undo = button("", "Undo", tune.undo);
      parts.clear = button("", "Clear", tune.clear);
      parts.check = button("main", "Check", tune.check);
      const buttons = make("div", "buttons");
      buttons.append(parts.undo, parts.clear, parts.check);
      return buttons;
    },

    drawTries() {
      const list = make("ol", "tries");
      for (const [t, { notes, marks }] of tune.view.tries.entries()) {
        const row = make("div", "try");
        const words = notes.map((bar, i) => `${bar + 1} ${SAYS[marks[i]][1]}`);
        row.setAttribute("role", "img");
        row.setAttribute("aria-label", `Check ${t + 1}: ${words.join(", ")}`);
        row.append(make("b", "", t + 1));
        notes.forEach((bar, i) => row.append(make("span", `paint${bar + 1}`, `${bar + 1}${SAYS[marks[i]][0]}`)));
        const item = make("li");
        item.append(row);
        list.append(item);
      }
      return [make("h2", "", "Your checks"), list];
    },

    // Update the slots and buttons without drawing everything again.
    fill() {
      const { view, state, parts, mine } = tune;
      parts.slots.forEach((slot, i) => {
        const bar = state.over ? view.tune[i] : mine[i];
        const next = !state.over && tune.at === i;
        const note = slot.querySelector(".note");
        note.className = `note ${bar === null ? "" : `paint${bar + 1}`}`;
        note.textContent = bar === null ? "" : bar + 1;
        slot.classList.toggle("next", next);
        const about = [`Note ${i + 1}`, view.beats[i] > 1 ? "long" : "short", bar === null ? "empty" : `bar ${bar + 1}`];
        const last = view.tries.at(-1);
        if (tune.isRight(i)) about.push("right");
        else if (state.over) about.push("missed");
        else if (last) about.push(`last time ${last.notes[i] + 1} was ${SAYS[last.marks[i]][1]}`);
        if (next) about.push("next to fill");
        slot.setAttribute("aria-label", about.join(", "));
      });

      if (state.over) {
        parts.status.textContent = view.solved ? "That's Jake's tune!" : "Good try! Here's how it goes.";
        return;
      }
      const right = mine.filter((_, i) => tune.isRight(i)).length;
      const left = `${view.left} ${view.left === 1 ? "check" : "checks"} left`;
      if (!mine.includes(null)) parts.status.textContent = "Tap a slot to change it, or check.";
      else parts.status.textContent = view.tries.length ? `${right} of ${mine.length} right · ${left}` : left;
      parts.hearMine.disabled = mine.every((bar) => bar === null);
      parts.undo.disabled = !tune.undos.length;
      parts.clear.disabled = mine.every((bar, i) => bar === null || tune.isRight(i));
      parts.check.disabled = mine.includes(null);
    },
  });
}
