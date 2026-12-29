// The pop-out window for Jake's Word, plus signing in and switching between games
// (stack.js and daily.js). The bot (games/word_window.py) serves this page and does all the
// checking, so the answers are never in here.

const KEYS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"];
const $ = (id) => document.getElementById(id);

let board = null; // the latest board from the bot
let typed = "";
let busy = false; // waiting for the bot
let session = ""; // proves to the bot who we are

// ---- talking to Discord --------------------------------------------------
// A small version of Discord's Embedded App SDK with only the parts this game
// needs: say hello, then ask who's playing.
// https://github.com/discord/embedded-app-sdk/blob/main/src/Discord.ts

const discord = {
  page: new URLSearchParams(location.search), // Discord adds the server, channel and window IDs
  origins: [
    location.origin,
    "https://discord.com",
    "https://discordapp.com",
    "https://ptb.discord.com",
    "https://ptb.discordapp.com",
    "https://canary.discord.com",
    "https://canary.discordapp.com",
    "null", // the phone apps
  ],
  waiting: new Map(), // message ID, or "READY" -> what to do with the answer

  send(kind, data) {
    const app = window.parent.opener ?? window.parent;
    app.postMessage([kind, data], document.referrer || "*");
  },

  receive(event) {
    if (!discord.origins.includes(event.origin) || !Array.isArray(event.data)) return;
    const [kind, data] = event.data;
    if (kind !== 1 || !data) return;
    const id = data.cmd === "DISPATCH" ? data.evt : data.nonce;
    const answer = discord.waiting.get(id);
    discord.waiting.delete(id);
    if (answer) data.evt === "ERROR" ? answer.reject(new Error(data.data?.message)) : answer.resolve(data.data);
  },

  answer(id) {
    return new Promise((resolve, reject) => discord.waiting.set(id, { resolve, reject }));
  },

  connect() {
    window.addEventListener("message", discord.receive);
    const ready = discord.answer("READY");
    discord.send(0, { v: 1, encoding: "json", client_id: document.body.dataset.app, frame_id: discord.page.get("frame_id") });
    const tooLong = new Promise((_, reject) => setTimeout(reject, 15000, new Error("Discord isn't answering. Close this window and open it again.")));
    return Promise.race([ready, tooLong]);
  },

  // Gives a one-time code the bot can swap for the player's Discord ID.
  async signIn() {
    const nonce = `${Date.now()}-${Math.random()}`;
    const answer = discord.answer(nonce);
    discord.send(1, {
      cmd: "AUTHORIZE",
      nonce,
      args: { client_id: document.body.dataset.app, response_type: "code", state: "", prompt: "none", scope: ["identify"] },
    });
    return (await answer).code;
  },
};

// ---- talking to the bot ----------------------------------------------------

async function ask(path, body) {
  const reply = await fetch(path, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json", Authorization: session },
    body: body && JSON.stringify(body),
  }).catch(() => null);
  const data = await reply?.json().catch(() => null);
  if (!data) throw new Error("Can't reach JakeBot right now.");
  if (reply.status === 401 && path !== "api/login") {
    await signIn(); // the bot restarted, or this window has been open for ages
    return ask(path, body);
  }
  if (!reply.ok) throw new Error(data.problem);
  return data;
}

async function signIn() {
  let code;
  try {
    code = await discord.signIn();
  } catch {
    throw new Error("Discord has to tell JakeBot who you are, so it can save your game.");
  }
  const page = discord.page;
  const data = await ask("api/login", { code, guild: page.get("guild_id"), channel: page.get("channel_id") });
  session = data.session;
  return data;
}

// ---- playing -----------------------------------------------------------------

function press(key) {
  if (busy || !board || board.over) return;
  if (key === "enter") return enter();
  if (key === "back") typed = typed.slice(0, -1);
  else if (typed.length < board.length) typed += key;
  note("");
  drawTyped();
}

async function enter() {
  if (typed.length < board.length) return wrong(`Your guess needs ${board.length} letters.`);
  busy = true;
  try {
    const before = board;
    board = await ask("api/guess", { day: board.day, word: typed });
    const counted = board.day === before.day && board.guesses.length > before.guesses.length;
    if (!board.note || board.day !== before.day || board.over) typed = "";
    draw(counted);
    if (board.note) wrong(board.note);
  } catch (error) {
    wrong(error.message); // the letters stay, so they can try again
  } finally {
    busy = false;
  }
}

function wrong(text) {
  note(text, true);
  const row = document.querySelector(".row.current");
  row?.classList.remove("wrong");
  void row?.offsetWidth; // restarts the animation
  row?.classList.add("wrong");
}

function note(text, problem = false) {
  const left = board.max - board.guesses.length;
  $("note").textContent = text || (board.over ? "" : `${left} ${left === 1 ? "guess" : "guesses"} left`);
  $("note").classList.toggle("problem", problem);
}

// ---- drawing -------------------------------------------------------------------

function make(tag, className = "", text = "") {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text; // names come from players, so never use innerHTML
  return element;
}

const MEANING = { hit: "right spot", near: "wrong spot", miss: "not in the word" };

