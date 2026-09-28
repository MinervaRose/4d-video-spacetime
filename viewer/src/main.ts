const app = document.querySelector<HTMLElement>("#app");

if (!app) {
  throw new Error("Missing viewer mount element");
}

const title = document.createElement("h1");
title.textContent = "Video as Spacetime";

const status = document.createElement("p");
status.textContent =
  "Repository foundation only. The interactive 4D viewer has not yet been implemented.";

app.append(title, status);
