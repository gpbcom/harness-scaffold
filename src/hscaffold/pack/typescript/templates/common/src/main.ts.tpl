import { greeting } from "./greeting";

const app = document.querySelector<HTMLDivElement>("#app");
if (app) {
  const heading = document.createElement("h1");
  heading.textContent = greeting("world");
  app.appendChild(heading);
}
