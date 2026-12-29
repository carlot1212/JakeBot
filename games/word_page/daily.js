// The menu, and everything the games in games/daily/ share: loading, sending moves,
// scores and results. Each game's page.js adds itself to `games` and only draws its board.
//
//   games.slice = {
//     help: "How to play, in a sentence or two.",
//     draw(root, view, play, state) {},  // fill root from what the bot sent; called after every move
//     key(event, play) {},               // optional: a key was pressed while this game is open
//     leave() {},                        // optional: the player left, so stop sounds and timers
//   };
//
// view is what the game's view() in game.py returned. play({...}) sends a move to its move().
// game.js has the shared helpers $, make and ask.

const games = {};

const daily = {
  state: null, // the latest from the bot
  busy: false,

  async load(id) {
    daily.use(await ask(`api/daily/${id}`));
    return "daily";
  },

  leave() {
    if (daily.state) games[daily.state.id].leave?.();
    daily.state = null;
  },

  async play(move) {
    if (daily.busy || !daily.state || daily.state.over) return;
    daily.busy = true;
    const { id, day } = daily.state;
    try {
      const state = await ask(`api/daily/${id}`, { day, move });
      if (daily.state?.id === id) daily.use(state);
    } catch (error) {
      if (daily.state?.id === id) $("d-note").textContent = error.message; // they can try again
    } finally {
      daily.busy = false;
    }
  },

  use(state) {
    const game = games[state.id];
    daily.state = state;
    $("daily").className = `g-${state.id}`;
    $("d-name").textContent = state.name;
    $("d-date").textContent = state.date;
    $("d-score").textContent = `${state.score} of ${state.max}`;
    $("d-help").textContent = game.help;
    $("d-help").hidden = state.over;
    $("d-note").textContent = state.note;
    game.draw($("d-game"), state.view, daily.play, state);
    $("d-end").hidden = !state.over;
    if (state.over) daily.drawEnd();
  },

  drawEnd() {
    const { score, max, streak, results } = daily.state;
    const next = make("p", "quiet");
    next.id = "d-next";
    const list = make("ul");
    for (const result of results) {
      const item = make("li");
      item.append(make("span", "", result.name), make("b", "", `${result.score}/${max}`));
      list.append(item);
    }
    $("d-end").replaceChildren(make("h2", "", `You scored ${score} of ${max}`));
    if (streak > 1) $("d-end").append(make("p", "quiet", `🔥 ${streak} days in a row`));
    $("d-end").append(next, make("h3", "", "Today's results"), list);
    daily.countDown();
  },

  countDown() {
    if (!daily.state?.over) return;
    const minutes = Math.ceil((daily.state.next * 1000 - Date.now()) / 60000);
    const hours = Math.floor(minutes / 60);
    $("d-next").textContent = minutes > 0 ? `Next game in ${hours ? `${hours}h ` : ""}${minutes % 60}m` : "The next game is here!";
    if (minutes <= 0) daily.load(daily.state.id).catch(() => {}); // tries again at the next tick
  },

  // ---- the menu ------------------------------------------------------------------

  async loadMenu() {
    const menu = await ask("api/menu");
    $("menu-date").textContent = menu.date;
    $("menu-list").replaceChildren(
      ...menu.games.map((game) => {
        const button = make("button", game.done ? "done" : "");
        button.type = "button";
        const text = make("span", "text");
        text.append(make("b", "", game.name), make("small", "", game.done ? "Done for today" : game.blurb));
        button.append(make("span", "icon", game.icon), text);
        button.addEventListener("click", () => switchTo(game.id));
        const item = make("li");
        item.append(button);
        return item;
      }),
    );
    return "menu";
  },
};

document.addEventListener("keydown", (event) => {
  if ($("daily").hidden || !daily.state || daily.state.over) return;
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  games[daily.state.id].key?.(event, daily.play);
});
setInterval(() => daily.countDown(), 10000);