function draw(justGuessed = false) {
  $("date").textContent = board.date;
  $("board").style.setProperty("--rows", board.max);
  $("board").style.setProperty("--letters", board.length);
  $("board").replaceChildren(
    ...Array.from({ length: board.max }, (_, r) => {
      const guess = board.guesses[r];
      const current = r === board.guesses.length && !board.over;
      const row = make("div", `row ${guess ? "" : current ? "current" : "waiting"}`);
      if (guess && justGuessed && r === board.guesses.length - 1) row.classList.add("new");
      for (let i = 0; i < board.length; i++) {
        const letter = make("div", `letter ${guess ? guess.marks[i] : ""}`, guess ? guess.word[i] : "");
        letter.style.setProperty("--i", i);
        if (guess) {
          letter.setAttribute("role", "img");
          letter.setAttribute("aria-label", `${guess.word[i]}, ${MEANING[guess.marks[i]]}`);
        }
        row.append(letter);
      }
      return row;
    }),
  );
  $("keyboard").hidden = board.over;
  $("result").hidden = !board.over;
  board.over ? drawResult() : drawKeys();
  drawTyped();
  note("");
}

function drawTyped() {
  document.querySelectorAll(".row.current .letter").forEach((letter, i) => {
    letter.textContent = typed[i] ?? "";
    letter.classList.toggle("typed", i < typed.length);
  });
}

function drawKeys() {
  const best = {}; // each letter's best result so far
  const rank = { miss: 1, near: 2, hit: 3 };
  for (const { word, marks } of board.guesses) {
    marks.forEach((mark, i) => {
      if (rank[mark] > (rank[best[word[i]]] ?? 0)) best[word[i]] = mark;
    });
  }
  const key = (name, label, className) => {
    const button = make("button", `key ${className}`, label);
    button.type = "button";
    button.dataset.key = name;
    return button;
  };
  $("keyboard").replaceChildren(
    ...KEYS.map((letters, r) => {
      const row = make("div", "keys");
      for (const letter of letters) {
        const button = key(letter, letter, best[letter] ?? "");
        if (best[letter]) button.setAttribute("aria-label", `${letter}, ${MEANING[best[letter]]}`);
        row.append(button);
      }
      if (r === KEYS.length - 1) {
        row.prepend(key("enter", "Enter", "wide"));
        const back = key("back", "⌫", "wide");
        back.setAttribute("aria-label", "Delete");
        row.append(back);
      }
      return row;
    }),
  );
}

function drawResult() {
  const word = board.word.toUpperCase();
  const box = $("result");
  box.replaceChildren(
    make("h2", "", board.solved ? `You got ${word} in ${board.guesses.length}/${board.max}!` : `Out of guesses. It was ${word}.`),
  );
  if (board.streak > 1) box.append(make("p", "", `🔥 ${board.streak} days in a row`));
  const next = make("p");
  next.id = "next";
  box.append(next);
  const list = make("ul");
  list.setAttribute("aria-label", "Today's results");
  for (const { name, score } of board.results) {
    const item = make("li");
    item.append(make("span", "", name), make("span", "", `${score ?? "X"}/${board.max}`));
    list.append(item);
  }
  box.append(make("h3", "", "Today's results"), list);
  countDown();
}

function countDown() {
  if (!board?.over || !$("next")) return;
  const minutes = Math.ceil((board.next * 1000 - Date.now()) / 60000);
  const hours = Math.floor(minutes / 60);
  $("next").textContent = minutes > 0 ? `Next word in ${hours ? `${hours}h ` : ""}${minutes % 60}m` : "The next word is here!";
  if (minutes <= 0 && !busy) refresh();
}

async function refresh() {
  busy = true;
  try {
    board = await ask("api/board");
    draw();
  } catch {
    // Try again at the next tick.
  } finally {
    busy = false;
  }
}

// ---- starting up ---------------------------------------------------------------

function show(text, canRetry) {
  showOnly(null);
  $("message").hidden = false;
  $("message-text").textContent = text;
  $("retry").hidden = !canRetry;
}

function showOnly(id) {
  for (const main of ["game", "stack", "daily", "menu"]) $(main).hidden = main !== id;
}

async function openGame(name) {
  daily.leave();
  if (name === "word") {
    board = await ask("api/board");
    $("message").hidden = true;
    showOnly("game");
    draw();
  } else if (name === "stack") {
    await stack.load();
    $("message").hidden = true;
    showOnly("stack");
  } else {
    const id = await (name in games ? daily.load(name) : daily.loadMenu());
    $("message").hidden = true;
    showOnly(id);
  }
}

function switchTo(name) {
  openGame(name).catch((error) => show(error.message, true));
}

let connected = null;

async function start() {
  if (document.body.dataset.preview) {
    session = "preview"; // games/preview.py, for trying the games without Discord
    return switchTo(location.hash.slice(1) || "menu");
  }
  if (!discord.page.has("frame_id")) return show("The games run inside Discord. Type /play in your server.", false);
  show("Opening the game…", false);
  try {
    connected ??= discord.connect();
    await connected;
    const data = await signIn();
    board = data.board;
    await openGame(data.game);
    window.focus(); // so typing works right away
  } catch (error) {
    show(error.message, true);
  }
}

document.addEventListener("keydown", (event) => {
  if ($("game").hidden || event.ctrlKey || event.metaKey || event.altKey) return;
  const onButton = event.target.closest?.("button");
  if (event.key === "Enter" && !onButton) press("enter");
  else if (event.key === "Backspace") press("back");
  else if (/^[a-z]$/i.test(event.key)) press(event.key.toLowerCase());
  else return;
  event.preventDefault();
});
$("keyboard").addEventListener("click", (event) => {
  const key = event.target.closest("[data-key]")?.dataset.key;
  if (key) press(key);
});
// Tapping a key shouldn't select it, or the real Enter key would press it again.
$("keyboard").addEventListener("mousedown", (event) => event.preventDefault());
$("retry").addEventListener("click", start);
document.querySelectorAll(".to-menu").forEach((button) => button.addEventListener("click", () => switchTo("menu")));
setInterval(countDown, 10000);
start();
