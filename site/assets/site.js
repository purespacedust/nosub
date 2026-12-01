"use strict";

const logo = document.querySelector("#logo");
logo.addEventListener("load", () => { logo.hidden = false; }, { once: true });

async function showEdition() {
  const response = await fetch("daily/edition.json", { cache: "no-cache" });
  if (!response.ok) throw new Error("Daily edition unavailable");
  const edition = await response.json();

  if (edition.logo) {
    logo.src = edition.logo;
  }
  const image = document.querySelector("#meme");
  const loaded = new Promise((resolve, reject) => {
    image.addEventListener("load", resolve, { once: true });
    image.addEventListener("error", reject, { once: true });
  });
  image.src = edition.image;
  await loaded;
  document.querySelector("#caption").textContent = edition.headline + " " + edition.punchline;
  document.querySelector("#launch-post").textContent = edition.launch_post;
  const date = document.querySelector("#edition");
  date.textContent = edition.date + " UTC";
  date.hidden = false;
  document.querySelector("#daily-meme").hidden = false;
  document.querySelector("#daily-status").hidden = true;
}

showEdition().catch(() => {
  document.querySelector("#daily-status").textContent = "The daily edition is currently unavailable.";
});
