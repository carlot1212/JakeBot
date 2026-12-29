// Jake's Stack in the pop-out window. game.js signs in and has the shared helpers
// ($, make and ask). The bot checks every try and only sends an answer once you're done.

const stack = {
  state: null, // the latest questions and tries from the bot
  current: 0, // the question on screen
  amount: 100,
  busy: false,

  async load() {
    stack.use(await ask("api/stack"));
  },

  // Start at the first question that isn't finished.
  use(state) {
    stack.state = state;
    const next = state.questions.findIndex((q) => !q.done);
    stack.current = next < 0 ? state.questions.length : next;
    stack.setAmount(100);
    stack.draw();
  },

  number: (n) => n.toLocaleString("en-US"),
  spot: (n) => (Math.log(n) / Math.log(stack.state.most)) * 100, // where a number sits on the slider, in %

  setAmount(n, from) {
    stack.amount = Math.min(stack.state.most, Math.max(1, Math.round(n) || 1));
    if (from !== "slider") $("s-slider").value = stack.spot(stack.amount) * 10;
    if (from !== "typing") $("s-amount").value = stack.number(stack.amount);
    $("s-slider").setAttribute("aria-valuetext", stack.number(stack.amount));
    stack.drawScene();
  },

  async go() {
    if (stack.busy) return;
    const q = stack.state.questions[stack.current];
    if (q.done) {
      stack.current++;
      stack.setAmount(100);
      return stack.draw();
    }
    stack.busy = true;
    try {
      const day = stack.state.day;
      const state = await ask("api/stack/guess", { day, question: stack.current, amount: stack.amount });
      if (state.day !== day) {
        stack.use(state);
      } else {
        stack.state = state;
        stack.setAmount(stack.amount);
        stack.draw();
      }
      if (state.note) $("s-hint").textContent = state.note;
    } catch (error) {
      $("s-hint").textContent = error.message; // the guess stays, so they can try again
    } finally {
      stack.busy = false;
    }
  },

  // ---- drawing -----------------------------------------------------------------

  draw() {
    const { questions, max, most, close, date, over } = stack.state;
    $("s-date").textContent = date;
    $("s-most").textContent = stack.number(most);
    $("s-score").textContent = `${questions.reduce((sum, q) => sum + q.points, 0)} of ${questions.length * max} points`;
    $("s-help").textContent = `Get within ${close}% to score. The fewer tries you need, the more points you get, up to ${max}. Drag the slider, or type a number.`;
    const q = questions[stack.current];
    $("s-game").hidden = !q;
    $("s-end").hidden = Boolean(q);
    $("s-help").hidden = !q;
    if (!q) return over && stack.drawEnd();

    $("s-round").textContent = `Question ${stack.current + 1} of ${questions.length}`;
    $("s-question").replaceChildren("How many ", make("b", "", q.small), ` ${q.ask} `, make("i", "", q.big), "?");
    $("s-amount").disabled = $("s-slider").disabled = q.done;
    stack.drawRail(q);

    const word = { close: "Close enough!", few: "Too few", many: "Too many" };
    $("s-tries").replaceChildren(...q.tries.map((t) => stack.row(stack.number(t.amount), word[t.mark])));
    const left = max - q.tries.length;
    if (q.done) {
      $("s-hint").textContent = q.points ? `Got it! +${q.points} ${q.points === 1 ? "point" : "points"}` : "Out of tries";
      $("s-fact").textContent = `It's about ${stack.number(q.answer)}: ${q.fact}.`;
    } else {
      $("s-hint").textContent = q.tries.length ? `${word[q.tries.at(-1).mark]}. ${left} ${left === 1 ? "try" : "tries"} left` : "";
      $("s-fact").textContent = "";
    }
    $("s-go").textContent = !q.done ? "Stack them up" : stack.current + 1 < questions.length ? "Next question" : "See your score";
  },

  row(left, right) {
    const item = make("li");
    item.append(make("span", "", left), make("b", "", right));
    return item;
  },

  // The line above the slider: your tries, with the parts you've ruled out shaded.
  drawRail(q) {
    const bits = [];
    const add = (className, left, width) => {
      const bit = make("span", className);
      bit.style.left = `${left}%`;
      if (width !== undefined) bit.style.width = `${width}%`;
      bits.push(bit);
    };
    const spots = (mark) => q.tries.filter((t) => t.mark === mark).map((t) => stack.spot(t.amount));
    const few = spots("few"), many = spots("many");
    if (few.length) add("out", 0, Math.max(...few));
    if (many.length) add("out", Math.min(...many), 100 - Math.min(...many));
    q.tries.forEach((t) => add("pin", stack.spot(t.amount)));
    if (q.done) add("pin answer", stack.spot(q.answer));
    $("s-rail").replaceChildren(...bits);
  },

  // While you're guessing, the picture only shows more or less. The page doesn't know the answer.
  // Afterwards, the two pictures are to scale: twice as many is twice as tall.
  drawScene() {
    const q = stack.state.questions[stack.current];
    if (!q) return;
    const scene = $("s-scene");
    if (q.done) {
      const mine = q.tries.at(-1).amount;
      const result = (label, n) => {
        const picture = make("div", "", q.pictures[0]);
        picture.style.setProperty("--part", Math.max(0.04, n / Math.max(mine, q.answer)));
        const box = make("div", "result");
        box.append(make("b", "", `${label}: ${stack.number(n)}`), picture);
        return box;
      };
      return scene.replaceChildren(result("Yours", mine), result("Real", q.answer));
    }
    const key = `${stack.state.day} ${stack.current}`;
    if (!scene.querySelector(".mine") || scene.dataset.question !== key) {
      scene.dataset.question = key;
      scene.replaceChildren(make("div", "mine", q.pictures[0]), make("div", "big", q.pictures[1]));
    }
    scene.firstChild.style.setProperty("--part", 0.1 + (0.9 * stack.spot(stack.amount)) / 100);
  },

  drawEnd() {
    const { questions, max, streak, results } = stack.state;
    const total = questions.reduce((sum, q) => sum + q.points, 0);
    const answers = make("ul");
    answers.append(...questions.map((q) => stack.row(`${stack.number(q.answer)} ${q.small} = ${q.big}`, `+${q.points}`)));
    const list = make("ul");
    list.append(...results.map(({ name, score }) => stack.row(name, `${score}/${questions.length * max}`)));
    const next = make("p", "small");
    next.id = "s-next";
    $("s-end").replaceChildren(
      make("h2", "", `You scored ${total} of ${questions.length * max}`),
      make("p", "small", streak > 1 ? `🔥 ${streak} days in a row` : ""),
      next,
      answers,
      make("h3", "", "Today's results"),
      list,
    );
    stack.countDown();
  },

  countDown() {
    if (!stack.state?.over || !$("s-next")) return;
    const minutes = Math.ceil((stack.state.next * 1000 - Date.now()) / 60000);
    const hours = Math.floor(minutes / 60);
    $("s-next").textContent = minutes > 0 ? `New questions in ${hours ? `${hours}h ` : ""}${minutes % 60}m` : "New questions are here!";
    if (minutes <= 0 && !$("stack").hidden) stack.load().catch(() => {}); // tries again at the next tick
  },
};

document.getElementById("s-slider").addEventListener("input", (event) => {
  const n = stack.state.most ** (event.target.value / 1000);
  stack.setAmount(Number(n.toPrecision(2)), "slider"); // round numbers are easier to think about
});
document.getElementById("s-amount").addEventListener("input", (event) => stack.setAmount(Number(event.target.value.replace(/\D/g, "")), "typing"));
document.getElementById("s-amount").addEventListener("blur", () => stack.setAmount(stack.amount));
document.getElementById("s-amount").addEventListener("focus", (event) => event.target.select());
document.getElementById("s-amount").addEventListener("keydown", (event) => { if (event.key === "Enter") stack.go(); });
document.getElementById("s-go").addEventListener("click", stack.go);
setInterval(stack.countDown, 10000);
